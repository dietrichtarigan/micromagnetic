import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

print("==================================================")
print(" ANALISIS HISTERESIS (B vs H) & FASE FGAT         ")
print("==================================================\n")

table_path = "hysteresis_full_fgat.out/table.txt" 

if not os.path.exists(table_path):
    out_folders = [d for d in os.listdir('.') if d.endswith('.out') and os.path.isdir(d)]
    if out_folders:
        out_folders.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        table_path = os.path.join(out_folders[0], "table.txt")
    else:
        print("[!] File table.txt tidak ditemukan.")
        exit()

data = pd.read_csv(table_path, sep='\t')

# Pencarian nama kolom dinamis
try:
    bz_col = [c for c in data.columns if 'B_extz' in c][0]
    mz_col = [c for c in data.columns if 'mz' in c][0]
    q_col  = [c for c in data.columns if 'topologicalcharge' in c.lower()][0]
except IndexError:
    print("[!] Gagal menemukan kolom data.")
    exit()

# 1. Ekstraksi Data Raw MuMax3
mu0_H_ext = data[bz_col].values  # Ini adalah mu0 * H (Tesla)
m_z_norm  = data[mz_col].values  # Ini adalah M_z / M_s (tanpa dimensi)
Q         = data[q_col].values   # Topological charge mutlak

# 2. Konversi ke Induksi Magnetik Fisis (B = mu0*H + mu0*M)
mu0 = 4 * np.pi * 1e-7
Ms  = 350000.0 # Nilai Ms FGaT eksperimental yang baru (A/m)

# Hitung mu0 * M_z
mu0_M = mu0 * Ms * m_z_norm

# Hitung Total Induksi B
B_total = mu0_H_ext + mu0_M

# 3. Pemisahan Cabang Turun dan Naik
min_idx = np.argmin(mu0_H_ext)
H_turun, B_turun, Q_turun = mu0_H_ext[:min_idx+1], B_total[:min_idx+1], Q[:min_idx+1]
H_naik, B_naik, Q_naik    = mu0_H_ext[min_idx+1:], B_total[min_idx+1:], Q[min_idx+1:]

# ==================================================
# VISUALISASI DUAL-AXIS (B vs mu0*H & Q Phase)
# ==================================================
plt.style.use('seaborn-v0_8-paper')
fig, ax1 = plt.subplots(figsize=(10, 6))

# Plot Histeresis B vs mu0*H (Kiri)
ax1.plot(H_turun, B_turun, 'b-', linewidth=2.5, label='Sweep Turun ($B_\mathrm{total}$)')
ax1.plot(H_naik, B_naik, 'b--', linewidth=2.5, label='Sweep Naik ($B_\mathrm{total}$)')

# Garis referensi B = mu0*H (Vakum)
limit_H = max(abs(mu0_H_ext))
ax1.plot([-limit_H, limit_H], [-limit_H, limit_H], 'k:', alpha=0.5, label='Vakum ($B = \mu_0H$)')

ax1.set_xlabel('Medan Magnet Eksternal $\mu_0 H_\mathrm{ext}$ (Tesla)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Induksi Magnetik Total $B$ (Tesla)', color='b', fontsize=12, fontweight='bold')
ax1.tick_params(axis='y', labelcolor='b')
ax1.grid(True, linestyle=':', alpha=0.7)

# Plot Topological Charge Q (Kanan)
ax2 = ax1.twinx()
ax2.plot(H_turun, abs(Q_turun), 'r-', linewidth=2, alpha=0.8, label='Sweep Turun ($|Q|$)')
ax2.plot(H_naik, abs(Q_naik), 'r--', linewidth=2, alpha=0.8, label='Sweep Naik ($|Q|$)')
ax2.set_ylabel('Topological Charge $|Q|$ (Populasi Skyrmion)', color='r', fontsize=12, fontweight='bold')
ax2.tick_params(axis='y', labelcolor='r')

# Highlight Jendela Fase (Area dengan populasi skyrmion signifikan)
sky_idx = np.where(abs(Q) > 5)[0]
if len(sky_idx) > 0:
    ax1.axvspan(np.min(mu0_H_ext[sky_idx]), np.max(mu0_H_ext[sky_idx]), color='green', alpha=0.1, label='Fase Skyrmion Lattice')

ax1.set_title('Kurva Histeresis Eksperimental ($B$ vs $H$) & Fase Skyrmion O-FGaT', fontsize=14, fontweight='bold')

lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax2.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='lower right')

plt.tight_layout()
plt.savefig('B_vs_H_FGaT.png', dpi=300)
print("[*] Selesai! Grafik histeresis fisis (B vs mu0H) telah disimpan sebagai 'B_vs_H_FGaT.png'.")