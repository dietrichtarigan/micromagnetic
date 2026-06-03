import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg') # Mode headless untuk cluster
import matplotlib.pyplot as plt
import os

print("==================================================")
print(" GENERATING PUBLICATION PHASE DIAGRAM (3 PANELS)  ")
print("==================================================\n")

# 1. Load data tabel MuMax3 dari path absolut
file_path = '/clusterfs/students/dtigan/mumax3.12_linux_cuda12.0/3-thermal-hysteresis.out/table.txt'

if not os.path.exists(file_path):
    print(f"[!] ERROR: File tidak ditemukan di {file_path}")
    exit()

df = pd.read_csv(file_path, sep='\t')

# 2. Deteksi kolom secara dinamis (menghindari error versi MuMax3)
bz_col = [c for c in df.columns if 'B_extz' in c][0]
mz_col = [c for c in df.columns if 'mz' in c][0]
q_col  = [c for c in df.columns if 'topologicalcharge' in c.lower()][0]

B_full = df[bz_col].values
mz_full = df[mz_col].values
Q_full = np.abs(df[q_col].values)

# Bersihkan noise numerik: Jika Q < 0.5 di medan saturasi tinggi, set ke 0
Q_full[(np.abs(B_full) > 0.25) & (Q_full < 0.8)] = 0.0

# 3. Pisahkan Sweep Naik dan Turun berdasarkan titik balik medan
# Ini krusial agar perhitungan dQ/dB tidak error/meledak di titik balik
diff_B = np.diff(B_full)
# Cari indeks di mana arah sweep berubah
turning_indices = np.where(np.sign(diff_B[:-1]) != np.sign(diff_B[1:]))[0] + 1
# Jangan pisahkan jika diff B = 0 (data kembar), filter titik balik asli
valid_turnings = [i for i in turning_indices if diff_B[i] != 0 and diff_B[i-1] != 0]
segments = np.split(np.arange(len(B_full)), valid_turnings)

# 4. Inisiasi Figure (3 Panel)
plt.style.use('seaborn-v0_8-paper')
fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)
fig.subplots_adjust(hspace=0.1)

labels = ['Initial Sweep', 'Sweep Turun', 'Sweep Naik']
colors = ['gray', 'blue', 'red']
styles = ['--', '-o', '-s']

for i, seg in enumerate(segments):
    if len(seg) < 2: continue
    
    B_seg = B_full[seg]
    mz_seg = mz_full[seg]
    Q_seg = Q_full[seg]
    
    # Perhitungan dQ/dB per segmen
    dB = np.gradient(B_seg)
    dQ = np.gradient(Q_seg)
    
    # Hindari pembagian dengan nol dengan np.errstate
    with np.errstate(divide='ignore', invalid='ignore'):
        dQ_dB = np.where(dB != 0, dQ / dB, 0.0)
        
    lbl = labels[i] if i < len(labels) else f'Sweep {i}'
    col = colors[i] if i < len(colors) else 'black'
    sty = styles[i] if i < len(styles) else '-'
    
    # Plotting
    axes[0].plot(B_seg, mz_seg, sty, color=col, ms=4, lw=1.5, label=lbl, alpha=0.8)
    axes[1].plot(B_seg, Q_seg, sty, color=col, ms=4, lw=1.5, label=lbl, alpha=0.8)
    axes[2].plot(B_seg, dQ_dB, '-', color=col, lw=1.5, label=lbl, alpha=0.8)

# =========================================================
# KOSMETIK DAN ANOTASI PUBLIKASI
# =========================================================
B_nuc = 0.16
B_ann = 0.22

# Panel A: Magnetisasi
axes[0].axhline(0, color='gray', lw=0.5, ls='--')
axes[0].set_ylabel(r'Normalized Magnetization $\langle m_z \rangle$', fontsize=11, fontweight='bold')
axes[0].set_ylim(-1.1, 1.1)
axes[0].legend(loc='lower right', frameon=True)
# Anotasi hanya difokuskan pada sisi positif (kuadran 1)
axes[0].annotate('Labyrinth\nDomain', xy=(0.05, 0.2), fontsize=10, ha='center', color='darkred', weight='bold')
axes[0].annotate('Skyrmion\nPhase', xy=(0.19, 0.55), fontsize=10, ha='center', color='darkgreen', weight='bold')
axes[0].annotate('Saturated\nFM', xy=(0.4, 0.8), fontsize=10, ha='center', color='navy', weight='bold')

# Panel B: Topological Charge
axes[1].set_ylabel(r'Topological Charge $|Q|$', fontsize=11, fontweight='bold')
axes[1].legend(loc='upper right', frameon=True)
axes[1].set_ylim(-0.2, max(Q_full) * 1.2)

# Panel C: dQ/dB (Sensitivitas Fase)
axes[2].axhline(0, color='black', lw=0.8, ls='--')
axes[2].set_ylabel(r'$d|Q|/d(\mu_0 H)$ (T$^{-1}$)', fontsize=11, fontweight='bold')
axes[2].set_xlabel(r'Applied Field $\mu_0 H_{ext}$ (T)', fontsize=12, fontweight='bold')
axes[2].legend(loc='lower right', frameon=True)

# Shading Jendela Skyrmion di Sisi Positif dan Negatif
for ax in axes:
    ax.axvspan(B_nuc, B_ann, alpha=0.15, color='green')
    ax.axvspan(-B_ann, -B_nuc, alpha=0.15, color='green') # Simetri histeresis
    ax.grid(True, linestyle=':', alpha=0.7)
    ax.tick_params(direction='in', top=True, right=True)

plt.suptitle('Quantitative Phase Diagram & Hysteresis of O-FGaT', fontsize=14, fontweight='bold', y=0.93)

output_file = 'Fig1_PhaseDiagram.pdf'
plt.savefig(output_file, dpi=300, bbox_inches='tight', format='pdf')
print(f"[*] Selesai! Grafik publikasi vektor telah disimpan sebagai '{output_file}'")