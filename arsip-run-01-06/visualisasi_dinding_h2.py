import os
import glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

print("==================================================")
print(" VISUALISASI DINDING DOMAIN: BLOCH VS NÉEL        ")
print("==================================================\n")

# Buat folder khusus untuk menyimpan hasil crop visualisasi
os.makedirs("Visualisasi_Domain_H2", exist_ok=True)
folders = glob.glob("Sim_Tahap2_t*.out")

if not folders:
    print("[!] Tidak ada folder Sim_Tahap2_t*.out yang ditemukan.")
    exit()

print("[*] Mengekstrak dan merender vektor spin dinding domain...")

for folder in folders:
    # Ekstrak nilai ketebalan dari nama folder
    try:
        t_val = int(folder.split('_t')[1].replace('nm.out', ''))
    except:
        continue

    npy_files = sorted(glob.glob(os.path.join(folder, "m*.npy")))
    if not npy_files: continue

    data = np.load(npy_files[-1])
    data_sq = np.squeeze(data)

    # Pastikan data memiliki 3 komponen (X, Y, Z)
    if data_sq.ndim < 3 or data_sq.shape[0] != 3:
        continue

    mx = data_sq[0, :, :] if data_sq.ndim == 3 else data_sq[0, 0, :, :]
    my = data_sq[1, :, :] if data_sq.ndim == 3 else data_sq[1, 0, :, :]
    mz = data_sq[2, :, :] if data_sq.ndim == 3 else data_sq[2, 0, :, :]

    # ==================================================
    # SMART CROPPING (Fokus ke pusat dinding domain)
    # ==================================================
    # Grid total X = 512 sel. Kita ambil dari indeks 224 hingga 288 (lebar 64 sel)
    # Ini akan memberikan rasio aspek gambar 4:1 (64 x 16 sel) yang elegan
    x_start, x_end = 224, 288
    mx_crop = mx[:, x_start:x_end]
    my_crop = my[:, x_start:x_end]
    mz_crop = mz[:, x_start:x_end]

    fig, ax = plt.subplots(figsize=(8, 2.5))

    # 1. Plot Colormap m_z (Domain Kiri vs Kanan)
    im = ax.imshow(mz_crop, cmap='RdBu', vmin=-1, vmax=1, origin='lower')

    # 2. Plot Quiver (Vektor Panah m_x dan m_y)
    # Kita gunakan step=2 agar panah tidak terlalu padat dan menumpuk
    Y, X = np.mgrid[0:16:2, 0:64:2]
    ax.quiver(X, Y, mx_crop[::2, ::2], my_crop[::2, ::2], 
              color='black', scale=15, width=0.005, headwidth=4, pivot='mid')

    # Identifikasi fasa otomatis untuk penamaan judul
    mid_y = 8
    center_x = 32 # Titik tengah di dalam matriks crop
    mx_c = abs(mx_crop[mid_y, center_x])
    my_c = abs(my_crop[mid_y, center_x])

    if mx_c > my_c:
        fasa = "NÉEL WALL (Spin In-Plane Murni)"
        c_title = "crimson"
    else:
        fasa = "BLOCH WALL (Spin Rotasi Pararel)"
        c_title = "navy"

    # Penamaan dan Anotasi
    ax.set_title(f"Struktur Dinding Domain | Ketebalan $t$ = {t_val} nm\n{fasa}", 
                 fontsize=12, fontweight='bold', color=c_title)
    
    # Tambahkan kotak teks info di pojok
    info_text = f"$|m_x|$ = {mx_c:.2f}\n$|m_y|$ = {my_c:.2f}"
    ax.text(0.02, 0.08, info_text, transform=ax.transAxes, fontsize=10, 
            fontweight='bold', color='white', bbox=dict(facecolor='black', alpha=0.5, edgecolor='none'))

    ax.axis('off')
    fig.tight_layout()
    
    filename = f"Visualisasi_Domain_H2/Domain_t{t_val}nm.png"
    fig.savefig(filename, dpi=200)
    plt.close(fig)
    print(f"    -> {filename} tersimpan.")

print("\n[*] Selesai! Seluruh gambar struktur spin tersimpan di folder 'Visualisasi_Domain_H2'")