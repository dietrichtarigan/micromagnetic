import os

print("==================================================")
print(" GENERATOR: SIMULASI HISTERESIS MOKE (SCALED 2D)  ")
print("==================================================\n")

mx3_template = """// SIMULASI HISTERESIS MOKE - FGaT SCALED 2.5D
SetGridsize(128, 128, 1)
SetCellsize(4e-9, 4e-9, 4e-9) // Area 512 x 512 nm^2

setgeom(cuboid(512e-9, 512e-9, 4e-9))

Msat  = 3.0e5
Aex   = 7.5e-12
AnisU = vector(0, 0, 1)
alpha = 0.5 
SetSolver(5)
MaxErr = 1e-6

// ----------------------------------------------------
// TRIK MOKE: Injeksi Cacat Artifisial (Pinning Sites)
// Membuat 4 zona dengan variasi Ku untuk mensimulasikan batas butir
// Ini memastikan domain merayap secara realistis, tidak flip serentak!
// ----------------------------------------------------
Ku1 = 4.0e5 // Base FGaT
defRegion(1, cylinder(60e-9, 4e-9).transl(100e-9, 50e-9, 0))
defRegion(2, cylinder(80e-9, 4e-9).transl(-100e-9, -80e-9, 0))
defRegion(3, cuboid(50e-9, 100e-9, 4e-9).transl(-50e-9, 100e-9, 0))
defRegion(4, ellipse(90e-9, 40e-9).transl(80e-9, -100e-9, 0))

Ku1.setRegion(1, 3.6e5) // Lebih lemah 10%
Ku1.setRegion(2, 4.4e5) // Lebih kuat 10%
Ku1.setRegion(3, 3.8e5) // Lebih lemah 5%
Ku1.setRegion(4, 4.2e5) // Lebih kuat 5%

// ----------------------------------------------------
// PROTOKOL SWEEP HISTERESIS (+1.5 T ke -1.5 T)
// ----------------------------------------------------
B_max := 1.5
B_step := 0.05

// 1. Saturasi Awal
m = uniform(0, 0, 1)
B_ext = vector(0, 0, B_max)
relax()
save(m) // Frame 0: B = +1.5 T

// 2. Sweep Turun
for B := B_max - B_step; B >= -B_max; B -= B_step {
    B_ext = vector(0, 0, B)
    relax()
    save(m)
}

// 3. Sweep Naik
for B := -B_max + B_step; B <= B_max; B += B_step {
    B_ext = vector(0, 0, B)
    relax()
    save(m)
}
"""

with open("simulasi_moke.mx3", "w") as f:
    f.write(mx3_template)

bash_script = """#!/bin/bash
echo 'Mengeksekusi Simulasi Histeresis MOKE...'
mumax3 simulasi_moke.mx3
echo 'Mengonversi output ke NumPy...'
mumax3-convert -numpy simulasi_moke.out/*.ovf
"""

with open("run_moke.sh", "w") as f:
    f.write(bash_script)

print("[*] Selesai! Jalankan: bash run_moke.sh")