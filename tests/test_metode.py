"""Uji kebenaran implementasi. Jalankan:  python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_prep import pilih_titik
from src.gpx_reader import haversine_km
from src.langsung import PolinomialLangsung
from src.linear import InterpolasiLinear
from src.newton import NewtonDD

X3, Y3 = [1, 2, 4], [2, 3, 7]          # contoh pada proposal: f(3) = 14/3


class UjiMetode(unittest.TestCase):
    def test_newton_contoh_proposal(self):
        n = NewtonDD(X3, Y3)
        self.assertTrue(np.allclose(n.b, [2, 1, 1 / 3]))
        self.assertAlmostEqual(float(n(3.0)), 14 / 3, places=12)

    def test_newton_titik_tambahan_b3_nol(self):
        n = NewtonDD([1, 2, 4, 5], [2, 3, 7, 10])
        self.assertAlmostEqual(n.b[3], 0.0, places=12)

    def test_langsung_contoh_proposal(self):
        for norm in (False, True):
            self.assertAlmostEqual(float(PolinomialLangsung(X3, Y3, norm)(3.0)), 14 / 3, places=10)

    def test_linear_contoh(self):
        self.assertAlmostEqual(float(InterpolasiLinear(X3, Y3)(3.0)), 5.0, places=12)   # garis (2,3)-(4,7)

    def test_polinomial_melewati_titik_data(self):
        rng = np.random.default_rng(0)
        x = np.sort(rng.uniform(0, 8, 12))
        y = rng.uniform(1400, 3200, 12)
        for f in (NewtonDD(x, y), PolinomialLangsung(x, y, True), InterpolasiLinear(x, y)):
            self.assertTrue(np.allclose(f(x), y, atol=1e-5))

    def test_newton_sama_dengan_polyfit_orde_kecil(self):
        x = np.array([0.0, 1.0, 2.5, 4.0, 5.5])
        y = np.array([1.0, 3.0, 2.0, 5.0, 4.0])
        ref = np.polyfit(x, y, 4)
        g = np.linspace(0, 5.5, 20)
        self.assertTrue(np.allclose(NewtonDD(x, y)(g), np.polyval(ref, g), atol=1e-8))

    def test_x_sama_ditolak(self):
        with self.assertRaises(ValueError):
            NewtonDD([1, 1, 2], [1, 2, 3])
        with self.assertRaises(ValueError):
            PolinomialLangsung([1, 1, 2], [1, 2, 3])

    def test_linear_menolak_ekstrapolasi(self):
        with self.assertRaises(ValueError):
            InterpolasiLinear(X3, Y3)(5.0)

    def test_haversine_satu_derajat_lintang(self):
        self.assertAlmostEqual(float(haversine_km(0, 0, 1, 0)), 111.19, places=1)

    def test_pilih_titik_tidak_bertabrakan(self):
        x = np.linspace(0, 8, 400)
        y = np.sin(x)
        tp = pilih_titik(x, y, 12, (1, 3, 5, 7, 9))
        self.assertEqual(len(tp.idx_interp), 12)
        self.assertEqual(len(tp.idx_uji), 5)
        self.assertFalse(set(tp.idx_interp) & set(tp.idx_uji))


if __name__ == "__main__":
    unittest.main()
