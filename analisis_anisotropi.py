import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg') # Mode headless untuk klaster
import matplotlib.pyplot as plt

print("==================================================")
print(" ANALISIS: STONER-WOHLFARTH (MUMAX3 VS TEORI)     ")
print("==================================================\n")

materials = {
    'Cobalt': {'Ms': 1.4e6, 'Ku1': 5.3e5},
    'FGT':    {'Ms': 3.76e5, 'Ku1': 1.46e6}
}

for mat_name, props in materials.items():
    print(f"[*] Memproses data material {mat_name}...")
    
    # 1. Kalkulasi Nilai Teoretis (Stoner-Wohlfarth)
    Bk_teori = (2 * props['Ku1']) / props['Ms']
    print(f"    -> B_K Teoretis = {Bk_teori:.3f} Tesla")
    
    # 2. Path File MuMax3
    easy_path = f"run1_{mat_name}_Easy.out/table.txt"
    hard_path = f"run1_{mat_name}_Hard.out/table.txt"
    
    if not os.path.exists(easy_path) or not os.path.exists(hard_path):
        print(f"    [!] Error: File untuk {mat_name} belum lengkap. Pastikan simulasi selesai.")
        continue
        
    # 3. Load Data MuMax3
    df_easy = pd.read_csv(easy_path, sep='\t')
    df_hard = pd.read_csv(hard_path, sep='\t')
    
    # --- PERBAIKAN PENCARIAN KOLOM ---
    # Kita cari kolom yang namanya mengandung 'B_ext' lalu diikuti 'z' atau '_z'
    try:
        b_easy_col = [c for c in df_easy.columns if 'B_ext' in c and 'z' in c.lower()][0]
        m_easy_col = [c for c in df_easy.columns if 'm_z' in c or 'mz' in c][0]
        
        b_hard_col = [c for c in df_hard.columns if 'B_ext' in c and 'x' in c.lower()][0]
        m_hard_col = [c for c in df_hard.columns if 'm_x' in c or 'mx' in c][0]
    except IndexError as e:
         print(f"    [!] Gagal mendeteksi kolom pada tabel {mat_name}. Header tabel: {df_easy.columns.tolist()}")
         continue

    b_easy = df_easy[b_easy_col].values
    m_easy = df_easy[m_easy_col].values
    
    b_hard = df_hard[b_hard_col].values
    m_hard = df_hard[m_hard_col].values
    
    # ====================================================
    # 4. Plotting & Overlay (Dioptimasi untuk Publikasi)
    # ====================================================
    plt.style.use('seaborn-v0_8-paper')
    fig, ax = plt.subplots(figsize=(9, 6))
    
    # A. Garis Teori Hard Axis (Linear saturasi di B_K)
    b_teori_hard = np.linspace(-max(abs(b_hard)), max(abs(b_hard)), 1000)
    m_teori_hard = np.clip(b_teori_hard / Bk_teori, -1.0, 1.0)
    
    # Garis teori dibuat lebih tebal dan berwarna abu-abu gelap agar kontras
    ax.plot(b_teori_hard, m_teori_hard, color='dimgray', linestyle='--', lw=2.5, zorder=1, label=r'Teori Hard Axis ($m = B/B_K$)')
    
    # B. Data Simulasi MuMax3 Hard Axis (Titik kosong & subsampling)
    # markevery=5 artinya hanya memplot 1 titik setiap 5 baris data
    ax.plot(b_hard, m_hard, marker='o', linestyle='', color='red', 
            markerfacecolor='none', markeredgecolor='red', markeredgewidth=1.5,
            ms=7, zorder=2, markevery=5, label='MuMax3 Hard Axis')
    
    # C. Data Simulasi MuMax3 Easy Axis (Garis biru solid)
    ax.plot(b_easy, m_easy, 'b-', lw=2.5, alpha=0.8, zorder=3, label='MuMax3 Easy Axis (Loop Kotak)')
    
    # D. Penanda Medan Anisotropi (B_K)
    ax.axvline(Bk_teori, color='black', linestyle=':', lw=1.5, alpha=0.8, label=f'$B_K$ = {Bk_teori:.3f} T')
    ax.axvline(-Bk_teori, color='black', linestyle=':', lw=1.5, alpha=0.8)
    
    # ====================================================
    # 5. Kosmetik Publikasi
    # ====================================================
    ax.axhline(0, color='gray', lw=0.5, ls='-')
    ax.axvline(0, color='gray', lw=0.5, ls='-')
    
    ax.set_xlabel(r'Medan Eksternal $\mu_0 H_{ext}$ (Tesla)', fontsize=12, fontweight='bold')
    ax.set_ylabel(r'Magnetisasi Ternormalisasi $\langle m_{x,z} \rangle$', fontsize=12, fontweight='bold')
    ax.set_title(f'Validasi Model Stoner-Wohlfarth: {mat_name}', fontsize=14, fontweight='bold')
    
    ax.set_ylim(-1.15, 1.15)
    ax.legend(loc='lower right', frameon=True, fontsize=10)
    ax.grid(True, linestyle='--', alpha=0.6)
    
    out_file = f'Stoner_Wohlfarth_{mat_name}.png'
    plt.savefig(out_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"    -> Grafik berhasil dirender: {out_file}\n")

print("[*] Selesai! Silakan periksa gambar PNG yang dihasilkan.")