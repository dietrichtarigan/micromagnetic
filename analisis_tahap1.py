import os
import glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg') # Mode headless untuk klaster
import matplotlib.pyplot as plt

print("==================================================")
print(" POST-PROCESSING: OVERLAY DIAGRAM FASE (PNG)      ")
print("==================================================\n")

# Definisi properti variasi (untuk legenda dan warna grafik)
variations = {
    'A': {'Ku1': '1.0e5', 'Dind': '0.8e-3', 'color': 'blue', 'marker': 'o'},
    'B': {'Ku1': '2.0e5', 'Dind': '1.0e-3', 'color': 'green', 'marker': 's'},
    'C': {'Ku1': '3.0e5', 'Dind': '1.5e-3', 'color': 'red', 'marker': '^'}
}

# Inisialisasi 1 Gambar Induk dengan 3 Panel
plt.style.use('seaborn-v0_8-paper')
fig, axes = plt.subplots(3, 1, figsize=(8, 12), sharex=True)
fig.subplots_adjust(hspace=0.1)

# Flag untuk mengecek apakah ada data yang berhasil diproses
data_found = False

for name, props in variations.items():
    out_dir = f"var_{name}.out"
    table_path = f"{out_dir}/table.txt"
    
    if not os.path.exists(table_path):
        print(f"[!] Warning: {table_path} tidak ditemukan. Melewati variasi {name}.")
        continue
        
    print(f"[*] Mengekstrak data Variasi {name}...")
    data_found = True
    
    # Baca data tabel
    df = pd.read_csv(table_path, sep='\t')
    bz_col = [c for c in df.columns if 'B_extz' in c][0]
    mz_col = [c for c in df.columns if 'mz' in c][0]
    q_col  = [c for c in df.columns if 'topologicalcharge' in c.lower()][0]
    
    B_ext = df[bz_col].values
    mz = df[mz_col].values
    Q = np.abs(df[q_col].values)
    
    # Filter galat numerik Q di fasa saturasi
    Q[(B_ext > 0.4) & (Q < 0.8)] = 0.0
    
    # Gradien turunan dQ/dB
    with np.errstate(divide='ignore', invalid='ignore'):
        dQ_dB = np.gradient(Q, B_ext)
        
    # Setup Kosmetik Kurva
    lbl = f"Var {name} ($K_u$={props['Ku1']}, $D$={props['Dind']})"
    col = props['color']
    mk = props['marker']
    
    # Tumpuk (Overlay) kurva ke masing-masing panel
    axes[0].plot(B_ext, mz, marker=mk, color=col, ms=4, lw=1.5, label=lbl, alpha=0.8)
    axes[1].plot(B_ext, Q, marker=mk, color=col, ms=4, lw=1.5, label=lbl, alpha=0.8)
    axes[2].plot(B_ext, dQ_dB, marker=mk, color=col, ms=4, lw=1.5, label=lbl, alpha=0.8)

if not data_found:
    print("\n[!] TIDAK ADA DATA UNTUK DIPLOT. Pastikan generator_tahap1.sh sudah selesai berjalan.")
    exit()

# =========================================================
# KOSMETIK DAN ANOTASI (Berlaku untuk semua kurva)
# =========================================================

# Panel A: Magnetisasi
axes[0].axhline(0, color='gray', lw=0.5, ls='--')
axes[0].set_ylabel(r'Normalized Mag. $\langle m_z \rangle$', fontweight='bold', fontsize=11)
axes[0].legend(loc='lower right', frameon=True, fontsize=9)
axes[0].grid(True, ls=':', alpha=0.6)

# Panel B: Topological Charge
axes[1].set_ylabel(r'Topological Charge $|Q|$', fontweight='bold', fontsize=11)
axes[1].legend(loc='upper right', frameon=True, fontsize=9)
axes[1].grid(True, ls=':', alpha=0.6)
axes[1].set_ylim(-0.5, 6) # Skala ini bisa Anda ubah jika Q membludak

# Panel C: dQ/dB (Sensitivitas Fase)
axes[2].axhline(0, color='black', lw=0.8, ls='--')
axes[2].set_xlabel(r'Applied Field $\mu_0 H_{ext}$ (T)', fontweight='bold', fontsize=12)
axes[2].set_ylabel(r'$d|Q|/dB$ (T$^{-1}$)', fontweight='bold', fontsize=11)
axes[2].legend(loc='lower right', frameon=True, fontsize=9)
axes[2].grid(True, ls=':', alpha=0.6)

for ax in axes:
    ax.tick_params(direction='in', top=True, right=True)

plt.tight_layout()

# Simpan sebagai 1 file PNG gabungan
output_file = 'Overlay_Phase_Diagram_Tahap1.png'
plt.savefig(output_file, dpi=300, bbox_inches='tight')
plt.close()
print(f"\n[*] Selesai! Grafik gabungan 3 variasi telah disimpan sebagai '{output_file}'")