"""Membuat SEMUA data tambahan untuk paper (12 skenario, profil tekanan, dst).
Jalankan:  python buat_data_skenario.py
Hasil: file CSV di folder data/ dan potongan tabel LaTeX di folder paper/."""
import os
import numpy as np
from fisika_pipa import hitung
from app_simulasi import buat_sweep   # dipakai ulang agar sweep_*.csv ikut dibuat

# ---------- parameter dasar (samakan dengan Tabel I di paper) ----------
Q0, D0, L0 = 0.20, 19.0, 20.0     # debit (L/s), diameter (mm), panjang (m)
EPS, K, T = 0.0015, 5.0, 25.0     # kekasaran (mm), jumlah K, suhu (C)
PSUP = 200.0                      # tekanan suplai ASUMSI simulasi (kPa, gauge)
D_LIST = [12.7, 19.0, 25.4, 32.0]
L_LIST = [5, 10, 20, 40]
Q_LIST = [0.10, 0.20, 0.30, 0.40]

os.makedirs("data", exist_ok=True)
os.makedirs("paper", exist_ok=True)

def kof(x, n):                    # angka -> teks dengan koma desimal
    return f"{x:.{n}f}".replace(".", ",")

def hit(Q, D, L):
    r = hitung(Q, D, L, EPS, K, T)
    return {k: float(v) for k, v in r.items()}

# ---------- 1. Tabel 12 skenario ----------
skenario = ([(f"A{i+1}", Q0, D, L0) for i, D in enumerate(D_LIST)] +
            [(f"B{i+1}", Q0, D0, L) for i, L in enumerate(L_LIST)] +
            [(f"C{i+1}", Q, D0, L0) for i, Q in enumerate(Q_LIST)])
with open("data/tabel_skenario.csv", "w", encoding="utf-8") as fc, \
     open("paper/tabel_skenario.tex", "w", encoding="utf-8") as ft:
    fc.write("kode,Q_Ls,D_mm,L_m,v_ms,Re,f,dPmayor_kPa,dPminor_kPa,dPtotal_kPa,head_m,Pkeran_kPa\n")
    for kode, Q, D, L in skenario:
        r = hit(Q, D, L)
        mayor, minor, tot = r["dP_major"]/1e3, r["dP_minor"]/1e3, r["dP_total"]/1e3
        fc.write(f"{kode},{Q},{D},{L},{r['v']:.5f},{r['Re']:.1f},{r['f']:.6f},"
                 f"{mayor:.5f},{minor:.5f},{tot:.5f},{r['head_m']:.4f},{PSUP-tot:.4f}\n")
        akhir = "\n" if kode == skenario[-1][0] else " \\\\\n"     # baris terakhir tanpa "\\"
        ft.write(f"{kode} & {kof(D,1)} & {kof(L,0)} & {kof(Q,2)} & {kof(r['v'],2)} & {r['Re']:.0f} & "
                 f"{kof(tot,2)} & {kof(PSUP-tot,1)}" + akhir)

# ---------- 2. Profil tekanan sepanjang pipa ----------
def profil(daftar, nama, normal=False):
    """daftar = [(D, L, Q), ...]; kolom pertama x (m). Tekanan turun lurus
    akibat gesekan, lalu turun lagi di sambungan/keran pada ujung pipa."""
    xmax = 1.0 if normal else max(L for _, L, _ in daftar)
    xs = np.linspace(0, xmax, 81)
    cols = []
    for D, L, Q in daftar:
        r = hit(Q, D, L); mayor, minor = r["dP_major"]/1e3, r["dP_minor"]/1e3
        if normal:
            c = [PSUP - mayor*x for x in xs]
        else:
            c = [PSUP - mayor*x/L if x <= L + 1e-9 else np.nan for x in xs]
        cols.append(c)
    with open(f"data/{nama}.csv", "w", encoding="utf-8") as f:
        f.write(("x_rel," if normal else "x_m,") + ",".join(h for h in HEAD[nama]) + "\n")
        for i, x in enumerate(xs):
            f.write(f"{x:.4f}," + ",".join("NaN" if np.isnan(c[i]) else f"{c[i]:.4f}" for c in cols) + "\n")
HEAD = {"profil_diameter": [f"D = {D} mm" for D in D_LIST],
        "profil_panjang": [f"L = {L} m" for L in L_LIST]}
profil([(D, L0, Q0) for D in D_LIST], "profil_diameter")
profil([(D0, L, Q0) for L in L_LIST], "profil_panjang", normal=True)

# ---------- 3. Kecepatan vs diameter (beberapa debit) ----------
Ds = np.arange(10, 40.01, 0.5)
with open("data/kecepatan_diameter.csv", "w", encoding="utf-8") as f:
    f.write("D_mm," + ",".join(f"Q = {Q} L/s" for Q in Q_LIST) + "\n")
    for D in Ds:
        f.write(f"{D:.1f}," + ",".join(f"{hit(Q, D, L0)['v']:.5f}" for Q in Q_LIST) + "\n")

# ---------- 4. dP dan Re vs debit (beberapa diameter) ----------
Qs = np.arange(0.10, 0.5001, 0.01)
Qre = np.arange(0.02, 0.5001, 0.01)
with open("data/dp_debit.csv", "w", encoding="utf-8") as f1, open("data/re_debit.csv", "w", encoding="utf-8") as f2:
    h = "Q_Ls," + ",".join(f"D = {D} mm" for D in D_LIST) + "\n"
    f1.write(h); f2.write(h)
    for Q in Qs:
        rs = [hit(Q, D, L0) for D in D_LIST]
        f1.write(f"{Q:.3f}," + ",".join(f"{r['dP_total']/1e3:.5f}" for r in rs) + "\n")
    for Q in Qre:
        f2.write(f"{Q:.3f}," + ",".join(f"{hit(Q, D, L0)['Re']:.1f}" for D in D_LIST) + "\n")

# ---------- 5. Porsi kehilangan mayor dan minor ----------
with open("data/porsi_kehilangan.csv", "w", encoding="utf-8") as f:
    f.write("D_mm,mayor_kPa,minor_kPa,persen_minor,persen_mayor\n")
    for D in D_LIST:
        r = hit(Q0, D, L0)
        f.write(f"{D},{r['dP_major']/1e3:.4f},{r['dP_minor']/1e3:.4f},{100*r['dP_minor']/r['dP_total']:.2f},{100*r['dP_major']/r['dP_total']:.2f}\n")

# ---------- 6. Tekanan tersisa di keran vs panjang (beberapa diameter) ----------
Ls = np.arange(2, 50.01, 1.0)
with open("data/tekanan_keran.csv", "w", encoding="utf-8") as f:
    f.write("L_m," + ",".join(f"D = {D} mm" for D in D_LIST) + "\n")
    for L in Ls:
        f.write(f"{L:.1f}," + ",".join(f"{PSUP - hit(Q0, D, L)['dP_total']/1e3:.4f}" for D in D_LIST) + "\n")

# ---------- 7. Sensitivitas relatif S = (x/T) dT/dx (beda hingga, +-1 persen) ----------
def sens(f_dp, x0):
    h = 0.01*x0
    return (f_dp(x0+h) - f_dp(x0-h))/(2*h) * x0 / f_dp(x0)
S = {"Diameter pipa": sens(lambda D: hit(Q0, D, L0)["dP_total"], D0),
     "Panjang pipa":  sens(lambda L: hit(Q0, D0, L)["dP_total"], L0),
     "Debit air":     sens(lambda Q: hit(Q, D0, L0)["dP_total"], Q0)}
with open("data/sensitivitas.csv", "w", encoding="utf-8") as f:
    f.write("parameter,S\n")
    for k, v in S.items(): f.write(f"{k},{v:.4f}\n")

# ---------- 8. sweep_diameter.csv & sweep_panjang.csv (sama seperti tombol Ekspor GUI) ----------
sd, sl = buat_sweep(Q0, EPS, K, T, D0, L0)
np.savetxt("data/sweep_diameter.csv", sd, delimiter=",", header="D_mm," + ",".join(f"L = {L} m" for L in L_LIST), comments="")
np.savetxt("data/sweep_panjang.csv", sl, delimiter=",", header="L_m," + ",".join(f"D = {D} mm" for D in D_LIST), comments="")

# ---------- ringkasan di layar ----------
print("=== SENSITIVITAS RELATIF (Tabel IV) ===")
for k, v in S.items(): print(f"{k:15s}: {kof(v,2)}")
print("\n=== TABEL 12 SKENARIO (data/tabel_skenario.csv) ===")
print(open("paper/tabel_skenario.tex", encoding="utf-8").read())
a, b = hit(Q0, 12.7, L0), hit(Q0, 32.0, L0)
print(f"dP total 12,7 / 32 mm = {a['dP_total']/b['dP_total']:.1f} kali")
print(f"tekanan keran: 12,7 mm L=40 m = {PSUP - hit(Q0,12.7,40)['dP_total']/1e3:.1f} kPa")
print("\nSelesai: file CSV di data/ dan tabel_skenario.tex di paper/")
