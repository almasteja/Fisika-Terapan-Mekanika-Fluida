"""GUI simulasi penurunan tekanan pipa air rumah tangga (Tkinter + Matplotlib).
Fitur: input parameter, animasi aliran, grafik sweep diameter/panjang,
ekspor CSV (untuk GNUplot) dan gambar PNG (untuk LaTeX)."""
import os
import sys
try:
    import tkinter as tk
    from tkinter import ttk, messagebox
except ImportError:  # mode ekspor tanpa GUI
    tk = None

import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.animation import FuncAnimation

from fisika_pipa import hitung

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
FIG_DIR = os.path.join(BASE, "paper", "figures")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

D_SWEEP = np.linspace(10, 40, 61)          # mm
L_SWEEP = np.linspace(2, 50, 97)           # m
D_LIST = [12.7, 19.0, 25.4, 32.0]          # mm (1/2", 3/4", 1", 1-1/4")
L_LIST = [5, 10, 20, 40]                   # m


def buat_sweep(Q, eps, K, T, D_ref, L_ref):
    """Kembalikan data sweep diameter (beberapa L) dan sweep panjang (beberapa D), kPa."""
    sd = np.column_stack([D_SWEEP] + [hitung(Q, D_SWEEP, L, eps, K, T)["dP_total"] / 1000 for L in L_LIST])
    sl = np.column_stack([L_SWEEP] + [hitung(Q, D, L_SWEEP, eps, K, T)["dP_total"] / 1000 for D in D_LIST])
    return sd, sl


def simpan_csv_dan_gambar(Q, eps, K, T, D_ref, L_ref):
    sd, sl = buat_sweep(Q, eps, K, T, D_ref, L_ref)
    np.savetxt(os.path.join(DATA_DIR, "sweep_diameter.csv"), sd, delimiter=",",
               header="D_mm," + ",".join(f"L = {L} m" for L in L_LIST), comments="")
    np.savetxt(os.path.join(DATA_DIR, "sweep_panjang.csv"), sl, delimiter=",",
               header="L_m," + ",".join(f"D = {D} mm" for D in D_LIST), comments="")
    fig, ax = plt.subplots(figsize=(6, 4))
    for i, L in enumerate(L_LIST):
        ax.plot(sd[:, 0], sd[:, i + 1], label=f"L = {L} m")
    ax.set_xlabel("Diameter dalam pipa (mm)"); ax.set_ylabel("Penurunan tekanan (kPa)")
    ax.set_yscale("log"); ax.grid(True, which="both", alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(FIG_DIR, "dp_vs_diameter.png"), dpi=200); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 4))
    for i, D in enumerate(D_LIST):
        ax.plot(sl[:, 0], sl[:, i + 1], label=f"D = {D} mm")
    ax.set_xlabel("Panjang pipa (m)"); ax.set_ylabel("Penurunan tekanan (kPa)")
    ax.set_yscale("log"); ax.grid(True, which="both", alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(FIG_DIR, "dp_vs_panjang.png"), dpi=200); plt.close(fig)


class App(tk.Tk if tk else object):
    def __init__(self):
        super().__init__()
        self.title("Simulasi Penurunan Tekanan Pipa - Fisika Terapan B")
        self.geometry("1100x650")
        self.anim = None
        self.vars = {}
        kiri = ttk.Frame(self, padding=10); kiri.pack(side="left", fill="y")
        ttk.Label(kiri, text="Parameter Input", font=("", 12, "bold")).pack(anchor="w", pady=(0, 6))
        for key, label, default in [
            ("Q", "Debit Q (L/s)", 0.20), ("D", "Diameter dalam D (mm)", 19.0),
            ("L", "Panjang pipa L (m)", 20.0), ("eps", "Kekasaran ε (mm)", 0.0015),
            ("K", "Σ K (fitting/keran)", 5.0), ("T", "Suhu air (°C)", 25.0)]:
            ttk.Label(kiri, text=label).pack(anchor="w")
            v = tk.StringVar(value=str(default)); self.vars[key] = v
            ttk.Entry(kiri, textvariable=v, width=14).pack(anchor="w", pady=(0, 4))
        ttk.Button(kiri, text="Hitung & Animasikan", command=self.jalankan).pack(fill="x", pady=4)
        ttk.Button(kiri, text="Jeda / Lanjut", command=self.toggle).pack(fill="x", pady=2)
        ttk.Button(kiri, text="Ekspor CSV + Gambar", command=self.ekspor).pack(fill="x", pady=2)
        self.hasil = tk.Text(kiri, width=34, height=14, font=("Consolas", 9)); self.hasil.pack(pady=8)

        nb = ttk.Notebook(self); nb.pack(side="right", fill="both", expand=True)
        self.fig_anim = Figure(figsize=(7, 5)); self.tab(nb, "Animasi Aliran", self.fig_anim, "anim")
        self.fig_d = Figure(figsize=(7, 5)); self.tab(nb, "ΔP vs Diameter", self.fig_d, "d")
        self.fig_l = Figure(figsize=(7, 5)); self.tab(nb, "ΔP vs Panjang", self.fig_l, "l")
        self.jalankan()

    def tab(self, nb, nama, fig, attr):
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        f = ttk.Frame(nb); nb.add(f, text=nama)
        c = FigureCanvasTkAgg(fig, master=f); c.get_tk_widget().pack(fill="both", expand=True)
        setattr(self, "canvas_" + attr, c)

    def ambil(self):
        try:
            return {k: float(v.get()) for k, v in self.vars.items()}
        except ValueError:
            messagebox.showerror("Input salah", "Semua input harus berupa angka."); return None

    def jalankan(self):
        p = self.ambil()
        if not p: return
        r = hitung(p["Q"], p["D"], p["L"], p["eps"], p["K"], p["T"])
        rezim = "Laminar" if r["Re"] < 2300 else ("Transisi/Turbulen" if r["Re"] < 4000 else "Turbulen")
        self.hasil.delete("1.0", "end")
        self.hasil.insert("end",
            f"rho   = {r['rho']:.1f} kg/m3\nmu    = {r['mu']*1e3:.4f} mPa.s\n"
            f"v     = {float(r['v']):.3f} m/s\nRe    = {float(r['Re']):.0f} ({rezim})\n"
            f"f     = {float(r['f']):.4f}\n"
            f"dP mayor = {float(r['dP_major'])/1000:.3f} kPa\ndP minor = {float(r['dP_minor'])/1000:.3f} kPa\n"
            f"dP total = {float(r['dP_total'])/1000:.3f} kPa\nHead loss = {float(r['head_m']):.3f} m")
        self.gambar_sweep(p)
        self.mulai_animasi(p, r)

    def gambar_sweep(self, p):
        sd, sl = buat_sweep(p["Q"], p["eps"], p["K"], p["T"], p["D"], p["L"])
        for fig, data, lab, xl in [(self.fig_d, sd, [f"L = {L} m" for L in L_LIST], "Diameter dalam (mm)"),
                                   (self.fig_l, sl, [f"D = {D} mm" for D in D_LIST], "Panjang pipa (m)")]:
            fig.clear(); ax = fig.add_subplot(111)
            for i, l in enumerate(lab): ax.plot(data[:, 0], data[:, i + 1], label=l)
            ax.set_yscale("log"); ax.set_xlabel(xl); ax.set_ylabel("Penurunan tekanan (kPa)")
            ax.grid(True, which="both", alpha=.3); ax.legend()
        self.canvas_d.draw(); self.canvas_l.draw()

    def mulai_animasi(self, p, r):
        if self.anim is not None:
            self.anim.event_source.stop()
        fig = self.fig_anim; fig.clear()
        ax1 = fig.add_subplot(211); ax2 = fig.add_subplot(212)
        Re = float(r["Re"]); lam = Re < 2300
        dP = float(r["dP_major"]) / 1000; dPt = float(r["dP_total"]) / 1000
        rng = np.random.default_rng(1)
        N = 120
        x = rng.uniform(0, 1, N); y = rng.uniform(-1, 1, N)
        prof = (lambda y: 2 * (1 - y ** 2)) if lam else (lambda y: (1 - np.abs(y)) ** (1 / 7) / 0.8167)
        # pipa
        ax1.axhline(1, color="k", lw=3); ax1.axhline(-1, color="k", lw=3)
        ax1.set_xlim(0, 1); ax1.set_ylim(-1.3, 1.3); ax1.set_yticks([]); ax1.set_xlabel("Posisi sepanjang pipa (ternormalisasi)")
        ax1.set_title(f"Aliran {'laminar' if lam else 'turbulen'}  |  Re = {Re:.0f},  v = {float(r['v']):.2f} m/s")
        sc = ax1.scatter(x, y, c=prof(y), cmap="coolwarm", s=14, vmin=0, vmax=2)
        # tekanan
        xs = np.linspace(0, 1, 100); P = dPt - dP * xs
        ax2.plot(xs, P, "b-"); ax2.set_xlim(0, 1); ax2.set_ylim(0, dPt * 1.1 + 1e-9)
        ax2.set_xlabel("x/L"); ax2.set_ylabel("Tekanan gauge (kPa)"); ax2.grid(alpha=.3)
        ax2.set_title(f"Profil tekanan: ΔP total = {dPt:.2f} kPa")
        mk, = ax2.plot([0], [dPt], "ro")
        fig.tight_layout()
        vis = 0.012  # skala kecepatan visual

        def update(_):
            x[:] = (x + vis * prof(y) * (0.5 if not lam else 1.0)) % 1.0
            if not lam:  # fluktuasi turbulen
                y[:] = np.clip(y + rng.normal(0, 0.04, N), -0.97, 0.97)
            sc.set_offsets(np.column_stack([x, y])); sc.set_array(prof(y))
            xm = (update.t % 100) / 99; update.t += 1
            mk.set_data([xm], [dPt - dP * xm])
            return sc, mk
        update.t = 0
        self.anim = FuncAnimation(fig, update, interval=40, blit=False, cache_frame_data=False)
        self.canvas_anim.draw(); self.paused = False

    def toggle(self):
        if self.anim is None: return
        (self.anim.event_source.start if self.paused else self.anim.event_source.stop)()
        self.paused = not self.paused

    def ekspor(self):
        p = self.ambil()
        if p:
            simpan_csv_dan_gambar(p["Q"], p["eps"], p["K"], p["T"], p["D"], p["L"])
            messagebox.showinfo("Selesai", f"CSV -> {DATA_DIR}\nPNG -> {FIG_DIR}")


if __name__ == "__main__":
    if "--ekspor" in sys.argv:   # mode tanpa GUI
        matplotlib.use("Agg")
        simpan_csv_dan_gambar(0.20, 0.0015, 5.0, 25.0, 19.0, 20.0)
    else:
        App().mainloop()
