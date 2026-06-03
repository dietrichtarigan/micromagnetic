import os
import math

print("==================================================")
print(" GENERATOR TAHAP 1: SWEEP A vs Ku (DOMAIN WALL)   ")
print("==================================================\n")

# Parameter Material
A_vals = [5e-12, 10e-12, 15e-12, 20e-12, 25e-12, 30e-12]
Ku_vals = [1e4, 3e4, 1e5, 3e5, 1e6]
Ms = 1.36e6
mu0 = 4 * math.pi * 1e-7

for A in A_vals:
    for Ku in Ku_vals:
        # Hitung faktor kualitas Q
        Q = (2 * Ku) / (mu0 * Ms**2)
        
        # Penamaan file yang rapi
        A_label = f"A{int(A*1e12)}"
        Ku_label = f"Ku{int(Ku)}"
        filename = f"Sim_{A_label}_{Ku_label}.mx3"
        
        mx3_code = f"""// VERIFIKASI LEBAR DINDING DOMAIN
// Parameter: A = {A} J/m, Ku = {Ku} J/m^3 (Q = {Q:.3f})

SetCellsize(2e-9, 2e-9, 2e-9)
SetGridsize(512, 16, 1) // Dimensi 1024 nm x 32 nm x 2 nm

// Material Dasar
Msat  = {Ms}
Aex   = {A}
Ku1   = {Ku}
AnisU = vector(0, 0, 1)
alpha = 0.5 // Damping tinggi agar cepat relaksasi

// Inisiasi Kondisi Awal: Dua Domain (Kiri +z, Kanan -z)
m = uniform(0, 0, -1)
m.setInShape(rect(512e-9, 32e-9).transl(-256e-9, 0, 0), uniform(0, 0, 1))

// Pencarian Energi Minimum
minimize()

// Simpan hasil akhir
save(m)
"""
        with open(filename, "w") as f:
            f.write(mx3_code)
            
print("[*] 30 File .mx3 berhasil di-generate!")
print("[*] Siap dieksekusi di GPU.")