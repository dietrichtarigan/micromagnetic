import pandas as pd
import matplotlib
# Paksa Matplotlib menggunakan backend 'Agg' yang tidak butuh GUI
matplotlib.use('Agg') 
import matplotlib.pyplot as plt

# 1. Tentukan path ke file table.txt
file_path = 'coba.out/table.txt'

try:
    # 2. Membaca data
    df = pd.read_csv(file_path, sep='\t')
    df.columns = df.columns.str.strip()
    
    # 3. Mengekstrak kolom
    H = df['B_extx (T)']
    M = df['mx ()']
    
    # 4. Membuat Plot
    plt.figure(figsize=(8, 6))
    plt.plot(H, M, '-', color='b', linewidth=2)
    
    plt.axhline(0, color='black', linewidth=1, linestyle='--')
    plt.axvline(0, color='black', linewidth=1, linestyle='--')
    
    plt.title('Kurva Histeresis Single-Domain (Stoner-Wohlfarth)', fontsize=14)
    plt.xlabel('Medan Magnet Eksternal $B_x$ (Tesla)', fontsize=12)
    plt.ylabel('Magnetisasi Tereduksi $m_x = M_x / M_s$', fontsize=12)
    
    plt.grid(True, alpha=0.5)
    plt.xlim(min(H)*1.1, max(H)*1.1)
    plt.ylim(-1.1, 1.1)
    plt.tight_layout()
    
    # 5. SIMPAN KE FILE (Pengganti plt.show)
    output_filename = 'kurva_histeresis.png'
    plt.savefig(output_filename, dpi=300)
    print(f"Sukses! Grafik berhasil disimpan sebagai '{output_filename}' di direktori saat ini.")

except FileNotFoundError:
    print(f"Error: File tidak ditemukan di {file_path}.")
except KeyError as e:
    print(f"Error: Kolom {e} tidak ditemukan.")
    df_temp = pd.read_csv(file_path, sep='\t')
    print("Kolom yang tersedia:", df_temp.columns.tolist())
except Exception as e:
    print(f"Terjadi error lain: {e}")