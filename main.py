"""Program utama: interpolasi profil ketinggian Gunung Lawu via Candi Cetho.

Metode utama      : Newton selisih terbagi
Metode pembanding : Metode Langsung (Vandermonde) dan interpolasi linear

Jalankan:  python main.py            (memakai data/lawu_cetho.gpx)
           python main.py --gpx path/ke/file.gpx --keluaran hasil
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from src import config as cfg
from src.data_prep import cek_kualitas, pilih_titik, validasi_acuan
from src.evaluasi import ringkas_galat, selisih_maksimum, ukur_waktu_ms
from src.gpx_reader import baca_gpx, jarak_kumulatif_km
from src.langsung import PolinomialLangsung
from src.linear import InterpolasiLinear
from src.newton import NewtonDD
from src.ringkasan import format_terminal, susun_ringkasan
from src import visualisasi as viz


def tulis_csv(path, header, baris):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(baris)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gpx", default=str(cfg.GPX_DEFAULT))
    ap.add_argument("--keluaran", default=str(cfg.HASIL_DIR))
    ap.add_argument("--tanpa-tampil", action="store_true", help="Simpan file saja tanpa membuka jendela grafik")
    args = ap.parse_args()
    out = Path(args.keluaran)
    out.mkdir(parents=True, exist_ok=True)

    # 1. Data -------------------------------------------------------------
    lin = baca_gpx(args.gpx)
    x = jarak_kumulatif_km(lin.lat, lin.lon)
    y = lin.ele
    kualitas = cek_kualitas(x, y)
    if not kualitas["x_menaik_ketat"]:
        raise SystemExit("x tidak menaik ketat; periksa titik duplikat pada data.")
    tp = pilih_titik(x, y, cfg.JUMLAH_TITIK_INTERPOLASI, cfg.CELAH_TITIK_UJI)
    validasi = validasi_acuan(lin, x, y, cfg.ACUAN_DATAGUNUNG)

    # 2. Pembentukan model ----------------------------------------------------
    newton = NewtonDD(tp.x_interp, tp.y_interp)
    langsung = PolinomialLangsung(tp.x_interp, tp.y_interp, normalisasi=False)
    langsung_n = PolinomialLangsung(tp.x_interp, tp.y_interp, normalisasi=True)
    linear = InterpolasiLinear(tp.x_interp, tp.y_interp)
    model = {"Newton": newton, "Langsung (x mentah)": langsung,
             "Langsung (x ternormalisasi)": langsung_n, "Linear": linear}

    # 3. Evaluasi pada titik uji --------------------------------------------
    uji = {lab: ringkas_galat(tp.y_uji, f(tp.x_uji)) for lab, f in model.items()}

    # 4. Evaluasi tambahan: seluruh titik rekaman selain titik interpolasi ----
    sisa = np.setdiff1d(np.arange(len(x)), tp.idx_interp)
    semua = {}
    for lab, f in model.items():
        r = ringkas_galat(y[sisa], f(x[sisa]))
        r["x_galat_maks"] = float(x[sisa][r["indeks_galat_maks"]])
        semua[lab] = r

    # 5. Newton vs Langsung ---------------------------------------------------
    a, b = tp.x_interp[0], tp.x_interp[-1]
    s_raw, _, g, d_raw = selisih_maksimum(newton, langsung, a, b, cfg.JUMLAH_GRID)
    s_nrm, _, _, d_nrm = selisih_maksimum(newton, langsung_n, a, b, cfg.JUMLAH_GRID)
    grid = np.linspace(a, b, cfg.JUMLAH_GRID)
    waktu = {
        "Newton": ukur_waktu_ms(lambda: NewtonDD(tp.x_interp, tp.y_interp)(grid), cfg.ULANG_WAKTU)[0],
        "Langsung (x mentah)": ukur_waktu_ms(lambda: PolinomialLangsung(tp.x_interp, tp.y_interp, False)(grid), cfg.ULANG_WAKTU)[0],
        "Langsung (x ternormalisasi)": ukur_waktu_ms(lambda: PolinomialLangsung(tp.x_interp, tp.y_interp, True)(grid), cfg.ULANG_WAKTU)[0],
        "Linear": ukur_waktu_ms(lambda: InterpolasiLinear(tp.x_interp, tp.y_interp)(grid), cfg.ULANG_WAKTU)[0],
    }
    nvl = {
        "x mentah": {"kondisi": langsung.kondisi, "selisih_maks": s_raw, "waktu_ms": waktu["Langsung (x mentah)"]},
        "x ternormalisasi": {"kondisi": langsung_n.kondisi, "selisih_maks": s_nrm, "waktu_ms": waktu["Langsung (x ternormalisasi)"]},
    }

    # 6. Kemiringan tiap selang -------------------------------------------
    gr = linear.gradien                      # mdpl/km
    j, jm = int(np.argmax(gr)), int(np.argmin(gr))
    kem = {
        "x_awal": float(tp.x_interp[j]), "x_akhir": float(tp.x_interp[j + 1]), "persen": float(gr[j] / 10),
        "naik_m": float(tp.y_interp[j + 1] - tp.y_interp[j]), "panjang_m": float((tp.x_interp[j + 1] - tp.x_interp[j]) * 1000),
        "x_awal_min": float(tp.x_interp[jm]), "x_akhir_min": float(tp.x_interp[jm + 1]), "persen_min": float(gr[jm] / 10),
    }

    # 7. Berkas keluaran --------------------------------------------------------
    tulis_csv(out / "titik_terpilih.csv", ["jenis", "indeks_gpx", "x_km", "y_mdpl"],
              [["interpolasi", i, f"{xx:.4f}", f"{yy:.1f}"] for i, xx, yy in zip(tp.idx_interp, tp.x_interp, tp.y_interp)] +
              [["uji", i, f"{xx:.4f}", f"{yy:.1f}"] for i, xx, yy in zip(tp.idx_uji, tp.x_uji, tp.y_uji)])
    tulis_csv(out / "hasil_uji.csv",
              ["x_km", "y_asli", *[f"{m}_taksiran" for m in model], *[f"{m}_galat_abs" for m in model], *[f"{m}_galat_rel_persen" for m in model]],
              [[f"{tp.x_uji[i]:.4f}", f"{tp.y_uji[i]:.1f}",
                *[f"{model[m](tp.x_uji[i]):.4f}" for m in model],
                *[f"{uji[m]['galat_absolut'][i]:.4f}" for m in model],
                *[f"{uji[m]['galat_relatif_persen'][i]:.5f}" for m in model]] for i in range(len(tp.x_uji))])
    tulis_csv(out / "koefisien.csv", ["k", "b_newton", "a_langsung_mentah", "a_langsung_ternormalisasi"],
              [[k, f"{newton.b[k]:.10g}", f"{langsung.a[k]:.10g}", f"{langsung_n.a[k]:.10g}"] for k in range(len(newton.b))])
    tulis_csv(out / "tabel_selisih_terbagi.csv", ["x_i", *[f"tingkat_{k}" for k in range(len(tp.x_interp))]],
              [[f"{tp.x_interp[i]:.4f}", *[f"{newton.tabel[i, k]:.10g}" if k <= len(tp.x_interp) - 1 - i else "" for k in range(len(tp.x_interp))]]
               for i in range(len(tp.x_interp))])
    tulis_csv(out / "validasi_acuan.csv", list(validasi[0].keys()), [list(r.values()) for r in validasi])

    tutup_fig = args.tanpa_tampil
    viz.grafik_data(x, y, tp, out / "gambar_1_data_titik.png", tutup=tutup_fig)
    viz.grafik_perbandingan(x, y, tp, newton, langsung, linear, out / "gambar_2_perbandingan_kurva.png", tutup=tutup_fig)
    viz.grafik_zoom_ujung(x, y, tp, newton, langsung, linear, out / "gambar_3_zoom_ujung.png", tutup=tutup_fig)
    viz.grafik_galat_uji(tp.x_uji, {m: uji[m]["galat_absolut"] for m in model}, out / "gambar_4_galat_uji.png", tutup=tutup_fig)
    viz.grafik_selisih_polinomial(g, d_raw, d_nrm, out / "gambar_5_selisih_newton_langsung.png", tutup=tutup_fig)
    viz.grafik_kemiringan(tp.x_interp, gr, out / "gambar_6_kemiringan.png", tutup=tutup_fig)

    teks = susun_ringkasan({"kualitas": kualitas, "titik": tp, "uji": uji, "semua": semua,
                            "newton_vs_langsung": nvl, "waktu": waktu, "kemiringan": kem,
                            "validasi": validasi, "ulang": cfg.ULANG_WAKTU})
    (out / "ringkasan.md").write_text(teks, encoding="utf-8")
    print(format_terminal(teks))
    print(f"Seluruh keluaran tersimpan di: {out.resolve()}\n")

    if not args.tanpa_tampil:
        print("Menampilkan 6 jendela grafik... (Tutup semua jendela grafik untuk mengakhiri program)")
        viz.tampilkan_semua()


if __name__ == "__main__":
    main()
