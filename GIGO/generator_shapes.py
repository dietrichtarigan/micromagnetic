import os

print("==================================================")
print(" GENERATOR: ANIMASI PEMBENTUKAN DOMAIN MAGNETIK   ")
print("==================================================\n")

Ms = 3.0e5
Aex = 7.5e-12
alpha = 1.0 

nx, ny, nz = 128, 128, 1
cell = 4e-9 

# PERBAIKAN SINTAKS GEOMETRI MUMAX3
shapes = {
    'Capsule': 'ellipse(400e-9, 150e-9)',                 # Butuh 2 argumen: dx, dy
    'Disk':    f'cylinder(400e-9, {nz*cell})',            # Butuh 2 argumen: diameter, tinggi
    'Square':  f'cuboid(400e-9, 400e-9, {nz*cell})'       # Butuh 3 argumen: panjang, lebar, tinggi
}

materials = {
    'Soft_Magnet': {'Ku': 0},      
    'Real_FGT':    {'Ku': 4.0e5}   
}

mx3_template = """// GEOMETRI: {shape_name} | MATERIAL: {mat_name}
SetGridsize({nx}, {ny}, {nz})
SetCellsize({cell}, {cell}, {cell})

setgeom({geometry})

Msat  = {Ms}
Aex   = {Aex}
Ku1   = {Ku}
AnisU = vector(0, 0, 1)
alpha = {alpha}
SetSolver(5)

m = randomMag()

autosave(m, 20e-12)
Run(1e-9)
"""

bash_script_content = "#!/bin/bash\n\n"

for mat_name, mat_props in materials.items():
    for shape_name, geometry in shapes.items():
        filename = f"animasi_{shape_name}_{mat_name}.mx3"
        
        with open(filename, 'w') as f:
            f.write(mx3_template.format(
                shape_name=shape_name, mat_name=mat_name,
                geometry=geometry, nx=nx, ny=ny, nz=nz, cell=cell,
                Ms=Ms, Aex=Aex, Ku=mat_props['Ku'], alpha=alpha
            ))
            
        print(f"[*] Mencetak: {filename}")
        bash_script_content += f"echo 'Mengeksekusi {filename}...'\n"
        bash_script_content += f"mumax3 {filename}\n"

bash_script_content += "\necho 'Mengonversi frame ke PNG...'\n"
bash_script_content += "mumax3-convert -png animasi_*.out/*.ovf\n"

with open('run_animasi.sh', 'w') as f:
    f.write(bash_script_content)

print("\n[*] Generator Selesai. Eksekusi dengan: bash run_animasi.sh")