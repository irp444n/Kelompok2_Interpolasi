"""Membaca file GPX dan mengonversi koordinat menjadi jarak tempuh kumulatif (Haversine)."""
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

import numpy as np

NS = {"g": "http://www.topografix.com/GPX/1/1"}
R_BUMI_KM = 6371.0


@dataclass
class Lintasan:
    lat: np.ndarray
    lon: np.ndarray
    ele: np.ndarray
    waypoint: list = field(default_factory=list)  # [{nama, lat, lon, ele}, ...]


def haversine_km(lat1, lon1, lat2, lon2):
    """Jarak horizontal dua titik (km) dengan rumus Haversine. Masukan dalam derajat."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(lon2) - np.radians(lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R_BUMI_KM * np.arcsin(np.sqrt(a))


def baca_gpx(path):
    """Membaca titik lintasan (trkpt) dan titik penanda (wpt). Kolom waktu tidak dipakai."""
    root = ET.parse(path).getroot()
    lat, lon, ele = [], [], []
    for p in root.iter("{%s}trkpt" % NS["g"]):
        lat.append(float(p.get("lat")))
        lon.append(float(p.get("lon")))
        ele.append(float(p.find("g:ele", NS).text))
    waypoint = []
    for w in root.findall("g:wpt", NS):
        waypoint.append({
            "nama": w.find("g:name", NS).text,
            "lat": float(w.get("lat")),
            "lon": float(w.get("lon")),
            "ele": float(w.find("g:ele", NS).text),
        })
    if not lat:
        raise ValueError("File GPX tidak memuat titik lintasan (trkpt).")
    return Lintasan(np.array(lat), np.array(lon), np.array(ele), waypoint)


def jarak_kumulatif_km(lat, lon):
    """Jarak tempuh kumulatif (km) dari titik pertama, dijumlahkan dari jarak Haversine antartitik."""
    d = haversine_km(lat[:-1], lon[:-1], lat[1:], lon[1:])
    return np.concatenate(([0.0], np.cumsum(d)))
