import os
import glob
from PIL import Image, ImageDraw

print("==================================================")
print(" VISUALISASI HYBRID: MUMAX3 PNG + PYTHON CROPPING ")
print("==================================================\n")

# 1. OTOMASI MUMAX3-CONVERT
print("[*] Tahap 1: Memerintahkan mumax3-convert untuk membuat PNG mentah...")
# Command bash ini akan mencari semua .ovf dan mengkonversinya ke .png
os.system('for d in Sim_Tahap2_t*.out; do mumax3-convert -png "$d"/m*.ovf; done')

# 2. OTOMASI POST-PROCESSING PYTHON (Cropping & Labeling)
print("[*] Tahap 2: Python melakukan Smart Cropping dan Pelabelan...")
os.makedirs("Visual_Cepat_Hybrid", exist_ok=True)

folders = glob.glob("Sim_Tahap2_t*.out")

for folder in folders:
    try:
        t_val = int(folder.split('_t')[1].replace('nm.out', ''))
    except:
        continue

    # Cari file PNG hasil convert MuMax3
    png_files = sorted(glob.glob(os.path.join(folder, "m*.png")))
    if not png_files:
        continue
        
    png_path = png_files[-1]
    
    # Buka gambar menggunakan Pillow
    img = Image.open(png_path)
    
    # Ukuran asli adalah 512 x 16 piksel. 
    # Kita CROP bagian tengah (misal dari x=224 sampai x=288)
    left = 224
    top = 0
    right = 288
    bottom = 16
    img_cropped = img.crop((left, top, right, bottom))
    
    # RESIZE gambar agar tidak terlalu kecil (diperbesar 10x menggunakan Nearest Neighbor agar tidak blur)
    img_resized = img_cropped.resize((640, 160), Image.Resampling.NEAREST)
    
    # Tambahkan Label Teks
    draw = ImageDraw.Draw(img_resized)
    label_text = f"Ketebalan: {t_val} nm (Warna = Sudut Spin In-Plane)"
    
    # Bikin background hitam transparan untuk teks
    draw.rectangle([(5, 5), (320, 25)], fill=(0, 0, 0, 180))
    draw.text((10, 10), label_text, fill=(255, 255, 255))
    
    # Simpan hasil
    save_path = f"Visual_Cepat_Hybrid/Domain_t{t_val}nm.png"
    img_resized.save(save_path)
    print(f"    -> Tersimpan: {save_path}")

print("\n[*] Selesai! Cek folder 'Visual_Cepat_Hybrid'")