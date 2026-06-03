import os
import glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

print("==================================================")
print(" AUTOMASI ANOTASI PNG (METODE PENCOCOKAN m_z)     ")
print("==================================================\n")

out_dirs = sorted(glob.glob("*.out"))

if not out_dirs:
    print("[!] Tidak ada folder .out yang ditemukan di direktori ini.")
    exit()

for out_dir in out_dirs:
    # Fokus hanya pada folder pinning
    if "pinning" not in out_dir.lower():
        continue
        
    print(f"\n[*] Memproses direktori: {out_dir}")
    
    table_path = os.path.join(out_dir, 'table.txt')
    if not os.path.exists(table_path):
        print(f"    [!] table.txt tidak ditemukan. Melewati.")
        continue
        
    df = pd.read_csv(table_path, sep='\t')
    
    try:
        # Cari kolom B_ext (Medan)
        b_cols = [c for c in df.columns if 'B_ext' in c]
        b_col = b_cols[0] 
        
        # Cari kolom m_z (Magnetisasi Rata-rata)
        mz_cols = [c for c in df.columns if 'm_z' in c.lower() or 'mz' in c.lower()]
        mz_col = mz_cols[-1] # Ambil yang terakhir untuk memastikan kita mengambil m_z () global
        
    except IndexError:
        print(f"    [!] Kolom B_ext atau m_z tidak ditemukan di tabel. Melewati.")
        continue

    annotated_dir = os.path.join(out_dir, "Annotated_PNGs")
    os.makedirs(annotated_dir, exist_ok=True)
    
    png_files = sorted(glob.glob(os.path.join(out_dir, "*.png")))
    
    sukses_count = 0
    for png_file in png_files:
        # Hindari memproses gambar yang sudah dianotasi atau gambar histeresis
        if "annotated" in png_file or "Histeresis" in png_file:
            continue
            
        base_name = os.path.splitext(os.path.basename(png_file))[0]
        npy_file = os.path.join(out_dir, f"{base_name}.npy")
        
        if not os.path.exists(npy_file):
            print(f"    [!] {npy_file} tidak ditemukan untuk ekstraksi sidik jari m_z.")
            continue
            
        # 1. BUKA .NPY DAN HITUNG RATA-RATA m_z
        data = np.load(npy_file)
        data_sq = np.squeeze(data)
        
        if data_sq.ndim == 4:
            mz_avg = np.mean(data_sq[2, :, :, :]) 
        else:
            mz_avg = np.mean(data_sq[2, :, :])
            
        # 2. CARI BARIS DI TABEL DENGAN m_z YANG PALING COCOK
        idx_terdekat = np.argmin(np.abs(df[mz_col].values - mz_avg))
        b_ext_val = df[b_col].values[idx_terdekat]
        
        # 3. ANOTASI GAMBAR PNG
        try:
            img = plt.imread(png_file)
            h, w = img.shape[0], img.shape[1]
            fig, ax = plt.subplots(figsize=(w/100, h/100), dpi=150)
            
            ax.imshow(img)
            ax.axis('off')
            
            judul = rf"Medan Eksternal ($\mu_0 H_{{ext}}$) = {b_ext_val:.4f} T"
            ax.set_title(judul, fontsize=14, fontweight='bold', pad=15)
            
            output_path = os.path.join(annotated_dir, f"{base_name}_annotated.png")
            plt.savefig(output_path, bbox_inches='tight', facecolor='white')
            plt.close(fig)
            
            sukses_count += 1
        except Exception as e:
            print(f"    [!] Gagal mencetak gambar {png_file}: {e}")

    print(f"    -> Selesai! {sukses_count} gambar berhasil dianotasi berdasar pencocokan m_z.")

print("\n[*] Seluruh proses anotasi selesai.")