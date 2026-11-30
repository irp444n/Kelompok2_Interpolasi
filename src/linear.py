"""Metode PEMBANDING 2: interpolasi linear (garis lurus antara dua titik yang mengapit)."""
import numpy as np


class InterpolasiLinear:
    """f1(x) = f(x0) + [(f(x1)-f(x0))/(x1-x0)] (x - x0), dengan x0 <= x <= x1 titik berurutan."""

    def __init__(self, x, y):
        self.x = np.asarray(x, dtype=float)
        self.y = np.asarray(y, dtype=float)
        if np.any(np.diff(self.x) <= 0):
            raise ValueError("x harus menaik ketat (x1 != x0).")
        self.gradien = np.diff(self.y) / np.diff(self.x)   # kemiringan tiap selang (mdpl/km)

    def __call__(self, xq):
        xq = np.asarray(xq, dtype=float)
        if np.any(xq < self.x[0] - 1e-12) or np.any(xq > self.x[-1] + 1e-12):
            raise ValueError("Nilai x di luar rentang data (ekstrapolasi tidak dipakai).")
        i = np.clip(np.searchsorted(self.x, xq, side="right") - 1, 0, len(self.x) - 2)
        return self.y[i] + self.gradien[i] * (xq - self.x[i])
