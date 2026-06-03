import pandas as pd
import numpy as np
import matplotlib
# Paksa Matplotlib menggunakan backend 'Agg' untuk environment server/headless
matplotlib.use('Agg') 
import matplotlib.pyplot as plt

# 1. Tentukan path ke file table.txt
# Ganti 'nama_file_simulasi Anda' dengan nama yang sesuai, misal: 'histeresis_multi.out'
file_path = 'histeresis_multi.out/table.txt' 

try:
    # 2. Membaca data
    df = pd.read_csv(file_path, sep='\t')
    df.columns = df.columns.str.strip()
    
    # 3. Mengekstrak kolom Medan Eksternal dan Magnetisasi
    H = df['B_extx (T)']
    M = df['mx ()']
    
    # --- BONUS: Estimasi Nilai Koersivitas (Hc) ---
    # Mencari titik di mana kurva memotong sumbu Y (M = 0)
    # Kita cari indeks di mana nilai M berubah tanda
    zero_crossings = np.where(np.diff(np.sign(M)))[0]
    if len(zero_crossings) > 0:
        # Ambil salah satu titik potong (koersivitas absolut)
        idx = zero_crossings[0]
        # Interpolasi linear sederhana untuk Hc yang lebih presisi
        m1, m2 = M[idx], M[idx+1]
        h1, h2 = H[idx], H[idx+1]
        Hc = h1 - m1 * ((h2 - h1) / (m2 - m1))
        print(f"Estimasi Medan Koersif (Hc) yang diekstrak: {abs(Hc):.6f} Tesla")
    else:
        print("Tidak ditemukan persilangan M=0. Cek kembali parameter Bmax simulasi Anda.")
    
    # 4. Membuat Plot
    plt.figure(figsize=(8, 6))
    plt.plot(H, M, '-', color='r', linewidth=2.5, label='Multi-Domain (Realistis)')
    
    # Garis bantu sumbu tengah
    plt.axhline(0, color='black', linewidth=1, linestyle='--')
    plt.axvline(0, color='black', linewidth=1, linestyle='--')
    
    # Label dan Judul
    plt.title('Kurva Histeresis Multi-Domain\n(Pengaruh Size Effect & Domain Wall)', fontsize=14)
    plt.xlabel('Medan Magnet Eksternal $B_x$ (Tesla)', fontsize=12)
    plt.ylabel('Magnetisasi Tereduksi $m_x = M_x / M_s$', fontsize=12)
    
    plt.grid(True, alpha=0.4)
    plt.xlim(min(H)*1.1, max(H)*1.1)
    plt.ylim(-1.1, 1.1)
    plt.legend(loc='upper left')
    plt.tight_layout()
    
    # 5. Simpan ke file gambar
    output_filename = 'histeresis_multidomain.png'
    plt.savefig(output_filename, dpi=300)
    print(f"Sukses! Grafik disimpan sebagai '{output_filename}'.")

except FileNotFoundError:
    print(f"Error: File tidak ditemukan di {file_path}.")
except KeyError as e:
    print(f"Error: Kolom {e} tidak ditemukan di table.txt.")
except Exception as e:
    print(f"Terjadi error: {e}")