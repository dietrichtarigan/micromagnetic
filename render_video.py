import glob
import os
from PIL import Image

print("==================================================")
print(" RENDERER: MEMBUAT VIDEO ANIMASI (.GIF)           ")
print("==================================================\n")

# Cari semua folder output animasi
out_dirs = sorted(glob.glob("animasi_*.out"))

if not out_dirs:
    print("[!] Tidak ada folder output yang ditemukan.")
    exit()

for d in out_dirs:
    print(f"[*] Merender video untuk: {d}")
    # Ambil semua file png dan urutkan berdasarkan namanya (m000000.png, m000001.png, dst)
    png_files = sorted(glob.glob(os.path.join(d, "*.png")))
    
    if len(png_files) < 2:
        print(f"    [!] Frame PNG tidak cukup di {d}. Melewati.")
        continue
        
    # Buka semua frame gambar
    frames = [Image.open(p) for p in png_files]
    
    # Nama file output mengikuti nama foldernya
    gif_name = d.replace(".out", ".gif")
    
    # Simpan sebagai GIF (duration dalam milidetik per frame. 40ms = 25 fps)
    frames[0].save(
        gif_name, 
        format='GIF', 
        append_images=frames[1:], 
        save_all=True, 
        duration=40, 
        loop=0  # loop=0 berarti video akan berputar terus menerus (infinite loop)
    )
    print(f"    -> Sukses! Video tersimpan sebagai: {gif_name}")

print("\n[*] Seluruh proses rendering video selesai!")