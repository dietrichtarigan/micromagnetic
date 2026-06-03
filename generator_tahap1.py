import os

print("==================================================")
print(" GENERATOR SCRIPT: FASE 1 DETERMINISTIK FGaT      ")
print("==================================================\n")

variations = {
    'A': {'Ku1': 1.0e5, 'Dind': 0.8e-3},
    'B': {'Ku1': 2.0e5, 'Dind': 1.0e-3},
    'C': {'Ku1': 3.0e5, 'Dind': 1.5e-3}
}

mx3_template = """// TAHAP 1 — PHASE MAPPING DETERMINISTIK (Variasi {name})
SetGridsize(256, 128, 1)
SetCellsize(2e-9, 2e-9, 10e-9)

track       := cuboid(400e-9, 200e-9, 10e-9)
notch_atas  := cylinder(80e-9, 10e-9).transl(0, 100e-9, 0)
notch_bawah := cylinder(80e-9, 10e-9).transl(0, -100e-9, 0)
device      := track.sub(notch_atas.add(notch_bawah))
setgeom(device)

Msat  = 2.5e5
Aex   = 7.5e-12
AnisU = vector(0, 0, 1)

Ku1   = {ku1}
Dind  = {dind}

alpha = 0.5
Temp  = 0
SetSolver(5)
MaxErr = 1e-5

TableAdd(B_ext)
TableAdd(m.comp(2))
TableAdd(ext_topologicalcharge)

m = randomMag()
B_ext = vector(0, 0, 0)
relax()
save(m)
TableSave()

for B := 0.01; B <= 1.00; B += 0.01 {{
    B_ext = vector(0, 0, B)
    relax()
    TableSave()
    if (B >= 0.05 && B <= 0.60) {{
        save(m)
    }}
}}
"""

bash_script_content = "#!/bin/bash\n\n"

for name, params in variations.items():
    filename = f"var_{name}.mx3"
    with open(filename, 'w') as f:
        f.write(mx3_template.format(name=name, ku1=params['Ku1'], dind=params['Dind']))
    print(f"[*] Berhasil mencetak: {filename}")
    
    # Tambahkan perintah eksekusi ke bash script (berurutan agar VRAM GPU aman)
    bash_script_content += f"echo 'Mengeksekusi {filename}...'\n"
    bash_script_content += f"mumax3 {filename}\n"
    bash_script_content += f"echo 'Mengonversi OVF ke NPY untuk {name}...'\n"
    bash_script_content += f"mumax3-convert -numpy var_{name}.out/*.ovf\n\n"

# Cetak bash script
with open('run_semua.sh', 'w') as f:
    f.write(bash_script_content)

print("[*] Berhasil mencetak: run_semua.sh")
print("\nSelanjutnya jalankan perintah ini di terminal:")
print("bash run_semua.sh")