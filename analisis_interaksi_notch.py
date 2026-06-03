import os
import glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

print("==================================================")
print(" POST-PROCESSING: ANALISIS DINAMIS PINNING NOTCH  ")
print("==================================================\n")

cell = 1e-9  
notch_depths = [0, 10, 20]

# PERBAIKAN: sharex=False agar setiap panel punya skala X mandiri
fig, axes = plt.subplots(3, 1, figsize=(10, 12), sharex=False)
fig.subplots_adjust(hspace=0.35) # Jarak diperlebar agar label X tidak bertabrakan

for i, depth in enumerate(notch_depths):
    out_dir = f"pinning_FGT_{depth}nm.out"
    print(f"[*] Memindai pergerakan dinding di: {out_dir}")
    
    npy_files = sorted(glob.glob(os.path.join(out_dir, "*.npy")))
    if not npy_files:
        print(f"    [!] Tidak ada file .npy. Melewati.")
        continue
        
    best_file = None
    min_dist_to_notch = float('inf')
    best_mx, best_my, best_mz = None, None, None
    best_xw, best_xw_idx = 0, 0
    best_x_axis = None
    
    for npy_file in npy_files:
        data = np.load(npy_file)
        data_sq = np.squeeze(data)
        
        if data_sq.ndim == 4:
            mid_z, mid_y = data_sq.shape[1] // 2, data_sq.shape[2] // 2
            mx_1d = data_sq[0, mid_z, mid_y, :]
            my_1d = data_sq[1, mid_z, mid_y, :]
            mz_1d = data_sq[2, mid_z, mid_y, :]
        else:
            mid_y = data_sq.shape[1] // 2
            mx_1d = data_sq[0, mid_y, :]
            my_1d = data_sq[1, mid_y, :]
            mz_1d = data_sq[2, mid_y, :]
            
        nx_total = len(mz_1d)
        x_axis = (np.arange(nx_total) - nx_total/2) * cell * 1e9
        
        rho_wall = np.abs(np.gradient(mz_1d, x_axis))
        xw_idx = np.argmax(rho_wall)
        xw = x_axis[xw_idx]
        
        dist_to_notch = abs(xw - 0.0) 
        
        if dist_to_notch < min_dist_to_notch:
            min_dist_to_notch = dist_to_notch
            best_file = npy_file
            best_xw = xw
            best_xw_idx = xw_idx
            best_mx, best_my, best_mz = mx_1d, my_1d, mz_1d
            best_x_axis = x_axis
            
    if best_file is None:
        continue
        
    mx_w = best_mx[best_xw_idx]
    my_w = best_my[best_xw_idx]
    eta = (abs(mx_w) - abs(my_w)) / (abs(mx_w) + abs(my_w) + 1e-12)
    
    wall_type = "Néel" if eta > 0.5 else "Bloch" if eta < -0.5 else "Campuran"
    
    print(f"    -> Interaksi Ditemukan di  : {os.path.basename(best_file)} (x_w = {best_xw:.1f} nm)")
    print(f"    -> Parameter Eta Terukur   : {eta:.4f} ({wall_type})")
    
    ax = axes[i]
    zoom = 30 # Rentang fokus +/- 30 nm dari pusat dinding
    
    # Plot keseluruhan pita, biarkan set_xlim yang memotongnya
    ax.plot(best_x_axis, best_mx, 'g-s', ms=3, lw=2, label=r'$m_x$ (Longitudinal / Néel)')
    ax.plot(best_x_axis, best_my, 'm-^', ms=3, lw=2, label=r'$m_y$ (Transversal / Bloch)')
    ax.plot(best_x_axis, best_mz, 'b-o', ms=3, lw=2, label=r'$m_z$ (Out-of-Plane)')
        
    if depth > 0:
        notch_width = 20
        ax.axvspan(-notch_width/2, notch_width/2, color='gray', alpha=0.2, label=f'Batas Geometri Notch')
        
    ax.axvline(best_xw, color='k', ls='--', lw=1.5, alpha=0.8, label='Posisi Pusat Dinding')
    ax.axhline(0, color='gray', lw=1, ls='-')
    
    # PERBAIKAN: Fokuskan kamera tepat di pusat dinding masing-masing
    ax.set_xlim(best_xw - zoom, best_xw + zoom)
    ax.set_ylim(-1.15, 1.15)
    
    ax.set_ylabel('Magnetisasi', fontweight='bold', fontsize=11)
    ax.set_xlabel('Koordinat X Relatif Pusat Pita (nm)', fontsize=11, fontweight='bold')
    ax.set_title(rf"Interaksi Dinding pada Notch {depth} nm ($\eta = {eta:.2f}$, {wall_type})", fontweight='bold')
    
    if i == 0:
        ax.legend(loc='lower left', fontsize=9, ncol=2)
        
    ax.grid(True, ls=':', alpha=0.6)

plt.suptitle('Analisis Simultan Distorsi Magnetisasi di Area Pinning (Notch)', fontsize=15, fontweight='bold', y=0.95)
out_file = "Komparasi_Interaksi_Notch.png"
plt.savefig(out_file, dpi=300, bbox_inches='tight')
plt.close()
print(f"\n[*] Plot simultan dengan skala X independen berhasil dirender ke: {out_file}")