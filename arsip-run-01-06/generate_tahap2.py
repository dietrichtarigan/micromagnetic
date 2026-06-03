import os
import math

print("==================================================")
print(" GENERATOR TAHAP 2: SWEEP KETEBALAN (BLOCH vs NÉEL)")
print("==================================================\n")

# Parameter Material Tervalidasi
A = 15e-12
Ku = 3e6
Ms = 1.36e6
alpha = 0.5
cell_size = 2e-9 # 2 nm

# Variasi Ketebalan t (nm)
t_vals = [6, 10, 16, 20, 24, 30, 40, 60, 100]

for t in t_vals:
    # Hitung jumlah sel di sumbu Z
    nz = int(t * 1e-9 / cell_size)
    filename = f"Sim_Tahap2_t{t}nm.mx3"
    
    mx3_code = f"""// VERIFIKASI TRANSISI BLOCH-NÉEL
// Parameter: Ketebalan t = {t} nm (nz = {nz})

SetCellsize({cell_size}, {cell_size}, {cell_size})
SetGridsize(512, 16, {nz}) // Panjang 1024nm, Lebar 32nm

Msat  = {Ms}
Aex   = {A}
Ku1   = {Ku}
AnisU = vector(0, 0, 1)
alpha = {alpha} 

// Inisiasi Kondisi Awal: Dinding Domain di Tengah
// Berikan sedikit kemiringan ke sumbu X dan Y (0.05) untuk memecah simetri
// agar sistem bisa bebas merelaksasi dirinya menjadi dinding Bloch atau Néel
m = uniform(0.05, 0.05, -1)
m.setInShape(rect(512e-9, 32e-9).transl(-256e-9, 0, 0), uniform(0.05, 0.05, 1))

// Relaksasi
minimize()

// Paksa simpan hasil akhir
save(m)
"""
    with open(filename, "w") as f:
        f.write(mx3_code)
            
print(f"[*] {len(t_vals)} File .mx3 berhasil di-generate!")
print("[*] Jalankan: nohup bash -c 'for f in Sim_Tahap2_t*.mx3; do ./mumax3 \"$f\"; done' > sim_tahap2.log 2>&1 &")