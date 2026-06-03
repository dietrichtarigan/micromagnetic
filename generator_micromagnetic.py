import os

print("==================================================")
print(" GENERATOR: MICROMAGNETIC REVERSAL (REVISI KETAT) ")
print("==================================================\n")

# Konfigurasi disesuaikan dengan kriteria resolusi analitik
materials = {
    'Cobalt': {
        'Ms': 1.4e6, 'Ku1': 5.3e5, 'Aex': 10e-12,
        'B_max': 1.0, 'B_step': 0.02,
        'nx': 256, 'ny': 32, 'nz': 2, 'cell': 2e-9,  # Resolusi 2 nm
        'save_range': 0.5  # Hanya simpan .ovf di rentang -0.5 T hingga 0.5 T
    },
    'FGT': {
        'Ms': 3.76e5, 'Ku1': 1.46e6, 'Aex': 10e-12,
        'B_max': 8.0, 'B_step': 0.1,
        'nx': 512, 'ny': 64, 'nz': 4, 'cell': 1e-9,  # Resolusi ketat 1 nm
        'save_range': 7.9  # Simpan di rentang transisi -7.9 T hingga 7.9 T
    }
}

mx3_template = """// MICROMAGNETIC REVERSAL: {mat} STRIP
// Resolusi sel: {cell_nm} nm. 
// Ukuran fisik dinamis: {lx_nm} x {ly_nm} x {lz_nm} nm
SetGridsize({nx}, {ny}, {nz})
SetCellsize({cell}, {cell}, {cell})

// Geometri Pita (Strip) dihitung secara dinamis dari ukuran grid
setgeom(cuboid({lx}, {ly}, {lz}))

// Demagnetisasi AKTIF (default MuMax3)
Msat  = {ms}
Ku1   = {ku1}
Aex   = {aex}
AnisU = vector(0, 0, 1)

alpha = 0.5
Temp  = 0
SetSolver(5)
MaxErr = 1e-7 // Diperketat untuk menjamin konvergensi dinding domain

TableAdd(B_ext.Comp(2)) // Medan luar searah sumbu mudah (Z)
TableAdd(m.Comp(0))     // mx (untuk deteksi dinding Néel)
TableAdd(m.Comp(1))     // my (untuk deteksi dinding Bloch)
TableAdd(m.Comp(2))     // mz (kurva histeresis)

// 1. Saturasi Penuh ke arah +Z
// Sesuai instruksi, menggunakan uniform() yang sudah terbukti jalan
m = uniform(0, 0, 1)
B_ext = vector(1e-4, 0, {b_max}) // Senggolan 0.1 mT di sumbu X
relax()
TableSave()
save(m)

// 2. Sweep Turun (Reversal) dari +B_max ke -B_max
for B := {b_max} - {b_step}; B >= -{b_max}; B -= {b_step} {{
    B_ext = vector(1e-4, 0, B)
    relax()
    TableSave()
    
    // Merekam spasial hanya di sekitar zona pembalikan agar disk tidak penuh
    if (B >= -{save_range} && B <= {save_range}) {{
        save(m) 
    }}
}}

// 3. Sweep Naik (Menyempurnakan Loop)
for B := -{b_max} + {b_step}; B <= {b_max}; B += {b_step} {{
    B_ext = vector(1e-4, 0, B)
    relax()
    TableSave()
}}
"""

bash_script_content = "#!/bin/bash\n\n"

for mat_name, props in materials.items():
    filename = f"micro_{mat_name}.mx3"
    
    # Kalkulasi dinamis ukuran geometri absolut (meter)
    lx = props['nx'] * props['cell']
    ly = props['ny'] * props['cell']
    lz = props['nz'] * props['cell']
    
    with open(filename, 'w') as f:
        f.write(mx3_template.format(
            mat=mat_name,
            ms=props['Ms'], ku1=props['Ku1'], aex=props['Aex'],
            b_max=props['B_max'], b_step=props['B_step'],
            nx=props['nx'], ny=props['ny'], nz=props['nz'],
            cell=props['cell'], cell_nm=props['cell']*1e9,
            lx=lx, ly=ly, lz=lz,
            lx_nm=lx*1e9, ly_nm=ly*1e9, lz_nm=lz*1e9,
            save_range=props['save_range']
        ))
        
    print(f"[*] Berhasil mencetak: {filename} (Geometri: {lx*1e9}x{ly*1e9}x{lz*1e9} nm)")
    bash_script_content += f"echo 'Mengeksekusi {filename}...'\n"
    bash_script_content += f"mumax3 {filename}\n"
    bash_script_content += f"mumax3-convert -numpy micro_{mat_name}.out/*.ovf\n\n"

with open('run_micro.sh', 'w') as f:
    f.write(bash_script_content)

print("\n[*] Skrip generator solid dan siap! Jalankan dengan: bash run_micro.sh")