"""Metode UTAMA: interpolasi polinomial Newton selisih terbagi (Newton Divided Difference)."""
import numpy as np


def tabel_selisih_terbagi(x, y):
    """Tabel selisih terbagi. tabel[i, k] = f[x_i, ..., x_{i+k}]; kolom 0 adalah f(x_i)."""
    n = len(x)
    tabel = np.zeros((n, n))
    tabel[:, 0] = y
    for k in range(1, n):
        for i in range(n - k):
            tabel[i, k] = (tabel[i + 1, k - 1] - tabel[i, k - 1]) / (x[i + k] - x[i])
    return tabel


class NewtonDD:
    """Polinomial Newton orde n dari n+1 titik. Objek dapat dipanggil: f(xq)."""

    def __init__(self, x, y):
        self.x = np.asarray(x, dtype=float)
        self.y = np.asarray(y, dtype=float)
        if len(np.unique(self.x)) != len(self.x):
            raise ValueError("Nilai x harus berbeda (selisih terbagi membagi dengan nol).")
        self.tabel = tabel_selisih_terbagi(self.x, self.y)
        self.b = self.tabel[0, :].copy()          # koefisien = baris pertama tabel
        self.orde = len(self.x) - 1

    def __call__(self, xq):
        """Evaluasi bersarang: f(x) = b0 + (x-x0)(b1 + (x-x1)(b2 + ...))."""
        xq = np.asarray(xq, dtype=float)
        p = np.full(xq.shape, self.b[-1])
        for k in range(self.orde - 1, -1, -1):
            p = p * (xq - self.x[k]) + self.b[k]
        return p
