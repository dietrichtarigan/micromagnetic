import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import glob
import os
import math

print("==================================================")
print(" ANALISIS H2: TRANSISI BLOCH-NÉEL WALL            ")
print("==================================================\n")

# Parameter Teori
A = 15e-12
Ku = 3e6
Ms = 1.36e6
mu0 = 4 * math.pi * 1e-7
K_d = 0.5 * mu0 * Ms**2
sigma_dw = 4 * math.sqrt(A * Ku)
tc_teori = (sigma_dw / K_d) * 1e9 # Konversi ke nm

print(f"[*] Teori Analitik Kittel: tc terprediksi di ~{tc_teori:.1f} nm")

folders = glob.glob("Sim_Tahap2_t*.out")
results = []

for folder in folders:
    # Ekstrak ketebalan dari nama folder
    try:
        t_val = int(folder.split('_t')[1].replace('nm.out', ''))
    except:
        continue
        
    npy_files = sorted(glob.glob(os.path.join(folder, "m*.npy")))
    if not npy_files: continue
    
    data = np.load(npy_files[-1])
    data_sq = np.squeeze(data)
    
    # Pastikan data mengandung ke-3 komponen (X, Y, Z)
    if data_sq.ndim < 3 or data_sq.shape[0] != 3:
        print(f"[!] Data {folder} tidak memiliki komponen X, Y, Z lengkap.")
        continue
        
    mx = data_sq[0, :, :] if data_sq.ndim == 3 else data_sq[0, 0, :, :]
    my = data_sq[1, :, :] if data_sq.ndim == 3 else data_sq[1, 0, :, :]
    mz = data_sq[2, :, :] if data_sq.ndim == 3 else data_sq[2, 0, :, :]
    
    # Ambil garis tengah lintasan
    mid_y = mx.shape[0] // 2
    mz_1d = mz[mid_y, :]
    
    # Cari indeks di mana m_z memotong 0 (pusat dinding domain)
    center_idx = np.argmin(np.abs(mz_1d))
    
    # Ambil nilai m_x dan m_y absolut di pusat dinding
    mx_center = abs(mx[mid_y, center_idx])
    my_center = abs(my[mid_y, center_idx])
    
    results.append((t_val, mx_center, my_center))

results.sort(key=lambda x: x[0])
t_arr = np.array([r[0] for r in results])
mx_arr = np.array([r[1] for r in results])
my_arr = np.array([r[2] for r in results])

# Visualisasi
plt.style.use('seaborn-v0_8-paper')
fig, ax = plt.subplots(figsize=(8, 5))

ax.plot(t_arr, mx_arr, 'o-', color='crimson', linewidth=2, label='$|m_x|$ (Komponen Néel)')
ax.plot(t_arr, my_arr, 's-', color='navy', linewidth=2, label='$|m_y|$ (Komponen Bloch)')

# Garis Teori tc
ax.axvline(tc_teori, color='gray', linestyle='--', linewidth=2, label=f'$t_c$ Teori ({tc_teori:.1f} nm)')

ax.set_title('Verifikasi Transisi Bloch-Néel vs Ketebalan Film (H2)', fontsize=14, fontweight='bold')
ax.set_xlabel('Ketebalan Film $t$ (nm)', fontsize=12, fontweight='bold')
ax.set_ylabel('Amplitudo Magnetisasi In-Plane di Pusat Dinding', fontsize=12, fontweight='bold')

ax.grid(True, linestyle=':', alpha=0.7)
ax.legend(loc='center right')

# Shade region
ax.axvspan(0, tc_teori, color='crimson', alpha=0.1)
ax.axvspan(tc_teori, 105, color='navy', alpha=0.1)
ax.text(tc_teori/2, 0.5, 'Rezim Néel', color='crimson', fontsize=12, fontweight='bold', ha='center')
ax.text(tc_teori + (100-tc_teori)/2, 0.5, 'Rezim Bloch', color='navy', fontsize=12, fontweight='bold', ha='center')

plt.tight_layout()
plt.savefig('H2_Transisi_Bloch_Neel.png', dpi=300)
print("[*] Selesai! Bukti H2 dicetak sebagai 'H2_Transisi_Bloch_Neel.png'")