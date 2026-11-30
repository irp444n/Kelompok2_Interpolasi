# Ringkasan Hasil Interpolasi Profil Ketinggian Gunung Lawu via Candi Cetho

## 1. Data
- Titik rekaman GPX: **652** titik; panjang jalur (Haversine): **8,118 km**.
- Rentang ketinggian: 1.435,2 sampai 3.209,5 mdpl.
- Jarak antartitik: 9,9 sampai 47,1 m (median 12,2 m); titik duplikat: 0; dugaan pencilan (kemiringan antarlangkah > 100%): 0.
- Titik interpolasi: **12** (polinomial orde 11); titik uji: **5**.

## 2. Evaluasi pada titik uji
| Metode                      | RMSE (m) | Rata-rata galat absolut (m) | Galat absolut maks (m) |
|:----------------------------|---------:|----------------------------:|-----------------------:|
| Newton                      |   25,178 |                      20,519 |                 42,012 |
| Langsung (x mentah)         |   25,178 |                      20,519 |                 42,012 |
| Langsung (x ternormalisasi) |   25,178 |                      20,519 |                 42,012 |
| Linear                      |   21,785 |                      18,976 |                 33,877 |

## 3. Evaluasi tambahan pada seluruh titik rekaman di luar titik interpolasi
| Metode                      | RMSE (m) | Galat absolut maks (m) | Lokasi galat maks (km) |
|:----------------------------|---------:|-----------------------:|-----------------------:|
| Newton                      |   48,603 |                227,511 |                  0,240 |
| Langsung (x mentah)         |   48,603 |                227,511 |                  0,240 |
| Langsung (x ternormalisasi) |   48,603 |                227,511 |                  0,240 |
| Linear                      |   17,207 |                 59,745 |                  2,659 |

## 4. Newton dibandingkan dengan Metode Langsung
| Bentuk x pada Metode Langsung | Bilangan kondisi V | Selisih maks dengan Newton (m) | Waktu Langsung (ms) |
|:------------------------------|-------------------:|-------------------------------:|--------------------:|
| x mentah                      |           2,18e+13 |                       3,50e-07 |              0,0498 |
| x ternormalisasi              |           8,82e+08 |                       1,44e-06 |              0,0525 |

Waktu hitung Newton (membentuk koefisien + evaluasi grid): 0,0666 ms; interpolasi linear: 0,0310 ms.

## 5. Kemiringan jalur (dari selang antartitik interpolasi)
- Selang paling curam: km 3,69–4,43, kemiringan rata-rata **37,3%** (275,1 m dalam 738 m jarak horizontal).
- Selang paling landai: km 5,18–5,90, kemiringan **7,2%**.

## 6. Validasi ketinggian terhadap acuan
| Sumber            | Titik                                    | Ketinggian acuan (m) | Ketinggian lintasan (m) | Selisih (m) |
|:------------------|:-----------------------------------------|---------------------:|------------------------:|------------:|
| Titik penanda GPX | BASECAMP LAWU CETHO                      |              1.436,2 |                 1.435,2 |        -1,0 |
| Titik penanda GPX | BATAS HUTAN SABANA                       |              2.844,1 |                 2.844,1 |         0,0 |
| Titik penanda GPX | CANDI KETHEK                             |              1.498,2 |                 1.498,4 |         0,2 |
| Titik penanda GPX | GUPAKAN MENJANGAN                        |              2.937,9 |                 2.938,0 |         0,1 |
| Titik penanda GPX | HARGO DALEM                              |              3.143,7 |                 3.142,4 |        -1,3 |
| Titik penanda GPX | PASAR DIENG                              |              3.120,3 |                 3.119,8 |        -0,5 |
| Titik penanda GPX | PATIRTAN SAPTA RESI                      |              1.574,5 |                 1.574,1 |        -0,4 |
| Titik penanda GPX | POS 1 MBAH BRANTI                        |              1.684,2 |                 1.684,4 |         0,2 |
| Titik penanda GPX | POS 2 BRAKSENG                           |              1.923,0 |                 1.920,1 |        -2,9 |
| Titik penanda GPX | POS 3 CEMORO DOWO                        |              2.170,2 |                 2.163,2 |        -7,0 |
| Titik penanda GPX | POS 4 PENGGIK                            |              2.463,8 |                 2.462,2 |        -1,6 |
| Titik penanda GPX | POS 5 BULAK PEPERANGAN                   |              2.889,3 |                 2.888,5 |        -0,8 |
| Titik penanda GPX | POS REGISTRASI                           |              1.460,5 |                 1.461,1 |         0,6 |
| Titik penanda GPX | PUNCAK HARGO DUMILAH                     |              3.210,8 |                 3.209,5 |        -1,3 |
| DataGunung        | Basecamp Candi Cetho (DataGunung)        |              1.463,0 |                 1.435,2 |       -27,8 |
| DataGunung        | Puncak Lawu / Hargo Dumilah (DataGunung) |              3.265,0 |                 3.209,5 |       -55,5 |

## 7. Kesimpulan
1. **Akurasi pada titik uji.** Metode paling akurat adalah **Linear** (RMSE 21,785 m), diikuti Langsung (x mentah) (25,178 m) dan Newton (25,178 m).
2. **Akurasi pada seluruh titik rekaman.** Urutan dari yang terkecil galatnya: Linear (17,207 m), Newton (48,603 m), Langsung (x mentah) (48,603 m).
3. **Newton vs Metode Langsung.** Keduanya secara teori menghasilkan polinomial yang sama. Hasil numerik: praktis identik (selisih di bawah 1 mikrometer) pada x mentah (selisih maks 3,50e-07 m, bilangan kondisi 2,18e+13); dengan x ternormalisasi selisih maks 1,44e-06 m (bilangan kondisi 8,82e+08).
4. **Perilaku kurva.** Galat maksimum Newton (227,51 m) terletak di dekat ujung jalur (km 0,24), sesuai dengan fenomena Runge pada polinomial orde tinggi. Interpolasi linear tidak berosilasi; galat maksimumnya 59,74 m (km 2,66), tetapi kurvanya patah di tiap titik interpolasi.
5. **Waktu hitung.** Linear 0,0310 ms, Newton 0,0666 ms, Langsung 0,0498 ms (rata-rata 200 kali pengulangan).
6. **Kemiringan.** Selang tercuram berada pada km 3,69–4,43 dengan kemiringan rata-rata 37,3%.
7. **Keterbatasan.** Ketinggian GPS mengandung derau sehingga interpolasi yang melewati titik data ikut menyalin derau; jumlah titik uji kecil; jarak yang dipakai adalah jarak horizontal; rekaman berhenti di bawah puncak resmi.
