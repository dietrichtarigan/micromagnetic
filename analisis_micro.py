import os
import glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

print("==================================================")
print(" POST-PROCESSING: ANALISIS QUIVER DINDING DOMAIN  ")
print("==================================================\n")

materials = {
    'Cobalt': {'Ms': 1.4e6, 'Ku1': 5.3e5, 'cell': 2e-9},
    'FGT':    {'Ms': 3.76e5, 'Ku1': 1.46e6, 'cell': 1e-9}
}

cmap_z = LinearSegmentedColormap.from_list("RdBu_r", ["#053061", "#2166ac", "#4393c3", "#92c5de", "#d1e5f0", "#f7f7f7", "#fddbc7", "#f4a582", "#d6604d", "#b2182b", "#67001f"])

for mat_name, props in materials.items():
    print(f"[*] Mengekstrak dinamika domain {mat_name}...")
    
    out_dir = f"micro_{mat_name}.out"
    table_path = f"{out_dir}/table.txt"
    
    if not os.path.exists(table_path):
        print(f"    [!] File {table_path} tidak ditemukan. Lewati.")
        continue
        
    df = pd.read_csv(table_path, sep='\t')
    
    b_col = [c for c in df.columns if 'B_ext' in c and 'z' in c.lower()][0]
    mz_col = [c for c in df.columns if 'm' in c.lower() and 'z' in c.lower()][0]
    B_ext = df[b_col].values
    mz = df[mz_col].values
    
    npy_files = sorted(glob.glob(f"{out_dir}/*.npy"))
    
    if len(npy_files) > 0:
        # Cari frame di mana mz sedang berada di antara -0.95 dan 0.95 (transisi)
        transition_indices = np.where((mz > -0.95) & (mz < 0.95))[0]
        
        if len(transition_indices) > 0:
            step = max(1, len(transition_indices) // 3)
            selected_indices = transition_indices[::step][:3] # Ambil 3 frame saja agar gambar tidak terlalu panjang
            
            # Buat Grid Gambar: Kiri untuk Quiver 2D, Kanan untuk Profil 1D
            fig, axes = plt.subplots(len(selected_indices), 2, figsize=(16, 3 * len(selected_indices)))
            if len(selected_indices) == 1: axes = [axes]
            
            for i, idx in enumerate(selected_indices):
                data = np.load(npy_files[idx])
                data_sq = np.squeeze(data)
                
                # Ekstrak mx, my, mz dan proyeksikan ke 2D (Rata-rata sumbu Z)
                if data_sq.ndim == 4:
                    mx_map = np.mean(data_sq[0, :, :, :], axis=0)
                    my_map = np.mean(data_sq[1, :, :, :], axis=0)
                    mz_map = np.mean(data_sq[2, :, :, :], axis=0)
                else:
                    mx_map, my_map, mz_map = data_sq[0], data_sq[1], data_sq[2]
                
                # ====================================================
                # PANEL KIRI: 2D QUIVER PLOT
                # ====================================================
                ax_img = axes[i][0]
                # 1. Background Colormap (mz)
                im = ax_img.imshow(mz_map, cmap=cmap_z, vmin=-1, vmax=1, origin='lower', aspect='auto')
                
                # 2. Foreground Quiver (mx, my)
                # Subsampling (q_step) agar panah tidak terlalu padat dan menutupi warna
                q_step = 8 if mat_name == 'FGT' else 4 
                Y, X = np.mgrid[0:mz_map.shape[0], 0:mz_map.shape[1]]
                
                ax_img.quiver(X[::q_step, ::q_step], Y[::q_step, ::q_step], 
                              mx_map[::q_step, ::q_step], my_map[::q_step, ::q_step],
                              color='black', pivot='mid', scale=25, headwidth=4, alpha=0.8)
                
                ax_img.set_title(rf"Snapshot 2D (Medan: {B_ext[idx]:.3f} T)", fontweight='bold')
                ax_img.axis('off')
                
                # ====================================================
                # PANEL KANAN: PROFIL 1D CROSS-SECTION (Validasi Teori)
                # ====================================================
                ax_prof = axes[i][1]
                mid_y = mz_map.shape[0] // 2 # Ambil irisan melintang tepat di tengah pita
                x_axis = np.arange(mz_map.shape[1]) * (props['cell'] * 1e9) # Sumbu X dalam nanometer
                
                ax_prof.plot(x_axis, mx_map[mid_y, :], 'g-', lw=2, label=r'$m_x$ (Longitudinal)')
                ax_prof.plot(x_axis, my_map[mid_y, :], 'm-', lw=2, label=r'$m_y$ (Transversal)')
                ax_prof.plot(x_axis, mz_map[mid_y, :], 'b--', lw=2, label=r'$m_z$ (Out-of-Plane)')
                
                ax_prof.axhline(0, color='gray', lw=0.5, ls='-')
                ax_prof.set_ylim(-1.1, 1.1)
                ax_prof.set_xlim(0, max(x_axis))
                ax_prof.set_ylabel('Magnetisasi Ternormalisasi')
                ax_prof.set_title(rf"Profil 1D Tengah Pita (Validasi $\delta_w$)", fontweight='bold')
                ax_prof.grid(True, ls=':', alpha=0.6)
                if i == 0: ax_prof.legend(loc='upper right', fontsize=9, ncol=3)
                if i == len(selected_indices) - 1: ax_prof.set_xlabel('Posisi X (nm)')
            
            plt.suptitle(f'Analisis Dinding Domain Mikromagnetik: {mat_name}', fontweight='bold', fontsize=16, y=1.02)
            plt.tight_layout()
            
            out_img = f'Domain_Wall_Analysis_{mat_name}.png'
            plt.savefig(out_img, dpi=300, bbox_inches='tight')
            plt.close()
            print(f"    -> Analisis Quiver dan Profil 1D tersimpan: {out_img}")
        else:
            print("    -> Transisi terlalu cepat/tidak ada domain wall out-of-plane yang stabil.")

print("\n[*] Selesai! Silakan buka file gambar yang dihasilkan untuk membedah dinding domain.")