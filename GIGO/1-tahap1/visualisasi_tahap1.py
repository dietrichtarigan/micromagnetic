import os
import glob
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

print("==================================================")
print(" GENERATOR VISUALISASI: GRID & INDIVIDUAL PNG     ")
print("==================================================\n")

# Bikin folder khusus untuk menyimpan hasil PNG terpisah
os.makedirs("Visualisasi_Individual", exist_ok=True)

# Parameter material yang digunakan di Tahap 1
Ms = 1.36e6
mu0 = 4 * math.pi * 1e-7

# Mencari semua folder hasil simulasi
folders = glob.glob("Sim_A*_Ku*.out")
if not folders:
    print("[!] Tidak ada folder Sim_A*_Ku*.out yang ditemukan.")
    exit()

A_set, Ku_set = set(), set()
data_dict = {}

for folder in folders:
    # Membaca parameter dari nama folder (misal: Sim_A5_Ku300000.out)
    parts = folder.split('_')
    try:
        A_val = int(parts[1][1:]) 
        Ku_val = int(parts[2][2:-4]) 
        A_set.add(A_val)
        Ku_set.add(Ku_val)
        data_dict[(A_val, Ku_val)] = folder
    except:
        pass

A_list = sorted(list(A_set))
Ku_list = sorted(list(Ku_set))

# Siapkan Kanvas untuk Grid Besar (Master Grid)
fig, axes = plt.subplots(len(A_list), len(Ku_list), figsize=(3.5 * len(Ku_list), 1.5 * len(A_list)))

# Penanganan dimensi jika array 1D (jika Anda hanya sweep sebagian)
if len(A_list) == 1 and len(Ku_list) == 1:
    axes = np.array([[axes]])
elif len(A_list) == 1:
    axes = axes[np.newaxis, :]
elif len(Ku_list) == 1:
    axes = axes[:, np.newaxis]

print("[*] Mengekstrak data dan menjejerkan gambar...")

for i, A in enumerate(A_list):
    for j, Ku in enumerate(Ku_list):
        ax = axes[i, j]
        folder = data_dict.get((A, Ku), None)
        
        # Hitung ulang Q untuk dilabelkan di gambar
        Q = (2 * Ku) / (mu0 * Ms**2)
        title_str = f"A={A} pJ/m | Ku={Ku/1000:.0f} kJ/m³ | Q={Q:.2f}"
        
        if folder:
            npy_files = sorted(glob.glob(os.path.join(folder, "m*.npy")))
            if npy_files:
                data = np.load(npy_files[-1])
                data_sq = np.squeeze(data)
                
                # Mengambil komponen m_z
                mz = data_sq[2, :, :] if data_sq.ndim == 3 else data_sq
                
                # 1. Plot ke Subplot Grid Besar
                ax.imshow(mz, cmap='RdBu', vmin=-1, vmax=1, origin='lower')
                ax.set_title(title_str, fontsize=9, fontweight='bold')
                ax.axis('off')
                
                # 2. Cetak dan Simpan sebagai PNG Individual
                fig_ind, ax_ind = plt.subplots(figsize=(8, 2.5))
                im = ax_ind.imshow(mz, cmap='RdBu', vmin=-1, vmax=1, origin='lower')
                ax_ind.set_title(f"Profil $m_z$ | {title_str}", fontweight='bold')
                ax_ind.axis('off')
                
                ind_filename = f"Visualisasi_Individual/Mz_A{A}_Ku{Ku}.png"
                fig_ind.tight_layout()
                fig_ind.savefig(ind_filename, dpi=150)
                plt.close(fig_ind)
                
            else:
                ax.set_title(title_str + "\n[Belum diconvert ke .npy]", fontsize=8, color='red')
                ax.axis('off')
        else:
            ax.set_title(title_str + "\n[Simulasi Tidak Ada]", fontsize=8, color='gray')
            ax.axis('off')

# Menyimpan Grid Besar
plt.tight_layout()
grid_filename = "Grid_Master_Tahap1.png"
plt.savefig(grid_filename, dpi=300)
plt.close(fig)

print(f"[*] Selesai! Semua PNG individual disimpan di folder 'Visualisasi_Individual'")
print(f"[*] Gambar jejeran (Matriks A vs Ku) disimpan sebagai '{grid_filename}'")