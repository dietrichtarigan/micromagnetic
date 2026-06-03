import os

print("==================================================")
print(" GENERATOR FINAL: ANISOTROPI COBALT & FGT         ")
print("==================================================\n")

materials = {
    'Cobalt': {'Ms': 1.4e6, 'Ku1': 5.3e5, 'B_max': 1.0, 'B_step': 0.01}, 
    'FGT':    {'Ms': 3.76e5, 'Ku1': 1.46e6, 'B_max': 9.5, 'B_step': 0.05} 
}

# Menyuntikkan senggolan 1e-4 T (0.1 mT) ke sumbu ortogonal
axes = {
    'Easy': {
        'b_vector': 'vector(1e-4, 0, B)',  # Senggolan di X, Sapuan di Z
        'table_b': 'B_ext.Comp(2)', 
        'table_m': 'm.Comp(2)', 
        'm_init': 'uniform(0, 0, -1)'      # Tipe Config yang benar
    },
    'Hard': {
        'b_vector': 'vector(B, 0, 1e-4)',  # Sapuan di X, Senggolan di Z
        'table_b': 'B_ext.Comp(0)', 
        'table_m': 'm.Comp(0)', 
        'm_init': 'uniform(-1, 0, 0)'      # Tipe Config yang benar
    }
}

mx3_template = """// UJI ANISOTROPI: {mat} - {axis} AXIS
SetGridsize(1, 1, 1)
SetCellsize(5e-9, 5e-9, 5e-9)

// Mematikan efek pinggiran geometri
EnableDemag = false 

Msat  = {ms}
Ku1   = {ku1}
Aex   = 10e-12 // Dummy value untuk membungkam 'Note: Aex = 0'
AnisU = vector(0, 0, 1) 

alpha = 0.5
Temp  = 0
SetSolver(5)
MaxErr = 1e-6

TableAdd({table_b})
TableAdd({table_m})

// Inisialisasi awal
m = {m_init}
relax()

// Sweep Naik
for B := -{b_max}; B <= {b_max}; B += {b_step} {{
    B_ext = {b_vector}
    relax()
    TableSave()
}}

// Sweep Turun 
for B := {b_max} - {b_step}; B >= -{b_max}; B -= {b_step} {{
    B_ext = {b_vector}
    relax()
    TableSave()
}}
"""

bash_script_content = "#!/bin/bash\n\n"

for mat_name, mat_props in materials.items():
    for axis_name, axis_props in axes.items():
        filename = f"run1_{mat_name}_{axis_name}.mx3"
        
        with open(filename, 'w') as f:
            f.write(mx3_template.format(
                mat=mat_name, axis=axis_name,
                ms=mat_props['Ms'], ku1=mat_props['Ku1'],
                b_max=mat_props['B_max'], b_step=mat_props['B_step'],
                b_vector=axis_props['b_vector'], 
                table_b=axis_props['table_b'],
                table_m=axis_props['table_m'],
                m_init=axis_props['m_init']
            ))
            
        print(f"[*] Berhasil mencetak: {filename}")
        bash_script_content += f"echo 'Mengeksekusi {filename}...'\n"
        bash_script_content += f"mumax3 {filename}\n\n"

with open('run_anisotropi.sh', 'w') as f:
    f.write(bash_script_content)

print("\n[*] Generator Selesai. Eksekusi di terminal dengan: bash run_anisotropi.sh")