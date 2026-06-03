import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

print("==================================================")
print(" ANALISIS HISTERESIS & SKYRMION PHASE WINDOW      ")
print("==================================================\n")

table_path = "hysteresis_fgat.out/table.txt"

if not os.path.exists(table_path):
    print("[!] File table.txt tidak ditemukan. Eksekusi MuMax3 terlebih dahulu.")
    exit()

# Membaca output tabel MuMax3
data = pd.read_csv(table_path, sep='\t')

# Ambil kolom yang relevan (sesuaikan nama kolom bawaan MuMax3)
B_z = data['B_extz (T)'].values
m_z = data['mz ()'].values
Q   = data['topologicalcharge ()'].values

# ==================================================
# VISUALISASI DUAL-AXIS (M-H Curve & Q Phase)
# ==================================================
plt.style.use('seaborn-v0_8-paper')
fig, ax1 = plt.subplots(figsize=(9, 6))

# Plot 1: Kurva Histeresis M-H (Kiri)
ax1.plot(B_z, m_z, 'b.-', linewidth=2, label='Magnetisasi $\langle m_z \\rangle$')
ax1.set_xlabel('Medan Magnet Eksternal $B_z$ (Tesla)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Rata-rata Magnetisasi $\langle m_z \\rangle$', color='b', fontsize=12, fontweight='bold')
ax1.tick_params(axis='y', labelcolor='b')
ax1.grid(True, linestyle='--', alpha=0.5)

# Plot 2: Topological Charge Q (Kanan)
ax2 = ax1.twinx()
ax2.plot(B_z, abs(Q), 'r.-', linewidth=2, label='Topological Charge $|Q|$')
ax2.set_ylabel('Jumlah Skyrmion Mutlak $|Q|$', color='r', fontsize=12, fontweight='bold')
ax2.tick_params(axis='y', labelcolor='r')

# Identifikasi Jendela Fase (Area dengan Q signifikan, misal > 5)
q_threshold = 5
skyrmion_indices = np.where(abs(Q) > q_threshold)[0]

if len(skyrmion_indices) > 0:
    B_min_sky = np.min(B_z[skyrmion_indices])
    B_max_sky = np.max(B_z[skyrmion_indices])
    # Arsiran Jendela Fase
    ax1.axvspan(B_min_sky, B_max_sky, color='red', alpha=0.15, label='Jendela Skyrmion')
    ax1.axvspan(-B_max_sky, -B_min_sky, color='red', alpha=0.15)
    print(f"[*] Jendela Fase Skyrmion Terdeteksi pada |B| = {abs(B_min_sky):.2f} T hingga {abs(B_max_sky):.2f} T")
else:
    print("[!] Tidak ada fase Skyrmion Lattice yang terdeteksi. Sistem mungkin langsung kolaps ke Helical/Saturasi.")

ax1.set_title('Kurva Histeresis dan Jendela Fase Skyrmion FGaT', fontsize=14, fontweight='bold')
fig.tight_layout()

# Gabungkan legenda
lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax2.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper left')

plt.savefig('FGaT_Phase_Hysteresis.png', dpi=300)
print("[*] Grafik berhasil disimpan sebagai 'FGaT_Phase_Hysteresis.png'")