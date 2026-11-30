"""Menyusun ringkasan dan kesimpulan (Markdown & tampilan terminal rapi) langsung dari angka hasil perhitungan."""
import numpy as np


def _id(v, d=2):
    s = f"{v:,.{d}f}"
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def _sains(v):
    return f"{v:.2e}".replace(".", ",")


def _tabel_md(headers, rows, aligns=None):
    """Membuat tabel Markdown dengan padding spasi merata agar rapi di terminal maupun preview."""
    if aligns is None:
        aligns = ["<"] + [">"] * (len(headers) - 1)

    str_rows = [[str(cell) for cell in row] for row in rows]
    col_widths = [len(str(h)) for h in headers]
    for row in str_rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(cell))

    def fmt_row(row_items):
        cells = []
        for i, item in enumerate(row_items):
            w = col_widths[i]
            if aligns[i] == "<":
                cells.append(f" {item:<{w}} ")
            elif aligns[i] == "^":
                cells.append(f" {item:^{w}} ")
            else:
                cells.append(f" {item:>{w}} ")
        return "|" + "|".join(cells) + "|"

    sep_cells = []
    for i, w in enumerate(col_widths):
        if aligns[i] == "<":
            sep_cells.append(f":{'-' * (w + 1)}")
        elif aligns[i] == "^":
            sep_cells.append(f":{'-' * w}:")
        else:
            sep_cells.append(f"{'-' * (w + 1)}:")
    sep_line = "|" + "|".join(sep_cells) + "|"

    lines = [fmt_row(headers), sep_line]
    for r in str_rows:
        lines.append(fmt_row(r))
    return "\n".join(lines)


def susun_ringkasan(h):
    k, tp = h["kualitas"], h["titik"]
    out = []
    a = out.append
    a("# Ringkasan Hasil Interpolasi Profil Ketinggian Gunung Lawu via Candi Cetho\n")

    a("## 1. Data")
    a(f"- Titik rekaman GPX: **{k['jumlah_titik']}** titik; panjang jalur (Haversine): **{_id(k['panjang_km'], 3)} km**.")
    a(f"- Rentang ketinggian: {_id(k['ele_min'], 1)} sampai {_id(k['ele_maks'], 1)} mdpl.")
    a(f"- Jarak antartitik: {_id(k['jarak_min_m'], 1)} sampai {_id(k['jarak_maks_m'], 1)} m (median {_id(k['jarak_median_m'], 1)} m); "
      f"titik duplikat: {k['titik_duplikat']}; dugaan pencilan (kemiringan antarlangkah > 100%): {k['dugaan_pencilan']}.")
    a(f"- Titik interpolasi: **{len(tp.x_interp)}** (polinomial orde {len(tp.x_interp) - 1}); titik uji: **{len(tp.x_uji)}**.\n")

    a("## 2. Evaluasi pada titik uji")
    rows_uji = [
        [lab, _id(r['rmse'], 3), _id(r['rata_galat_absolut'], 3), _id(r['galat_absolut_maks'], 3)]
        for lab, r in h["uji"].items()
    ]
    a(_tabel_md(
        ["Metode", "RMSE (m)", "Rata-rata galat absolut (m)", "Galat absolut maks (m)"],
        rows_uji,
        ["<", ">", ">", ">"]
    ))
    a("")

    a("## 3. Evaluasi tambahan pada seluruh titik rekaman di luar titik interpolasi")
    rows_semua = [
        [lab, _id(r['rmse'], 3), _id(r['galat_absolut_maks'], 3), _id(r['x_galat_maks'], 3)]
        for lab, r in h["semua"].items()
    ]
    a(_tabel_md(
        ["Metode", "RMSE (m)", "Galat absolut maks (m)", "Lokasi galat maks (km)"],
        rows_semua,
        ["<", ">", ">", ">"]
    ))
    a("")

    a("## 4. Newton dibandingkan dengan Metode Langsung")
    rows_nvl = [
        [lab, _sains(r['kondisi']), _sains(r['selisih_maks']), _id(r['waktu_ms'], 4)]
        for lab, r in h["newton_vs_langsung"].items()
    ]
    a(_tabel_md(
        ["Bentuk x pada Metode Langsung", "Bilangan kondisi V", "Selisih maks dengan Newton (m)", "Waktu Langsung (ms)"],
        rows_nvl,
        ["<", ">", ">", ">"]
    ))
    a(f"\nWaktu hitung Newton (membentuk koefisien + evaluasi grid): {_id(h['waktu']['Newton'], 4)} ms; "
      f"interpolasi linear: {_id(h['waktu']['Linear'], 4)} ms.\n")

    a("## 5. Kemiringan jalur (dari selang antartitik interpolasi)")
    s = h["kemiringan"]
    a(f"- Selang paling curam: km {_id(s['x_awal'], 2)}–{_id(s['x_akhir'], 2)}, kemiringan rata-rata **{_id(s['persen'], 1)}%** "
      f"({_id(s['naik_m'], 1)} m dalam {_id(s['panjang_m'], 0)} m jarak horizontal).")
    a(f"- Selang paling landai: km {_id(s['x_awal_min'], 2)}–{_id(s['x_akhir_min'], 2)}, kemiringan **{_id(s['persen_min'], 1)}%**.\n")

    a("## 6. Validasi ketinggian terhadap acuan")
    rows_val = [
        [r['sumber'], r['nama'], _id(r['ele_acuan'], 1), _id(r['ele_lintasan'], 1), _id(r['selisih_m'], 1)]
        for r in h["validasi"]
    ]
    a(_tabel_md(
        ["Sumber", "Titik", "Ketinggian acuan (m)", "Ketinggian lintasan (m)", "Selisih (m)"],
        rows_val,
        ["<", "<", ">", ">", ">"]
    ))
    a("")

    # ---------------- Kesimpulan otomatis (berbasis angka) ----------------
    a("## 7. Kesimpulan")
    inti = {m: h["uji"][m]["rmse"] for m in ("Newton", "Langsung (x mentah)", "Linear")}
    urut = sorted(inti, key=inti.get)
    a(f"1. **Akurasi pada titik uji.** Metode paling akurat adalah **{urut[0]}** (RMSE {_id(inti[urut[0]], 3)} m), "
      f"diikuti {urut[1]} ({_id(inti[urut[1]], 3)} m) dan {urut[2]} ({_id(inti[urut[2]], 3)} m).")

    semua = {m: h["semua"][m]["rmse"] for m in ("Newton", "Langsung (x mentah)", "Linear")}
    urut2 = sorted(semua, key=semua.get)
    a(f"2. **Akurasi pada seluruh titik rekaman.** Urutan dari yang terkecil galatnya: "
      + ", ".join(f"{m} ({_id(semua[m], 3)} m)" for m in urut2) + ".")

    rn = h["newton_vs_langsung"]["x mentah"]
    rm = h["newton_vs_langsung"]["x ternormalisasi"]
    if rn["selisih_maks"] < 1e-6:
        kal = "praktis identik (selisih di bawah 1 mikrometer)"
    elif rn["selisih_maks"] < 1e-2:
        kal = "sangat dekat (selisih di bawah 1 cm)"
    else:
        kal = "berbeda nyata akibat galat pembulatan pada sistem yang buruk kondisi"
    a(f"3. **Newton vs Metode Langsung.** Keduanya secara teori menghasilkan polinomial yang sama. Hasil numerik: {kal} "
      f"pada x mentah (selisih maks {_sains(rn['selisih_maks'])} m, bilangan kondisi {_sains(rn['kondisi'])}); "
      f"dengan x ternormalisasi selisih maks {_sains(rm['selisih_maks'])} m (bilangan kondisi {_sains(rm['kondisi'])}).")

    ujung_a, ujung_b = tp.x_interp[1], tp.x_interp[-2]
    poli = h["semua"]["Newton"]
    lok = poli["x_galat_maks"]
    if lok <= ujung_a or lok >= ujung_b:
        runge = (f"Galat maksimum Newton ({_id(poli['galat_absolut_maks'], 2)} m) terletak di dekat ujung jalur (km {_id(lok, 2)}), "
                 "sesuai dengan fenomena Runge pada polinomial orde tinggi.")
    else:
        runge = (f"Galat maksimum Newton ({_id(poli['galat_absolut_maks'], 2)} m) terletak di bagian tengah jalur (km {_id(lok, 2)}), "
                 "bukan di ujung, sehingga osilasi Runge tidak dominan pada data ini.")
    lin = h["semua"]["Linear"]
    a(f"4. **Perilaku kurva.** {runge} Interpolasi linear tidak berosilasi; galat maksimumnya {_id(lin['galat_absolut_maks'], 2)} m "
      f"(km {_id(lin['x_galat_maks'], 2)}), tetapi kurvanya patah di tiap titik interpolasi.")

    a(f"5. **Waktu hitung.** Linear {_id(h['waktu']['Linear'], 4)} ms, Newton {_id(h['waktu']['Newton'], 4)} ms, "
      f"Langsung {_id(h['waktu']['Langsung (x mentah)'], 4)} ms (rata-rata {h['ulang']} kali pengulangan).")
    a(f"6. **Kemiringan.** Selang tercuram berada pada km {_id(s['x_awal'], 2)}–{_id(s['x_akhir'], 2)} dengan kemiringan rata-rata {_id(s['persen'], 1)}%.")
    a("7. **Keterbatasan.** Ketinggian GPS mengandung derau sehingga interpolasi yang melewati titik data ikut menyalin derau; "
      "jumlah titik uji kecil; jarak yang dipakai adalah jarak horizontal; rekaman berhenti di bawah puncak resmi.")
    return "\n".join(out) + "\n"


def format_terminal(teks_md):
    """Membersihkan sintaks Markdown mentah (** dan #) dan menambah bingkai agar rapi saat dicetak di terminal."""
    garis = "=" * 88
    subgaris = "-" * 88
    hasil = ["\n" + garis]
    for baris in teks_md.strip().splitlines():
        b = baris.replace("**", "")
        if b.startswith("# "):
            judul = b[2:].upper()
            hasil.append(f"  {judul}")
            hasil.append(garis)
        elif b.startswith("## "):
            hasil.append(f"\n[{b[3:]}]")
            hasil.append(subgaris)
        else:
            hasil.append(b)
    hasil.append(garis)
    return "\n".join(hasil)
