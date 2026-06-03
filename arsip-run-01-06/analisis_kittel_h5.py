import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import glob
import os

print("==================================================")
print(" ANALISIS H5: 2D FFT & HUKUM KITTEL (STRIPE)      ")
print("==================================================\n")

# Buat folder untuk visualisasi FFT dan Domain
os.makedirs("Visualisasi_Stripe_FFT", exist_ok=True)

cell_size = 4  # nm
grid_size = 256 # sel

folders = glob.glob("Sim_Tahap3_t*.out")
results = []

def kittel_law(t, c):
    return c * np.sqrt(t)

print("[*] Memproses 2D FFT untuk mengekstrak w_opt...")

for folder in folders:
    try:
        t_val = int(folder.split('_t')[1].replace('nm.out', ''))
    except:
        continue
        
    npy_files = sorted(glob.glob(os.path.join(folder, "m*.npy")))
    if not npy_files: continue
    
    data = np.load(npy_files[-1])
    data_sq = np.squeeze(data)
    
    # --- PATCH DIMENSIONALITAS 3D ---
    if data_sq.ndim == 4:
        # Matriks 4D: (Komponen, Z, Y, X)
        # 1. Ambil Komponen Z (indeks 2) -> Hasilnya 3D (Z, Y, X)
        mz_3d = data_sq[2, :, :, :]
        # 2. Rata-rata sepanjang sumbu ketebalan Z (indeks 0) untuk proyeksi 2D
        mz = np.mean(mz_3d, axis=0)
    elif data_sq.ndim == 3:
        # Matriks 3D (Komponen, Y, X) jika ketebalan kebetulan hanya 1 layer
        mz = data_sq[2, :, :]
    else:
        mz = data_sq
    
    # --- PROSES 2D FFT ---
    f = np.fft.fft2(mz)
    fshift = np.fft.fftshift(f)
    magnitude = np.abs(fshift)
    
    # Hapus komponen DC (frekuensi 0) di titik tengah matriks (noise background)
    cy, cx = magnitude.shape[0]//2, magnitude.shape[1]//2
    magnitude[cy-3:cy+4, cx-3:cx+4] = 0
    
    # Cari indeks puncak frekuensi (dominan k)
    peak_y, peak_x = np.unravel_index(np.argmax(magnitude), magnitude.shape)
    
    # Jarak radius dari titik tengah (jumlah gelombang dalam grid)
    k_radius = np.sqrt((peak_x - cx)**2 + (peak_y - cy)**2)
    
    # Konversi frekuensi ke panjang gelombang (lambda) dalam nanometer
    # Lebar domain w_opt adalah setengah dari panjang gelombang
    if k_radius > 0:
        lam = (grid_size * cell_size) / k_radius
        w_opt = lam / 2.0
        results.append((t_val, w_opt))
    else:
        continue

    # --- SIMPAN GAMBAR DOMAIN + FFT ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
    
    ax1.imshow(mz, cmap='RdBu', vmin=-1, vmax=1, origin='lower')
    ax1.set_title(f'Proyeksi Domain $m_z$ ($t$ = {t_val} nm)', fontweight='bold')
    ax1.axis('off')
    
    ax2.imshow(np.log1p(magnitude), cmap='inferno', origin='lower')
    ax2.plot(peak_x, peak_y, 'wo', markersize=8, markeredgecolor='white', fillstyle='none') # Tandai Puncak FFT
    ax2.set_title(f'2D FFT ($w_{{opt}} \\approx$ {w_opt:.1f} nm)', fontweight='bold')
    ax2.axis('off')
    
    fig.tight_layout()
    fig.savefig(f"Visualisasi_Stripe_FFT/Domain_FFT_t{t_val}nm.png", dpi=150)
    plt.close(fig)
    print(f"    -> Tersimpan visualisasi untuk t = {t_val} nm")

# --- FITTING & PLOT HUKUM KITTEL ---
if not results:
    print("[!] Tidak ada data w_opt yang bisa diplot. Pastikan simulasi berhasil merender stripe domain.")
    exit()

results.sort(key=lambda x: x[0])
t_arr = np.array([r[0] for r in results])
w_arr = np.array([r[1] for r in results])

popt, _ = curve_fit(kittel_law, t_arr, w_arr)
c_fit = popt[0]

t_fit = np.linspace(0, max(t_arr)+10, 100)
w_fit = kittel_law(t_fit, c_fit)

plt.style.use('seaborn-v0_8-paper')
fig2, ax_k = plt.subplots(figsize=(7, 5))

ax_k.plot(t_arr, w_arr, 'ro', markersize=8, label='Data Simulasi Fe (2D FFT)', zorder=3)
ax_k.plot(t_fit, w_fit, 'k--', linewidth=2, label=f'Fitting Kittel: $w \propto \sqrt{{t}}$', zorder=2)

ax_k.set_title('Verifikasi Hukum Kittel pada Stripe Domain (H5)', fontsize=14, fontweight='bold')
ax_k.set_xlabel('Ketebalan Film $t$ (nm)', fontsize=12, fontweight='bold')
ax_k.set_ylabel('Lebar Domain Optimal $w_{opt}$ (nm)', fontsize=12, fontweight='bold')

ax_k.grid(True, linestyle='--', alpha=0.6, zorder=1)
ax_k.legend(loc='lower right', fontsize=11)
ax_k.set_xlim(0, max(t_arr)+10)
ax_k.set_ylim(0, max(w_arr)*1.2)

fig2.tight_layout()
fig2.savefig('H5_Hukum_Kittel_Stripe.png', dpi=300)

print("\n[*] Selesai! Bukti H5 dicetak sebagai 'H5_Hukum_Kittel_Stripe.png'")
print("[*] Gambar ekstraksi Domain dan FFT disimpan di folder 'Visualisasi_Stripe_FFT'")