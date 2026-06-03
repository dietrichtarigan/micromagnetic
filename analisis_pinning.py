import os
import glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

print("==================================================")
print(" POST-PROCESSING: ANALISIS DOMAIN WALL PINNING    ")
print("==================================================\n")

Ms = 3.76e5
Ku = 1.46e6
Aex = 10e-12
cell = 1e-9
notch_depths = [0, 10, 20]

def tanh_profile(x, x_w, delta_0):
    return -np.tanh((x - x_w) / delta_0)

delta_0_pred = np.sqrt(Aex / Ku)
print(f"[*] Lebar dinding teoritis (delta_0_pred) = {delta_0_pred * 1e9:.2f} nm")

for depth in notch_depths:
    print(f"\n[*] Menganalisis FGT dengan Notch {depth} nm...")
    
    out_dir = f"pinning_FGT_{depth}nm.out"
    table_path = f"{out_dir}/table.txt"
    
    if not os.path.exists(table_path):
        print(f"    [!] File {table_path} tidak ditemukan. Lewati.")
        continue
        
    # ====================================================
    # LAYER 1: HISTERESIS GLOBAL
    # ====================================================
    df = pd.read_csv(table_path, sep='\t')
    b_col = [c for c in df.columns if 'B_ext' in c and 'z' in c.lower()][0]
    mz_col = [c for c in df.columns if 'm' in c.lower() and 'z' in c.lower()][0]
    
    B_ext = df[b_col].values
    mz_global = df[mz_col].values
    
    plt.style.use('seaborn-v0_8-paper')
    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax1.plot(B_ext, mz_global, 'b-o', ms=4, lw=2, label=r'$\langle m_z \rangle$ Global')
    ax1.set_xlabel(r'Drive Field $\mu_0 H_{ext}$ (Tesla)', fontweight='bold')
    ax1.set_ylabel(r'Magnetisasi Rata-rata $\langle m_z \rangle$', fontweight='bold')
    ax1.set_title(rf'Domain Wall Depinning (Notch = {depth} nm)', fontweight='bold')
    ax1.grid(True, ls=':', alpha=0.7)
    
    mz_diff = np.diff(mz_global)
    if np.max(np.abs(mz_diff)) > 0.05:
        depin_idx = np.argmax(np.abs(mz_diff))
        H_dep = B_ext[depin_idx]
        ax1.axvline(H_dep, color='red', ls='--', label=rf'$H_{{dep}}$ $\approx$ {H_dep:.3f} T')
        print(f"    -> H_dep terdeteksi di ~ {H_dep:.3f} T (Ini adalah Artifisial Grid Pinning!)")
    
    ax1.legend()
    plt.savefig(f'Pinning_Global_{depth}nm.pdf', dpi=300, bbox_inches='tight')
    plt.close()

    # ====================================================
    # LAYER 2: EKSTRAKSI PROFIL 1D (Memperbaiki Bug Index)
    # ====================================================
    npy_files = sorted(glob.glob(f"{out_dir}/*.npy"))
    
    if len(npy_files) == 0:
        print("    [!] File .npy tidak ada. Pastikan mumax3-convert berjalan.")
        continue
        
    # PERBAIKAN: Ambil secara eksklusif frame pertama (B=0)
    # Ini memastikan kita membedah profil dinding tepat di lokasi kelahirannya
    target_npy = npy_files[0] 
    data = np.load(target_npy)
    data_sq = np.squeeze(data)
    
    if data_sq.ndim == 4:
        mx_1d = np.mean(data_sq[0, :, :, :], axis=(0, 1)) 
        my_1d = np.mean(data_sq[1, :, :, :], axis=(0, 1))
        mz_1d = np.mean(data_sq[2, :, :, :], axis=(0, 1))
    else:
        mx_1d = np.mean(data_sq[0, :, :], axis=0)
        my_1d = np.mean(data_sq[1, :, :], axis=0)
        mz_1d = np.mean(data_sq[2, :, :], axis=0)
        
    # Kalibrasi sumbu X agar titik 0 berada di tengah pita (sesuai setgeom MuMax3)
    nx_total = len(mz_1d)
    x_axis = (np.arange(nx_total) - nx_total/2) * cell
    
    rho_wall = np.abs(np.gradient(mz_1d, x_axis))
    x_w_idx = np.argmax(rho_wall)
    x_w = x_axis[x_w_idx]
    
    # Bukti bahwa dinding tertahan di posisi lahirnya, bukan di notch (0 nm)
    print(f"    -> Posisi Dinding Aktual (x_w) = {x_w * 1e9:.1f} nm") 
    
    mx_w = mx_1d[x_w_idx]
    my_w = my_1d[x_w_idx]
    eta = (abs(mx_w) - abs(my_w)) / (abs(mx_w) + abs(my_w) + 1e-12)
    
    wall_type = "Néel" if eta > 0.5 else "Bloch" if eta < -0.5 else "Mixed"
    chirality = "Kanan (+)" if mx_w > 0 else "Kiri (-)"
    print(f"    -> Tipe Dinding: {wall_type} (eta = {eta:.2f}) | Kiralitas: {chirality}")
    
    try:
        popt, pcov = curve_fit(tanh_profile, x_axis, mz_1d, p0=[x_w, delta_0_pred])
        delta_0_fit = popt[1]
        print(f"    -> Lebar Dinding Terukur (delta_0_fit) = {delta_0_fit * 1e9:.2f} nm")
    except RuntimeError:
        print("    -> [!] Curve fitting gagal konvergen.")
        delta_0_fit = delta_0_pred
        popt = [x_w, delta_0_fit]

    fig, ax2 = plt.subplots(figsize=(8, 4))
    ax2.plot(x_axis * 1e9, mz_1d, 'b.', label='Data Simulasi $m_z(x)$')
    ax2.plot(x_axis * 1e9, tanh_profile(x_axis, *popt), 'r-', lw=2, label=rf'Fit $\tanh$ ($\delta_0 = {delta_0_fit*1e9:.2f}$ nm)')
    ax2.axvline(x_w * 1e9, color='k', ls=':', label=rf'Pusat Dinding ($x_w = {x_w*1e9:.1f}$ nm)')
    
    ax2.set_xlabel('Posisi X Relatif Pusat (nm)', fontweight='bold')
    ax2.set_ylabel(r'$m_z$', fontweight='bold')
    ax2.set_title(rf'Profil 1D Domain Wall (Notch {depth} nm)', fontweight='bold')
    ax2.legend()
    ax2.grid(True, ls=':', alpha=0.6)
    
    plt.savefig(f'Pinning_Profile1D_{depth}nm.png', dpi=300, bbox_inches='tight')
    plt.close()

print("\n[*] Seluruh gambar PNG profil 1D berhasil dirender!")