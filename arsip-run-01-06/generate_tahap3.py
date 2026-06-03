import os

print("==================================================")
print(" GENERATOR TAHAP 3: HUKUM KITTEL (MATERIAL FGT)   ")
print("==================================================\n")

# Parameter Eksperimental FGT / FGaT
A = 7.5e-12      
Ku = 4e5       
Ms = 2.5e5         
D = 0.5e-3          
alpha = 0.075
cell_size = 4e-9  

# Sweep ketebalan 
t_vals = [16, 24, 32, 48, 64, 80, 100]

for t in t_vals:
    nz = int(t * 1e-9 / cell_size)
    filename = f"Sim_Tahap3_FGT_t{t}nm.mx3"
    
    mx3_code = f"""// VERIFIKASI HUKUM KITTEL (FGT STRIPE DOMAIN)
// Ketebalan t = {t} nm

SetCellsize({cell_size}, {cell_size}, {cell_size})
// GRID DIPERKECIL (128x128) AGAR 4X LEBIH CEPAT!
SetGridsize(128, 128, {nz}) 

Msat  = {Ms}
Aex   = {A}
Ku1   = {Ku}
Dind  = {D}
AnisU = vector(0, 0, 1)
alpha = {alpha} 

// Inisiasi acak (thermal quench)
m = randomMag()

// Biarkan berevolusi cepat, lalu relaksasi
Run(0.5e-9) // Durasi dikurangi setengah untuk menghemat komputasi
minimize()

save(m)
"""
    with open(filename, "w") as f:
        f.write(mx3_code)
            
print(f"[*] {len(t_vals)} File .mx3 (FGT Version) berhasil di-generate!")
print("[*] Jalankan: nohup bash -c 'for f in Sim_Tahap3_FGT_t*.mx3; do ./mumax3 \"$f\"; done' > sim_tahap3_fgt.log 2>&1 &")