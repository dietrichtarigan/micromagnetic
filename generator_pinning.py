import os

print("==================================================")
print(" GENERATOR: DOMAIN WALL PINNING DYNAMICS (FGT)    ")
print("==================================================\n")

# Konfigurasi Geometri dan Material (Fokus pada FGT yang PMA-nya dominan)
Ms    = 3.76e5
Ku1   = 1.46e6
Aex   = 10e-12
alpha = 0.5
cell  = 1e-9  # Resolusi ketat 1 nm untuk FGT

# Ukuran Dasar Strip (1000 x 100 x 4 nm)
nx, ny, nz = 1000, 100, 4
L_x, L_y, L_z = nx*cell, ny*cell, nz*cell

# Variasi Kedalaman Notch (Delta w) dalam nanometer
notch_depths = [0, 10, 20] # 0 = Pita mulus (kontrol), 10 & 20 = Pinning
notch_width  = 20e-9       # Lebar notch 20 nm

mx3_template = """// DOMAIN WALL PINNING: FGT dengan Notch Kedalaman {depth} nm
SetGridsize({nx}, {ny}, {nz})
SetCellsize({cell}, {cell}, {cell})

// 1. DESAIN GEOMETRI PINNING (NOTCH)
strip := cuboid({L_x}, {L_y}, {L_z})
notch_top := cuboid({w_notch}, {d_notch}, {L_z}).transl(0, {L_y}/2, 0)
notch_bot := cuboid({w_notch}, {d_notch}, {L_z}).transl(0, -{L_y}/2, 0)

// Mengikis pita utama dengan notch atas dan bawah (jika depth > 0)
if {depth} > 0 {{
    setgeom(strip.sub(notch_top.add(notch_bot)))
}} else {{
    setgeom(strip)
}}

// 2. PARAMETER MATERIAL FGT
Msat  = {Ms}
Ku1   = {Ku1}
Aex   = {Aex}
AnisU = vector(0, 0, 1)

alpha = {alpha}
Temp  = 0
SetSolver(5)
MaxErr = 1e-7

TableAdd(B_ext.Comp(2))
TableAdd(m.Comp(2))
TableAdd(E_total)
TableAdd(E_demag)
TableAdd(E_anis)

// 3. INISIALISASI DINDING DOMAIN MANUAL
// Membagi pita menjadi dua region di x = -200 nm
defRegion(0, xrange(-inf, -200e-9))
defRegion(1, xrange(-200e-9, inf))

m.setRegion(0, uniform(0, 0, 1))   // Kiri: +Z
m.setRegion(1, uniform(0, 0, -1))  // Kanan: -Z
minimize() // Relaksasi awal untuk membentuk profil tanh/sech yang presisi
save(m)    // Snapshot profil awal DW

// 4. PROTOKOL PINNING & DEPINNING
// Sweep medan dorong (drive field) ke arah +Z dari 0 T hingga 0.2 T
// 0.2 T dipilih karena berada di atas H_W FGT (0.118 T), 
// memastikan depinning terjadi bahkan untuk notch yang dalam.
B_max := 0.20
B_step := 0.005

for B := 0.0; B <= B_max; B += B_step {{
    B_ext = vector(0, 0, B)
    relax()
    TableSave()
    
    // Simpan snapshot khusus di sekitar medan depinning potensial
    if (B >= 0.05 && B <= 0.15) {{
        save(m)
    }}
}}
"""

bash_script_content = "#!/bin/bash\n\n"

for depth in notch_depths:
    filename = f"pinning_FGT_{depth}nm.mx3"
    
    # Kalkulasi dimensi notch (dikali 2 karena kita menggunakan .transl ke tepi)
    # Kedalaman translasi dihitung dari pusat (0,0)
    d_notch_str = f"{depth * 2e-9}" 
    
    with open(filename, 'w') as f:
        f.write(mx3_template.format(
            depth=depth,
            nx=nx, ny=ny, nz=nz, cell=cell,
            L_x=L_x, L_y=L_y, L_z=L_z,
            w_notch=notch_width, d_notch=d_notch_str,
            Ms=Ms, Ku1=Ku1, Aex=Aex, alpha=alpha
        ))
        
    print(f"[*] Berhasil mencetak: {filename}")
    bash_script_content += f"echo 'Mengeksekusi {filename}...'\n"
    bash_script_content += f"mumax3 {filename}\n"
    bash_script_content += f"mumax3-convert -numpy pinning_FGT_{depth}nm.out/*.ovf\n\n"

with open('run_pinning.sh', 'w') as f:
    f.write(bash_script_content)

print("\n[*] Skrip eksperimen Pinning siap! Jalankan dengan: bash run_pinning.sh")