import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import scipy.ndimage as ndimage
import glob
import os

print("==================================================")
print(" ANALISIS ECHO STATE: FADING MEMORY TIME (TAU)    ")
print("==================================================\n")

# Parameter Simulasi
cell_size = 4  # nm
dt = 5e-12     # 5 ps per frame
t_drive = 0.2e-9 # Waktu arus SOT dimatikan (0.2 ns)

# Mencari folder hasil (sesuaikan jika nama foldernya berbeda)
folders = glob.glob("RC_FadingMemory_FGaT.out")
if not folders:
    print("[!] Folder RC_FadingMemory_FGaT.out tidak ditemukan.")
    print("    Pastikan Anda sudah menjalankan simulasi MuMax3.")
    exit()

folder = folders[0]
npy_files = sorted(glob.glob(os.path.join(folder, "m*.npy")))

if not npy_files:
    print(f"[!] Tidak ada file .npy di dalam {folder}. Lupa mumax3-convert?")
    exit()

print(f"[*] Ditemukan {len(npy_files)} frame. Mengekstrak lintasan skyrmion...")

# Array untuk menyimpan posisi
t_arr = []
x_arr = []
y_arr = []

for i, f in enumerate(npy_files):
    # Hitung waktu saat ini
    current_time = i * dt
    t_arr.append(current_time)
    
    data = np.load(f)
    data_sq = np.squeeze(data)
    
    # Ambil komponen Z
    mz = data_sq[2, :, :] if data_sq.ndim == 3 else data_sq
    
    # Deteksi inti skyrmion (masking nilai mz negatif)
    core_mask = mz < 0
    
    # Jika skyrmion hancur, hentikan pelacakan
    if not np.any(core_mask):
        print(f"    [!] Peringatan: Skyrmion hancur/hilang pada t = {current_time*1e9:.3f} ns")
        break
        
    # Hitung Center of Mass dari area inti skyrmion
    cy, cx = ndimage.center_of_mass(core_mask)
    
    # Konversi dari indeks ke nanometer
    x_nm = cx * cell_size
    y_nm = cy * cell_size
    
    x_arr.append(x_nm)
    y_arr.append(y_nm)

t_arr = np.array(t_arr)
x_arr = np.array(x_arr)
y_arr = np.array(y_arr)

# Titik ekuilibrium awal (t=0)
x0, y0 = x_arr[0], y_arr[0]

# Hitung perpindahan absolut dari titik asal
R_disp = np.sqrt((x_arr - x0)**2 + (y_arr - y0)**2)

# ==================================================
# EKSTRAKSI WAKTU MEMORI (TAU) DARI FASE RELAKSASI
# ==================================================
# Filter data hanya untuk fase relaksasi (setelah t_drive)
relax_idx = t_arr > t_drive
t_relax = t_arr[relax_idx]
R_relax = R_disp[relax_idx]

# Model eksponensial peluruhan: R(t) = A * exp(-(t - t_drive) / tau) + C
def exp_decay(t, A, tau, C):
    return A * np.exp(-(t - t_drive) / tau) + C

# Tebakan awal parameter (A = simpangan awal relaksasi, tau = 0.1 ns, C = 0)
p0 = [R_relax[0], 0.1e-9, 0]

print("[*] Melakukan fitting kurva eksponensial (Persamaan Thiele)...")
try:
    popt, _ = curve_fit(exp_decay, t_relax, R_relax, p0=p0, maxfev=10000)
    A_fit, tau_fit, C_fit = popt
    print(f"    -> Fading Memory Time (tau) = {tau_fit*1e9:.4f} ns")
    print(f"    -> Amplitudo Defleksi (A)   = {A_fit:.2f} nm")
except Exception as e:
    print("[!] Fitting gagal. Kurva tidak berbentuk eksponensial sempurna.")
    tau_fit = np.nan

# ==================================================
# VISUALISASI HASIL PENGUJIAN
# ==================================================
plt.style.use('seaborn-v0_8-paper')
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# Plot 1: Lintasan Spasial 2D (X vs Y)
ax1.plot(x_arr[~relax_idx], y_arr[~relax_idx], 'r.-', label='Fase Eksitasi SOT (Drive)')
ax1.plot(x_arr[relax_idx], y_arr[relax_idx], 'b.-', label='Fase Relaksasi (Fading)')
ax1.plot(x0, y0, 'k*', markersize=15, label='Ekuilibrium Awal')
ax1.set_title('Trajektori Spasial Skyrmion 2D', fontweight='bold')
ax1.set_xlabel('Posisi X (nm)', fontweight='bold')
ax1.set_ylabel('Posisi Y (nm)', fontweight='bold')
ax1.grid(True, linestyle=':')
ax1.legend()

# Plot 2: Defleksi terhadap Waktu (Pembuktian Fading Memory)
ax2.plot(t_arr * 1e9, R_disp, 'ko', markersize=4, label='Data Simulasi')
ax2.axvline(t_drive * 1e9, color='gray', linestyle='--', label='SOT Dimatikan')

if not np.isnan(tau_fit):
    t_fit = np.linspace(t_drive, max(t_arr), 100)
    R_fit = exp_decay(t_fit, *popt)
    ax2.plot(t_fit * 1e9, R_fit, 'r-', linewidth=2.5, 
             label=f'Fit Eksponensial: $\\tau$ = {tau_fit*1e9:.3f} ns')
    
    # Area arsir yang merepresentasikan jendela memori (1 tau)
    ax2.axvspan(t_drive * 1e9, (t_drive + tau_fit) * 1e9, color='red', alpha=0.1, label='1 $\\tau$ Window')

ax2.set_title('Kapasitas Retensi Historis (Echo State Property)', fontweight='bold')
ax2.set_xlabel('Waktu $t$ (ns)', fontweight='bold')
ax2.set_ylabel('Perpindahan $\Delta R$ (nm)', fontweight='bold')
ax2.grid(True, linestyle=':')
ax2.legend()

plt.tight_layout()
plt.savefig('RC_FadingMemory_Result.png', dpi=300)
print("\n[*] Selesai! Bukti Fading Memory dicetak sebagai 'RC_FadingMemory_Result.png'")