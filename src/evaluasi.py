"""Ukuran evaluasi: galat absolut, galat relatif, RMSE, selisih maksimum antarpolinomial, waktu hitung."""
import time

import numpy as np


def galat_absolut(y, yhat):
    return np.abs(np.asarray(y) - np.asarray(yhat))


def galat_relatif_persen(y, yhat):
    y = np.asarray(y, dtype=float)
    return np.abs(y - np.asarray(yhat)) / np.abs(y) * 100.0


def rmse(y, yhat):
    d = np.asarray(y, dtype=float) - np.asarray(yhat, dtype=float)
    return float(np.sqrt(np.mean(d ** 2)))


def ringkas_galat(y, yhat):
    ga = galat_absolut(y, yhat)
    return {
        "galat_absolut": ga,
        "galat_relatif_persen": galat_relatif_persen(y, yhat),
        "rmse": rmse(y, yhat),
        "rata_galat_absolut": float(ga.mean()),
        "galat_absolut_maks": float(ga.max()),
        "indeks_galat_maks": int(np.argmax(ga)),
    }


def selisih_maksimum(f1, f2, a, b, n_grid):
    """Selisih maksimum |f1 - f2| pada grid rapat di [a, b]; mengembalikan (nilai, lokasi x)."""
    g = np.linspace(a, b, n_grid)
    d = np.abs(f1(g) - f2(g))
    j = int(np.argmax(d))
    return float(d[j]), float(g[j]), g, d


def ukur_waktu_ms(fungsi, ulang):
    """Rata-rata waktu eksekusi (ms) dan simpangan baku, dengan satu kali pemanasan."""
    fungsi()
    t = []
    for _ in range(ulang):
        t0 = time.perf_counter()
        fungsi()
        t.append((time.perf_counter() - t0) * 1000.0)
    return float(np.mean(t)), float(np.std(t))
