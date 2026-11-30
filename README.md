# Interpolasi Profil Ketinggian Jalur Pendakian Gunung Lawu via Candi Cetho

Project Metode Numerik (Informatika UNS, PSDKU Kebumen) — Kelompok 2.

| Peran | Metode |
|---|---|
| Utama | Interpolasi polinomial Newton selisih terbagi |
| Pembanding 1 | Metode Langsung (sistem persamaan linear / matriks Vandermonde) |
| Pembanding 2 | Interpolasi linear |

Data: rekaman GPX Wikiloc jalur Candi Cetho (Rahman, 2023) dan ketinggian acuan DataGunung Indonesia.

## Cara menjalankan
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v   # uji kebenaran implementasi
python main.py                            # seluruh perhitungan, grafik, dan ringkasan
python main.py --gpx data/lawu_cetho.gpx --keluaran hasil
```

## Struktur folder
```
main.py                  program utama (alur lengkap)
src/config.py            parameter penelitian (jumlah titik, titik uji, acuan DataGunung)
src/gpx_reader.py        baca GPX, Haversine, jarak kumulatif
src/data_prep.py         cek kualitas data, pilih 12 titik interpolasi + 5 titik uji, validasi acuan
src/newton.py            metode utama
src/langsung.py          pembanding 1 (x mentah dan x ternormalisasi)
src/linear.py            pembanding 2
src/evaluasi.py          galat absolut/relatif, RMSE, selisih maksimum, waktu hitung
src/visualisasi.py       enam grafik PNG
src/ringkasan.py         ringkasan dan kesimpulan otomatis (Markdown)
tests/test_metode.py     uji unit
data/lawu_cetho.gpx      data masukan
hasil/                   keluaran: CSV, PNG, ringkasan.md
```

## Alur singkat
1. Baca GPX, hitung jarak kumulatif (Haversine), periksa duplikat dan pencilan.
2. Bagi jalur menjadi 11 bagian sama panjang, ambil 12 titik rekaman terdekat sebagai titik interpolasi;
   ambil 5 titik uji di tengah celah ke-1, 3, 5, 7, 9.
3. Bentuk tiga model, hitung galat pada titik uji dan seluruh titik rekaman lain.
4. Bandingkan Newton dengan Metode Langsung (selisih maksimum, bilangan kondisi, waktu hitung).
5. Simpan tabel CSV, grafik, dan ringkasan beserta kesimpulan.

Newton, Metode Langsung (penyusunan matriks), dan interpolasi linear diimplementasikan sendiri.
NumPy dipakai untuk operasi larik dan penyelesaian sistem linear; Matplotlib untuk grafik.
