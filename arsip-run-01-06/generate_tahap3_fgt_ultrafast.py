import os

print("==================================================")
print(" GENERATOR TAHAP 3: FGaT STRIPE (ULTRA-FAST 2D)   ")
print("==================================================\n")

# Parameter Eksperimental FGaT 
A = 7.5e-12        
Ku = 4e5        
Ms = 2.5e5          
D = 0.5e-3          
alpha = 1.0
t_vals = [16, 24, 32, 48, 64, 80, 100]

for t in t_vals:
    filename = f"Sim_Tahap3_FGT_t{t}nm.mx3"
    
    mx3_code = f"""// VERIFIKASI HUKUM KITTEL FGaT (2D SLAB APPROXIMATION)
// Sumbu X dan Y tetap 4 nm untuk resolusi dinding domain.
// Sumbu Z di-set langsung setebal sampel t = {t} nm.
SetCellsize(4e-9, 4e-9, {t}e-9) 

// KANVAS RAKSASA (1024x1024 nm), TETAPI HANYA 1 LAYER (nz = 1)!
// Beban komputasi turun 96%
SetGridsize(256, 256, 1) 

Msat  = {Ms}
Aex   = {A}
Ku1   = {Ku}
Dind  = {D}
AnisU = vector(0, 0, 1)

// TRICK KINEMATIKA: Overdamped dynamics
// Kita naikkan alpha ke 1.0 (kritis) hanya agar spin cepat jatuh ke ground state
// tanpa berosilasi buang-buang waktu simulasi. (Tidak mengubah fisika hasil akhir).
alpha = 1.0 

m = randomMag()

// Waktu evolusi cukup 0.2 ns karena redaman sangat tinggi
Run(0.2e-9) 
minimize()

save(m)
"""
    with open(filename, "w") as f:
        f.write(mx3_code)
            
print(f"[*] {len(t_vals)} File .mx3 (Ultra-Fast FGaT) berhasil di-generate!")
print("[*] Jalankan: nohup bash -c 'for f in Sim_Tahap3_FGT_t*.mx3; do ./mumax3 \"$f\"; done' > sim_tahap3_fgt.log 2>&1 &")