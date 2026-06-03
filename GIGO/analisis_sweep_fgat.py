import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

print("==================================================")
print(" ANALISIS SAPUAN MEDAN (B_ext) FGAT               ")
print("==================================================\n")

# Sesuaikan nama folder dengan nama file .mx3 Anda
# Jika file Anda bernama simulasi_fgat.mx3, foldernya simulasi_fgat.out
# Kita asumsikan foldernya bernama fgat_sweep.out untuk contoh ini
# Ganti path ini jika foldernya berbeda!
table_path = "fgat_sweep.out/table.txt" 

# Coba cari table.txt di folder terbaru yang berakhiran .out jika tidak spesifik
if not os.path.exists(table_path):
    out_folders = [d for d in os.listdir('.') if d.endswith('.out') and os.path.isdir(d)]
    if out_folders:
        out_folders.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        table_path = os.path.join(out_folders[0], "table.txt")
        print(f"[*] Menggunakan tabel dari folder terbaru: {out_folders[0]}")
    else:
        print("[!] File table.txt tidak ditemukan sama sekali.")
        exit()

# Membaca output tabel MuMax3
data = pd.read_csv(table_path, sep='\t')

# Pencarian nama kolom secara dinamis 
try:
    bz_col = [c for c in data.columns if 'B_extz' in c][0]
    mz_col = [c for c in data.columns if 'mz' in c][0]
    q_col  = [c for c in data.columns if 'topologicalcharge' in c.lower()][0]
except IndexError:
    print("\n[!] Gagal menemukan kolom data yang dibutuhkan di table.txt.")
    exit()

B_z = data[bz_col].values
m_z = data[mz_col].values
Q   = data[q_col].values

# ==================================================
# VISUALISASI DUAL-AXIS (M-H Curve & Q Phase)
# ==================================================
plt.style.use('seaborn-v0_8-paper')
fig, ax1 = plt.subplots(figsize=(9, 6))

# Plot 1: Rata-rata Magnetisasi (Kiri)
ax1.plot(B_z, m_z, 'b.-', linewidth=2, markersize=8, label='Magnetisasi $\langle m_z \\rangle$')
ax1.set_xlabel('Medan Magnet Eksternal $B_z$ (Tesla)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Rata-rata Magnetisasi $\langle m_z \\rangle$', color='b', fontsize=12, fontweight='bold')
ax1.tick_params(axis='y', labelcolor='b')
ax1.grid(True, linestyle='--', alpha=0.5)

# Plot 2: Topological Charge Q (Kanan)
ax2 = ax1.twinx()
ax2.plot(B_z, abs(Q), 'r.-', linewidth=2, markersize=8, label='Topological Charge $|Q|$')
ax2.set_ylabel('Jumlah Skyrmion Mutlak $|Q|$', color='r', fontsize=12, fontweight='bold')
ax2.tick_params(axis='y', labelcolor='r')

ax1.set_title('Respon Magnetisasi dan Evolusi Skyrmion FGaT', fontsize=14, fontweight='bold')
fig.tight_layout()

lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax2.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='center right')

output_file = 'FGaT_Sweep_Result.png'
plt.savefig(output_file, dpi=300)
print(f"[*] Selesai! Grafik berhasil disimpan sebagai '{output_file}'")