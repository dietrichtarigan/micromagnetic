import os

print("==================================================")
print(" GENERATOR TAHAP 3: HUKUM KITTEL (FGAT FIXED)     ")
print("==================================================\n")

# Parameter Eksperimental FGaT Anda
A = 7.5e-12        
Ku = 4e5        
Ms = 2.5e5          
D = 0.5e-3          
alpha = 0.075
cell_size = 4e-9  

t_vals = [16, 24, 32, 48, 64, 80, 100]

for t in t_vals:
    nz = int(t * 1e-9 / cell_size)
    filename = f"Sim_Tahap3_FGT_t{t}nm.mx3"
    
    mx3_code = f"""// VERIFIKASI HUKUM KITTEL FGaT
SetCellsize({cell_size}, {cell_size}, {cell_size})

// KEMBALI KE KANVAS RAKSASA: 256x256 (1024 x 1024 nm)
// Wajib agar domain FGaT yang raksasa bisa masuk
SetGridsize(256, 256, {nz}) 

Msat  = {Ms}
Aex   = {A}
Ku1   = {Ku}
Dind  = {D}
AnisU = vector(0, 0, 1)
alpha = {alpha} 

// Thermal quench
m = randomMag()

// WAKTU EVOLUSI DIPERPANJANG: 2 ns
// Sistem PMA keras butuh waktu lama untuk memisahkan domain merah & biru
Run(2e-9) 
minimize()

save(m)
"""
    with open(filename, "w") as f:
        f.write(mx3_code)
            
print(f"[*] {len(t_vals)} File .mx3 (FGaT Canvas Besar) di-generate!")
print("[*] Jalankan: nohup bash -c 'for f in Sim_Tahap3_FGT_t*.mx3; do ./mumax3 \"$f\"; done' > sim_tahap3_fgt.log 2>&1 &")