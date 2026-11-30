"""Pemeriksaan kualitas data, pemilihan titik interpolasi dan titik uji, serta validasi ketinggian."""
from dataclasses import dataclass

import numpy as np

from .gpx_reader import haversine_km


def cek_kualitas(x, y, ambang_kemiringan_persen=100.0):
    """Ringkasan kualitas data: duplikat, keterurutan x, jarak antartitik, dan dugaan pencilan."""
    dx_m = np.diff(x) * 1000.0
    dy = np.diff(y)
    with np.errstate(divide="ignore", invalid="ignore"):
        kemiringan = np.abs(dy) / dx_m * 100.0
    return {
        "jumlah_titik": int(len(x)),
        "panjang_km": float(x[-1]),
        "ele_min": float(y.min()),
        "ele_maks": float(y.max()),
        "jarak_min_m": float(dx_m.min()),
        "jarak_maks_m": float(dx_m.max()),
        "jarak_median_m": float(np.median(dx_m)),
        "titik_duplikat": int(np.sum(dx_m <= 0)),
        "x_menaik_ketat": bool(np.all(dx_m > 0)),
        "lonjakan_ele_maks_m": float(np.abs(dy).max()),
        "kemiringan_langkah_maks_persen": float(np.nanmax(kemiringan)),
        "dugaan_pencilan": int(np.sum(kemiringan > ambang_kemiringan_persen)),
    }


@dataclass
class TitikTerpilih:
    idx_interp: list
    idx_uji: list
    x_interp: np.ndarray
    y_interp: np.ndarray
    x_uji: np.ndarray
    y_uji: np.ndarray


def pilih_titik(x, y, n_interp, celah_uji):
    """Memilih titik interpolasi dan titik uji.

    Titik interpolasi : panjang jalur dibagi (n_interp - 1) bagian sama panjang, lalu diambil
                        titik rekaman terdekat pada tiap batas (termasuk titik pertama dan terakhir).
    Titik uji         : titik rekaman di tengah (indeks tengah) celah ke-k antara dua titik
                        interpolasi bersebelahan; tidak sama dengan titik interpolasi.
    """
    target = np.linspace(x[0], x[-1], n_interp)
    idx = [int(np.argmin(np.abs(x - t))) for t in target]
    if len(set(idx)) != n_interp or any(b <= a for a, b in zip(idx, idx[1:])):
        raise ValueError("Titik interpolasi tidak unik/menaik; kurangi jumlah titik.")
    uji = [(idx[k] + idx[k + 1]) // 2 for k in celah_uji]
    if set(uji) & set(idx):
        raise ValueError("Titik uji bertabrakan dengan titik interpolasi.")
    return TitikTerpilih(idx, uji, x[idx], y[idx], x[uji], y[uji])


def validasi_acuan(lintasan, x, y, acuan_datagunung):
    """Membandingkan ketinggian titik penanda GPX dan acuan DataGunung dengan titik lintasan terdekat."""
    baris = []
    for w in lintasan.waypoint:
        d = haversine_km(lintasan.lat, lintasan.lon, w["lat"], w["lon"])
        j = int(np.argmin(d))
        baris.append({
            "sumber": "Titik penanda GPX", "nama": w["nama"], "ele_acuan": w["ele"],
            "indeks_terdekat": j, "x_km": float(x[j]), "jarak_ke_lintasan_m": float(d[j] * 1000),
            "ele_lintasan": float(y[j]), "selisih_m": float(y[j] - w["ele"]),
        })
    for nama, ele in acuan_datagunung.items():
        # basecamp dibandingkan dengan titik awal, puncak dengan titik tertinggi/terakhir
        j = 0 if "Basecamp" in nama else int(len(x) - 1)
        baris.append({
            "sumber": "DataGunung", "nama": nama, "ele_acuan": ele,
            "indeks_terdekat": j, "x_km": float(x[j]), "jarak_ke_lintasan_m": float("nan"),
            "ele_lintasan": float(y[j]), "selisih_m": float(y[j] - ele),
        })
    return baris
