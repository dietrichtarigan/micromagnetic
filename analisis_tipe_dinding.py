import os
import glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

print("==================================================")
print(" POST-PROCESSING: IDENTIFIKASI TIPE DOMAIN WALL   ")
print("==================================================\n")

cell = 1e-9  # Resolusi 1 nm
out_dirs = sorted(glob.glob("pinning_FGT_*nm.out"))

if not out_dirs:
    print("[!] Tidak ada folder output pinning_FGT yang ditemukan.")
    exit()

for out_dir in out_dirs:
    print(f"\n[*] Menginterogasi struktur dinding domain di: {out_dir}")
    
    # Ambil eksklusif frame pertama (B = 0) untuk melihat kondisi natural DW
    npy_files = sorted(glob.glob(os.path.join(out_dir, "m000000.npy")))
    if not npy_files:
        print(f"    [!] File m000000.npy tidak ditemukan. Melewati.")
        continue
        
    data = np.load(npy_files[0])
    data_sq = np.squeeze(data)
    
    # 1. EKSTRAKSI PROFIL TENGAH (Midline Extraction)
    # Sesuai teori: mengambil garis melintang tepat di tengah pita (y=50nm, z=2nm)
    if data_sq.ndim == 4:
        mid_z = data_sq.shape[1] // 2
        mid_y = data_sq.shape[2] // 2
        mx_1d = data_sq[0, mid_z, mid_y, :]
        my_1d = data_sq[1, mid_z, mid_y, :]
        mz_1d = data_sq[2, mid_z, mid_y, :]
    else:
        mid_y = data_sq.shape[1] // 2
        mx_1d = data_sq[0, mid_y, :]
        my_1d = data_sq[1, mid_y, :]
        mz_1d = data_sq[2, mid_y, :]
        
    nx_total = len(mz_1d)
    x_axis = (np.arange(nx_total) - nx_total/2) * cell * 1e9 # Sumbu X dalam nm (0 di tengah)
    
    # 2. DETEKSI POSISI PUSAT DINDING (x_w)
    # Dicari dari titik di mana gradien mz maksimum (paling curam)
    rho_wall = np.abs(np.gradient(mz_1d, x_axis))
    x_w_idx = np.argmax(rho_wall)
    x_w = x_axis[x_w_idx]
    
    # 3. EVALUASI PARAMETER TIPE DINDING (eta) & KIRALITAS
    mx_w = mx_1d[x_w_idx]
    my_w = my_1d[x_w_idx]
    
    # Formula dari derivasi: eta = (|mx| - |my|) / (|mx| + |my|)
    eta = (abs(mx_w) - abs(my_w)) / (abs(mx_w) + abs(my_w) + 1e-12)
    
    wall_type = "Néel" if eta > 0.5 else "Bloch" if eta < -0.5 else "Campuran (Mixed)"
    chirality = "Kanan (+x)" if mx_w > 0 else "Kiri (-x)" if mx_w < 0 else "N/A"
    
    print(f"    -> Posisi Pusat (x_w)  : {x_w:.1f} nm")
    print(f"    -> Magnitudo mx, my    : mx = {mx_w:.4f}, my = {my_w:.4f}")
    print(f"    -> Parameter (eta)     : {eta:.4f}")
    print(f"    -> Identifikasi Teori  : Dinding {wall_type} dengan Kiralitas {chirality}")
    
    # 4. PLOTTING VISUALISASI PROFIL LOKAL
    plt.style.use('seaborn-v0_8-paper')
    fig, ax = plt.subplots(figsize=(8, 5))
    
    # Hanya memplot area di sekitar dinding domain (zoom in +/- 15 nm dari pusat)
    zoom_window = 15 
    mask = (x_axis >= x_w - zoom_window) & (x_axis <= x_w + zoom_window)
    
    ax.plot(x_axis[mask], mx_1d[mask], 'g-s', ms=4, lw=2, label=r'$m_x$ (Longitudinal / Néel)')
    ax.plot(x_axis[mask], my_1d[mask], 'm-^', ms=4, lw=2, label=r'$m_y$ (Transversal / Bloch)')
    ax.plot(x_axis[mask], mz_1d[mask], 'b-o', ms=4, lw=2, label=r'$m_z$ (Out-of-Plane)')
    
    ax.axvline(x_w, color='k', ls='--', alpha=0.7, label=f'Pusat Dinding ($x_w$)')
    ax.axhline(0, color='gray', lw=1, ls='-')
    
    depth_str = out_dir.split('_')[-1].replace('.out', '')
    ax.set_title(f"Anatomi Dinding Domain FGT (Notch {depth_str})", fontsize=14, fontweight='bold')
    ax.set_xlabel('Posisi X (nm)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Magnetisasi Ternormalisasi', fontsize=12, fontweight='bold')
    
    # Anotasi Teks di dalam plot
    ax.text(0.05, 0.95, rf"$\eta$ = {eta:.2f} ({wall_type})", transform=ax.transAxes, 
            fontsize=12, fontweight='bold', bbox=dict(facecolor='white', alpha=0.8, edgecolor='gray'))
            
    ax.legend(loc='lower right', frameon=True)
    ax.grid(True, ls=':', alpha=0.6)
    
    out_file = f"Tipe_Dinding_{depth_str}.png"
    plt.savefig(out_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"    -> Grafik anatomi dinding dirender ke: {out_file}")

print("\n[*] Seluruh analisis tipe dinding selesai dieksekusi!")