"""Pembuatan grafik (PNG, 300 dpi) sekaligus menampilkannya langsung di layar.
Angka pada sumbu memakai format Indonesia (koma desimal).
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

DPI = 300
WARNA = {"newton": "#1f77b4", "langsung": "#d62728", "langsung_norm": "#9467bd", "linear": "#2ca02c"}


def _fmt(v, desimal=1):
    s = f"{v:,.{desimal}f}"
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def _sumbu(ax, desimal_x=1, desimal_y=0):
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: _fmt(v, desimal_x)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: _fmt(v, desimal_y)))
    ax.grid(alpha=0.3)


def _simpan(fig, path, tutup=False):
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    if tutup:
        plt.close(fig)


def tampilkan_semua():
    """Menampilkan semua jendela grafik yang sudah dibuat sekaligus."""
    plt.show()


def grafik_data(x, y, tp, path, tutup=False):
    fig, ax = plt.subplots(figsize=(7, 4), num="1. Data Titik Lintasan")
    ax.plot(x, y, color="0.6", lw=1.2, label=f"Seluruh titik rekaman ({len(x)})")
    ax.plot(tp.x_interp, tp.y_interp, "o", color=WARNA["newton"], label=f"Titik interpolasi ({len(tp.x_interp)})")
    ax.plot(tp.x_uji, tp.y_uji, "^", color="#ff7f0e", ms=8, label=f"Titik uji ({len(tp.x_uji)})")
    ax.set_xlabel("Jarak tempuh kumulatif (km)")
    ax.set_ylabel("Ketinggian (mdpl)")
    ax.legend()
    _sumbu(ax)
    _simpan(fig, path, tutup=tutup)


def grafik_perbandingan(x, y, tp, f_newton, f_langsung, f_linear, path, tutup=False):
    g = np.linspace(x[0], x[-1], 1500)
    fig, ax = plt.subplots(figsize=(7, 4.2), num="2. Perbandingan Kurva")
    ax.plot(x, y, color="0.7", lw=1.5, label="Data rekaman")
    ax.plot(g, f_newton(g), color=WARNA["newton"], lw=1.6, label="Newton (utama)")
    ax.plot(g, f_langsung(g), "--", color=WARNA["langsung"], lw=1.2, label="Metode Langsung")
    ax.plot(g, f_linear(g), color=WARNA["linear"], lw=1.4, label="Interpolasi linear")
    ax.plot(tp.x_interp, tp.y_interp, "ko", ms=4, label="Titik interpolasi")
    margin = 0.15 * (y.max() - y.min())
    ax.set_ylim(y.min() - margin, y.max() + margin)   # lonjakan polinomial di luar bingkai terpotong
    ax.set_xlabel("Jarak tempuh kumulatif (km)")
    ax.set_ylabel("Ketinggian (mdpl)")
    ax.legend(fontsize=8)
    _sumbu(ax)
    _simpan(fig, path, tutup=tutup)


def grafik_zoom_ujung(x, y, tp, f_newton, f_langsung, f_linear, path, tutup=False):
    fig, axs = plt.subplots(1, 2, figsize=(9, 4), num="3. Zoom Ujung Jalur")
    rentang = [(x[0], tp.x_interp[2]), (tp.x_interp[-3], x[-1])]
    nama = ["Ujung awal jalur", "Ujung akhir jalur"]
    for ax, (a, b), jdl in zip(axs, rentang, nama):
        g = np.linspace(a, b, 600)
        m = (x >= a) & (x <= b)
        ax.plot(x[m], y[m], color="0.7", lw=1.8, label="Data rekaman")
        ax.plot(g, f_newton(g), color=WARNA["newton"], label="Newton")
        ax.plot(g, f_langsung(g), "--", color=WARNA["langsung"], label="Langsung")
        ax.plot(g, f_linear(g), color=WARNA["linear"], label="Linear")
        mi = (tp.x_interp >= a) & (tp.x_interp <= b)
        ax.plot(tp.x_interp[mi], tp.y_interp[mi], "ko", ms=4)
        ax.set_title(jdl, fontsize=10)
        ax.set_xlabel("Jarak tempuh kumulatif (km)")
        ax.set_ylabel("Ketinggian (mdpl)")
        _sumbu(ax, 2, 0)
    axs[0].legend(fontsize=8)
    _simpan(fig, path, tutup=tutup)


def grafik_galat_uji(x_uji, galat_per_metode, path, tutup=False):
    """galat_per_metode: {label: array galat absolut pada titik uji}."""
    n = len(x_uji)
    lebar = 0.8 / len(galat_per_metode)
    fig, ax = plt.subplots(figsize=(7, 4), num="4. Galat Titik Uji")
    warna = [WARNA["newton"], WARNA["langsung"], WARNA["langsung_norm"], WARNA["linear"]]
    for k, (lab, ga) in enumerate(galat_per_metode.items()):
        ax.bar(np.arange(n) + k * lebar, ga, lebar, label=lab, color=warna[k % 4])
    ax.set_xticks(np.arange(n) + 0.4 - lebar / 2)
    ax.set_xticklabels([f"{_fmt(v, 2)} km" for v in x_uji])
    ax.set_xlabel("Posisi titik uji")
    ax.set_ylabel("Galat absolut (m)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, axis="y")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: _fmt(v, 1)))
    _simpan(fig, path, tutup=tutup)


def grafik_selisih_polinomial(g, d_raw, d_norm, path, tutup=False):
    fig, ax = plt.subplots(figsize=(7, 4), num="5. Selisih Newton vs Langsung")
    ax.semilogy(g, np.maximum(d_raw, 1e-16), color=WARNA["langsung"], label="Newton vs Langsung (x mentah)")
    ax.semilogy(g, np.maximum(d_norm, 1e-16), color=WARNA["langsung_norm"], label="Newton vs Langsung (x ternormalisasi)")
    ax.set_xlabel("Jarak tempuh kumulatif (km)")
    ax.set_ylabel("Selisih mutlak polinomial (m)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, which="both")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: _fmt(v, 1)))
    _simpan(fig, path, tutup=tutup)


def grafik_kemiringan(x_interp, gradien_m_per_km, path, tutup=False):
    persen = gradien_m_per_km / 10.0
    tengah = (x_interp[:-1] + x_interp[1:]) / 2
    lebar = np.diff(x_interp) * 0.9
    fig, ax = plt.subplots(figsize=(7, 4), num="6. Kemiringan Jalur")
    ax.bar(tengah, persen, lebar, color=WARNA["linear"])
    ax.set_xlabel("Jarak tempuh kumulatif (km)")
    ax.set_ylabel("Kemiringan (%)")
    _sumbu(ax, 1, 1)
    _simpan(fig, path, tutup=tutup)
