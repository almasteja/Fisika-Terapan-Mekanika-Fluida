"""Membuat gambar skema sistem instrumentasi pipa air: paper/figures/diagram_instrumentasi.png
Jalankan: python buat_diagram_instrumentasi.py"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

fig, ax = plt.subplots(figsize=(9, 4.2))
ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")

def kotak(x, y, w, h, teks, warna="#dbe9f6", fs=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=warna, ec="#1f3b57", lw=1.5))
    ax.text(x + w/2, y + h/2, teks, ha="center", va="center", fontsize=fs)

def panah(x1, y1, x2, y2, warna="#1f3b57"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, color=warna, lw=1.5))

# sumber air, pipa, keran
kotak(1, 30, 17, 10, "Sumber air\n(pompa / tangki)", "#cfe8cf", 9)
ax.add_patch(Rectangle((18.5, 33), 60, 4, fc="#9ec5e8", ec="#1f3b57", lw=1.5))   # pipa
ax.text(47, 38.5, "Pipa (diameter D, panjang L)", ha="center", fontsize=10)
kotak(84, 30, 13, 10, "Keran\n(titik pakai)", "#cfe8cf")
panah(18.5, 35, 26, 35); panah(70, 35, 84, 35)

# sensor
kotak(24, 20, 11, 6, "Sensor\ntekanan P1", "#fde7c4"); panah(29.5, 26.2, 29.5, 33)
kotak(46, 20, 11, 6, "Sensor\naliran Q", "#fde7c4");    panah(51.5, 26.2, 51.5, 33)
kotak(68, 20, 11, 6, "Sensor\ntekanan P2", "#fde7c4"); panah(73.5, 26.2, 73.5, 33)

# pengolahan
kotak(26, 4, 26, 9, "Modul akuisisi data\n(membaca sinyal sensor)", "#e4d9f2", 9.5)
kotak(60, 4, 26, 9, "Komputer / layar\n(hitung \u0394P = P1 \u2212 P2,\ntampilkan dan simpan)", "#e4d9f2")
for x in (29.5, 51.5, 73.5):
    ax.plot([x, x], [20, 16], color="#1f3b57", lw=1.2)
ax.plot([29.5, 73.5], [16, 16], color="#1f3b57", lw=1.2)
panah(39, 16, 39, 13.2); panah(52.4, 8.5, 59.8, 8.5)

ax.text(50, 46, "Skema konsep sistem instrumentasi untuk memantau penurunan tekanan", ha="center", fontsize=11, weight="bold")
os.makedirs("paper/figures", exist_ok=True)
fig.savefig("paper/figures/diagram_instrumentasi.png", dpi=200, bbox_inches="tight", facecolor="white")
print("Tersimpan: paper/figures/diagram_instrumentasi.png")
