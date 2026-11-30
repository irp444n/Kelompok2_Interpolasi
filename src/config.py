"""Konfigurasi umum proyek (semua parameter penelitian dikumpulkan di sini)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GPX_DEFAULT = ROOT / "data" / "lawu_cetho.gpx"
HASIL_DIR = ROOT / "hasil"

# Pemilihan titik (sesuai proposal)
JUMLAH_TITIK_INTERPOLASI = 12          # polinomial orde 11
CELAH_TITIK_UJI = (1, 3, 5, 7, 9)      # titik uji diambil di tengah celah ke-k (0-based) antar titik interpolasi

# Evaluasi
JUMLAH_GRID = 2000                     # titik grid untuk selisih maksimum Newton vs Langsung
ULANG_WAKTU = 200                      # pengulangan pengukuran waktu hitung

# Ketinggian acuan dari DataGunung Indonesia (https://datagunung.com/gunung/Lawu/info)
ACUAN_DATAGUNUNG = {
    "Basecamp Candi Cetho (DataGunung)": 1463.0,
    "Puncak Lawu / Hargo Dumilah (DataGunung)": 3265.0,
}
