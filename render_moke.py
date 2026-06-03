import os
import glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

print("==================================================")
print(" RENDERER: STUDIO KREASI VIDEO MOKE FGaT          ")
print("==================================================\n")

out_dir = "simulasi_moke.out"
npy_files = sorted(glob.glob(os.path.join(out_dir, "*.npy")))

if not npy_files:
    print("[!] File .npy tidak ditemukan. Jalankan simulasi & mumax3-convert dulu.")
    exit()

# Sinkronisasi Medan B_ext dengan urutan file
B_max = 1.5
B_step = 0.05
# Membuat deret matematika yang sama persis dengan for loop di MuMax3
B_down = np.arange(B_max, -B_max - 1e-5, -B_step) # Turun dari 1.5 ke -1.5
B_up = np.arange(-B_max + B_step, B_max + 1e-5, B_step) # Naik dari -1.45 ke 1.5
B_values = np.concatenate((B_down, B_up))

if len(npy_files) != len(B_values):
    print(f"[!] Peringatan: Jumlah file ({len(npy_files)}) tidak sama dengan step histeresis ({len(B_values)}).")
    print("    Skrip akan menggunakan jumlah terpendek.")

frames = []
render_dir = os.path.join(out_dir, "Rendered_Frames")
os.makedirs(render_dir, exist_ok=True)

print(f"[*] Mulai merender {min(len(npy_files), len(B_values))} frame (Ini memakan waktu ~1 menit)...")

for i in range(min(len(npy_files), len(B_values))):
    data = np.squeeze(np.load(npy_files[i]))
    
    # Ekstrak mz (komponen Out-of-Plane MOKE)
    if data.ndim == 3:
        mz_map = data[2, :, :]
    else:
        mz_map = np.mean(data[2, :, :, :], axis=0)
        
    B_ext = B_values[i]
    
    # Setup Kanvas MOKE
    fig, ax = plt.subplots(figsize=(6, 6), dpi=150)
    # Gunakan colormap RdBu (Red-Blue) khas MOKE experimental
    im = ax.imshow(mz_map, cmap='RdBu_r', vmin=-1, vmax=1, origin='lower')
    
    ax.axis('off')
    
    # Teks Anotasi Medan Histeresis
    ax.text(0.5, 0.95, f"$\mu_0 H_{{ext}}$ = {B_ext:+.2f} T", 
            transform=ax.transAxes, ha='center', va='top', 
            fontsize=20, fontweight='bold', color='black',
            bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', boxstyle='round,pad=0.5'))
            
    # Teks Watermark
    ax.text(0.02, 0.02, "MOKE Simulation", 
            transform=ax.transAxes, fontsize=12, fontweight='bold', color='white')

    frame_path = os.path.join(render_dir, f"frame_{i:03d}.png")
    plt.savefig(frame_path, bbox_inches='tight', pad_inches=0)
    plt.close(fig)
    
    # Buka gambar dan simpan ke list memori untuk GIF
    frames.append(Image.open(frame_path))
    
    if i % 20 == 0:
        print(f"    -> Merender frame {i} / {len(B_values)}...")

# Simpan menjadi GIF beresolusi tinggi
gif_path = "Histeresis_MOKE_FGaT.gif"
frames[0].save(
    gif_path, 
    format='GIF', 
    append_images=frames[1:], 
    save_all=True, 
    duration=60, # 60 milidetik per frame = animasi halus
    loop=0
)

print(f"\n[*] Mahakarya selesai! Video MOKE tersimpan sebagai: {gif_path}")