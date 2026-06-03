import os
import subprocess
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg') # Mode headless untuk klaster
import matplotlib.pyplot as plt
import glob

print("==================================================")
print(" MASTER CONTROLLER: OTOMATISASI FASE FGAT (TAHAP 1)")
print("==================================================\n")

# ==================================================
# 1. DEFINISI VARIASI PARAMETER (Kombinasi A, B, C)
# ==================================================
variations = {
    'A': {'Ku1': 1.0e5, 'Dind': 0.8e-3},
    'B': {'Ku1': 2.0e5, 'Dind': 1.0e-3},
    'C': {'Ku1': 3.0e5, 'Dind': 1.5e-3}
}

# Template MuMax3 (Disesuaikan untuk Tahap 1: T=0, relax)
mx3_template = """
// TAHAP 1 — PHASE MAPPING DETERMINISTIK (Variasi {name})
SetGridsize(256, 128, 1)
SetCellsize(2e-9, 2e-9, 10e-9)

track       := cuboid(400e-9, 200e-9, 10e-9)
notch_atas  := cylinder(80e-9, 10e-9).transl(0, 100e-9, 0)
notch_bawah := cylinder(80e-9, 10e-9).transl(0, -100e-9, 0)
device      := track.sub(notch_atas.add(notch_bawah))
setgeom(device)

Msat  = 2.5e5
Aex   = 7.5e-12
AnisU = vector(0, 0, 1)

Ku1   = {ku1}
Dind  = {dind}

alpha = 0.5
Temp  = 0
SetSolver(5)
MaxErr = 1e-5

TableAdd(B_ext)
TableAdd(m.comp(2))
TableAdd(ext_topologicalcharge)

m = randomMag()
B_ext = vector(0, 0, 0)
relax()
save(m)
TableSave()

for B := 0.01; B <= 1.00; B += 0.01 {{
    B_ext = vector(0, 0, B)
    relax()
    TableSave()
    
    // Simpan data spasial di area potensial skyrmion
    if (B >= 0.05 && B <= 0.60) {{
        save(m)
    }}
}}
"""

# ==================================================
# 2. LOOP EKSEKUSI UTAMA
# ==================================================
for name, params in variations.items():
    print(f"\n[*] MEMULAI EKSEKUSI VARIASI {name} (Ku1={params['Ku1']}, D={params['Dind']})")
    
    # A. Generate file .mx3
    filename = f"var_{name}.mx3"
    with open(filename, 'w') as f:
        f.write(mx3_template.format(name=name, ku1=params['Ku1'], dind=params['Dind']))
    
    out_dir = f"var_{name}.out"
    
    # B. Jalankan MuMax3 (Subprocess)
    print(f"    -> Menjalankan mumax3 {filename}...")
    subprocess.run(["mumax3", filename], stdout=subprocess.DEVNULL)
    
    # C. Konversi OVF ke NPY (Metode yang Anda minta)
    print(f"    -> Mengonversi OVF ke NPY...")
    subprocess.run(f"mumax3-convert -numpy {out_dir}/*.ovf", shell=True, stdout=subprocess.DEVNULL)
    
    # D. Analisis Data & Plotting Phase Diagram
    print(f"    -> Memproses grafik Phase Diagram...")
    table_path = f"{out_dir}/table.txt"
    if os.path.exists(table_path):
        df = pd.read_csv(table_path, sep='\t')
        bz_col = [c for c in df.columns if 'B_extz' in c][0]
        mz_col = [c for c in df.columns if 'mz' in c][0]
        q_col  = [c for c in df.columns if 'topologicalcharge' in c.lower()][0]
        
        B_ext = df[bz_col].values
        mz = df[mz_col].values
        Q = np.abs(df[q_col].values)
        
        # Bersihkan noise
        Q[(B_ext > 0.4) & (Q < 0.8)] = 0.0
        dQ_dB = np.gradient(Q, B_ext)
        
        # Plotting 3 Panel
        plt.style.use('seaborn-v0_8-paper')
        fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)
        
        axes[0].plot(B_ext, mz, 'b-o', ms=4, lw=1.5, label=r'$\langle m_z \rangle$')
        axes[0].set_ylabel(r'Mag. $\langle m_z \rangle$', fontweight='bold')
        axes[0].legend(loc='lower right')
        axes[0].grid(True, ls=':', alpha=0.6)
        
        axes[1].plot(B_ext, Q, 'r-s', ms=4, lw=1.5, label=r'$|Q|$')
        axes[1].set_ylabel(r'Topological Charge $|Q|$', fontweight='bold')
        axes[1].legend(loc='upper right')
        axes[1].grid(True, ls=':', alpha=0.6)
        
        axes[2].plot(B_ext, dQ_dB, 'g-^', ms=4, lw=1.5, label=r'$d|Q|/dB$')
        axes[2].set_xlabel(r'Applied Field $\mu_0 H_{ext}$ (T)', fontweight='bold')
        axes[2].set_ylabel(r'$d|Q|/dB$ (T$^{-1}$)', fontweight='bold')
        axes[2].legend(loc='upper right')
        axes[2].grid(True, ls=':', alpha=0.6)
        
        plt.suptitle(f'Phase Diagram: Variasi {name} ($K_{{u1}}$={params["Ku1"]:.1e}, $D$={params["Dind"]:.1e})', fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'Phase_Diagram_Var_{name}.pdf', dpi=300)
        plt.close()

    # E. Analisis NPY (Plotting Snapshot Spasial Visual)
    print(f"    -> Memproses Snapshot Spasial dari .npy...")
    npy_files = sorted(glob.glob(f"{out_dir}/*.npy"))
    
    if len(npy_files) > 0:
        # Pilih 4 frame untuk representasi: Awal, 2 frame tengah, dan Akhir
        idx_to_plot = [0, len(npy_files)//3, 2*len(npy_files)//3, -1]
        
        fig, axes = plt.subplots(1, 4, figsize=(16, 4))
        for i, idx in enumerate(idx_to_plot):
            if idx >= len(npy_files): continue
            
            # Load numpy array
            data = np.load(npy_files[idx])
            data_sq = np.squeeze(data)
            mz_map = data_sq[2, :, :] if data_sq.ndim == 3 else data_sq
            
            # Plot Colormap (Biru = -1 (inti skyrmion), Merah = +1 (saturasi))
            im = axes[i].imshow(mz_map, cmap='RdBu_r', vmin=-1, vmax=1, origin='lower')
            axes[i].set_title(f"Snapshot Step {idx}", fontweight='bold')
            axes[i].axis('off')
            
        plt.suptitle(f'Spatial Evolution - Variasi {name}', fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'Spatial_Snapshots_Var_{name}.png', dpi=300)
        plt.close()

print("\n[*] SELURUH PROSES SELESAI. Silakan cek PDF dan PNG yang dihasilkan.")