"""Metode PEMBANDING 1: Metode Langsung (sistem persamaan linear / matriks Vandermonde)."""
import numpy as np


def matriks_vandermonde(u):
    """V[i, j] = u_i ** j, sehingga sistem V a = f menentukan koefisien a0..an."""
    n = len(u)
    return u[:, None] ** np.arange(n)[None, :]


class PolinomialLangsung:
    """Polinomial bentuk baku a0 + a1 u + ... + an u^n.

    normalisasi=False : u = x                  (x mentah)
    normalisasi=True  : u = (x - x0)/(xn - x0) (u berada di [0, 1]) -> bilangan kondisi lebih kecil
    """

    def __init__(self, x, y, normalisasi=False):
        self.x = np.asarray(x, dtype=float)
        self.y = np.asarray(y, dtype=float)
        if len(np.unique(self.x)) != len(self.x):
            raise ValueError("Nilai x harus berbeda (baris matriks V identik -> singular).")
        self.normalisasi = normalisasi
        self.x0 = self.x[0]
        self.skala = (self.x[-1] - self.x[0]) if normalisasi else 1.0
        self.geser = self.x0 if normalisasi else 0.0
        u = self._ke_u(self.x)
        self.V = matriks_vandermonde(u)
        self.kondisi = float(np.linalg.cond(self.V))
        self.a = np.linalg.solve(self.V, self.y)   # penyelesaian sistem linear (NumPy)
        self.orde = len(self.x) - 1

    def _ke_u(self, x):
        return (np.asarray(x, dtype=float) - self.geser) / self.skala

    def __call__(self, xq):
        u = self._ke_u(xq)
        p = np.full(u.shape, self.a[-1])
        for k in range(self.orde - 1, -1, -1):
            p = p * u + self.a[k]
        return p
