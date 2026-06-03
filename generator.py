"""
================================================================================
GENERATOR FASE 1 — PHASE MAPPING SKYRMION Fe3GaTe2 (FGaT)
REVISED: Protokol LLG fisik, parameter literatur, analisis defensible
================================================================================

LANDASAN PARAMETER MATERIAL (semua nilai pada T = 300 K):
  Msat  : 3.8e5 A/m
          → Kajale et al., Nat. Commun. 2024 (bulk crystal, SQUID):
            PMA up to 3.88e5 J/m3; Ms ~380 kA/m konsisten dengan FGaT bulk.
            Digunakan juga di Ruiz et al., Nano Lett. 2024.

  Aex   : 1.33e-11 J/m  (≈ 13.3 pJ/m)
          → J. Phys. Chem. Lett. 2024: J = 1.32836e-12 J/m dari MFM+DFT.
            Konversi ke kontinum: Aex ≈ J * S² / a ≈ 1.33e-11 J/m (estimasi,
            a ≈ lattice parameter FGaT ~4 Å). Ini konsisten dengan Fe3GeTe2
            Aex ≈ 9.5e-12 J/m (Birch et al., J. Appl. Phys. 2019).

  Ku1   : di-sweep dari 3e5 hingga 7e5 J/m³
          → PMC 2024 (MBE epitaxial): Ku = 6.7e5 J/m3 (9-UC film, 300 K)
            Kajale et al.: up to 3.88e5 J/m3 (bulk)
            Range sweep mencakup kedua batas ini.

  Dind  : di-sweep dari 0.5e-3 hingga 2.0e-3 J/m²
          → Tidak ada pengukuran langsung Dind FGaT di literatur.
            Li et al., Nat. Commun. 2024: Néel skyrmion <100 nm di
            Fe3-xGaTe2, implisit Dind > 1 mJ/m². Range ini adalah
            parameter space exploration yang jujur.

  alpha : 0.02 (nilai fisik)
          → Fe3GeTe2: α ≈ 0.01-0.05 dari FMR linewidth (Albarracín et al.)
            α = 0.5 pada kode lama HANYA valid untuk konvergensi numerik,
            bukan representasi fisika.

CATATAN METODOLOGIS:
  - Protokol: randomMag() → relax(α=0.5) → reset α=0.02 → RunWhile(LLG)
    Ini adalah "hybrid" yang benar: relax() untuk approach minimum kasar,
    kemudian LLG dengan α fisik untuk equilibrasi yang valid.
  - Field sweep: unidirectional (0→Bmax), diklaim sebagai "ascending branch"
    secara eksplisit. Ini bukan kurva histeresis lengkap.
  - T = 0 K: deterministik, tidak ada stochastic LLG. Hasil valid sebagai
    T=0 ground state; thermal stability perlu studi terpisah.
  - Open boundary condition: efek demagnetisasi diperhitungkan secara
    implisit oleh MuMax3 melalui tensor demagnetisasi FFT.
================================================================================
"""

import os

# ============================================================
# PARAMETER MATERIAL — NILAI LITERATUR FGaT (300 K)
# ============================================================
MSAT   = 3.8e5    # A/m   — Kajale et al. Nat. Commun. 2024
AEX    = 1.33e-11 # J/m   — J. Phys. Chem. Lett. 2024 (MFM+DFT)
ALPHA_PHYSICAL = 0.02  # dimensionless — tipikal FGaT dari FMR
ALPHA_RELAX    = 0.50  # hanya untuk tahap konvergensi awal

# Parameter sweep: Ku dan Dind
# Ku mencakup range bulk (Kajale: ~3.88e5) hingga thin film (MBE: ~6.7e5)
# Dind: parameter space exploration — belum ada pengukuran langsung FGaT
variations = {
    'A': {'Ku1': 3.0e5, 'Dind': 0.8e-3},
    'B': {'Ku1': 5.0e5, 'Dind': 1.2e-3},
    'C': {'Ku1': 7.0e5, 'Dind': 1.8e-3},
    'D': {'Ku1': 5.0e5, 'Dind': 0.8e-3},  # kontrol: Ku sedang, D rendah
    'E': {'Ku1': 3.0e5, 'Dind': 1.8e-3},  # kontrol: Ku rendah, D tinggi
}

# ============================================================
# TEMPLATE MuMax3 — PROTOKOL LLG FISIK
# ============================================================
mx3_template = """\
// ============================================================
// FASE 1 — PHASE MAPPING DETERMINISTIK FGaT (Variasi {name})
// Parameter: Ku1 = {ku1} J/m3, Dind = {dind} J/m2
// Referensi parameter: lihat header generate_phase1_revised.py
// ============================================================

// --- GRID DAN GEOMETRI ---
// Grid: 512x256x1 sel @ 2x2x10 nm → domain 1024x512x10 nm
// Ukuran ini memberikan >10 skyrmion diameter (skyrmion ~50-100 nm di FGaT)
// sehingga bulk behavior terwakili dan boundary effect minimal.
SetGridsize(512, 256, 1)
SetCellsize(2e-9, 2e-9, 10e-9)

// Geometri track dengan notch sebagai nucleation site
// Notch diposisikan DALAM track (transl 70 nm < tepi 128 nm)
// agar membentuk constriction yang efektif, bukan hanya cekungan tepi.
track       := cuboid(900e-9, 450e-9, 10e-9)
notch_top   := cylinder(70e-9, 10e-9).transl(0,  160e-9, 0)
notch_bot   := cylinder(70e-9, 10e-9).transl(0, -160e-9, 0)
device      := track.sub(notch_top.add(notch_bot))
setgeom(device)

// --- PARAMETER MATERIAL (semua SI) ---
// Catatan: nilai ini adalah aproksimasi terbaik dari literatur (T=300K).
// Msat dan Aex BUKAN hasil DFT kamu sendiri — tandai ini di thesis.
Msat  = {msat}      // A/m   — Kajale et al., Nat. Commun. 2024
Aex   = {aex}       // J/m   — J. Phys. Chem. Lett. 2024
AnisU = vector(0, 0, 1)
Ku1   = {ku1}       // J/m3  — range dari Kajale (3.88e5) ke MBE epitaxial (6.7e5)
Dind  = {dind}      // J/m2  — parameter space exploration, belum ada ukur langsung
Temp  = 0           // K     — simulasi deterministik (T=0), bukan finite-T

// --- SOLVER DAN KONVERGENSI ---
SetSolver(5)          // Dormand-Prince RK45 dengan adaptive timestep
MaxErr = 1e-5         // error relatif per langkah waktu

// --- OUTPUT TABLE ---
TableAdd(B_ext)
TableAdd(m.comp(2))                  // mz = magnetisasi normal
TableAdd(ext_topologicalcharge)      // Q (Berg-Luscher diskrit)
TableAdd(ext_topologicalchargedensity) // distribusi q(r) — untuk verifikasi

// ============================================================
// TAHAP 1: INISIALISASI DAN RELAKSASI KASAR
// Tujuan: mendapatkan domain state yang fisikal dari randomMag()
// Strategi: alpha tinggi hanya untuk tahap ini (konvergensi cepat)
// ============================================================
m = randomMag()
alpha = {alpha_relax}     // damping tinggi HANYA untuk konvergensi awal
B_ext = vector(0, 0, 0)

// relax() mencari energy minimum lokal — cukup untuk state awal
relax()
save(m)
TableSave()

// ============================================================
// TAHAP 2: EQUILIBRASI LLG DENGAN ALPHA FISIK
// Tujuan: biarkan sistem berevolusi dengan dinamika yang representatif
// sebelum memulai field sweep.
// RunWhile: jalankan LLG sampai torque <1e-4 (konvergensi lebih ketat)
// ============================================================
alpha = {alpha_physical}  // reset ke nilai fisik FGaT (~0.02)
RunWhile(MaxTorque > 1e-4)

// ============================================================
// TAHAP 3: FIELD SWEEP (ascending branch, 0 → 1 T)
// CATATAN: Ini adalah ascending branch saja.
// Untuk kurva histeresis lengkap, perlu sweep balik (descending branch)
// dalam simulasi terpisah dengan initial state dari akhir ascending.
// Langkah 10 mT dipilih sebagai kompromi resolusi vs waktu komputasi.
// ============================================================
for B := 0.01; B <= 1.00; B += 0.01 {{
    B_ext = vector(0, 0, B)

    // Untuk setiap field step: equilibrasi LLG hingga konvergen
    // MaxTorque < 1e-4 adalah kriteria konvergensi yang lebih ketat
    // dibanding relax() default. Ini memastikan sistem benar-benar
    // di (lokal) minimum untuk field tersebut.
    RunWhile(MaxTorque > 1e-4)

    TableSave()

    // Simpan spin texture di window field yang diduga mengandung skyrmion
    // Window lebar (0.02-0.80 T) untuk tidak melewatkan fase apapun
    if (B >= 0.02 && B <= 0.80) {{
        save(m)
        // Simpan juga topological charge density untuk verifikasi spasial
        saveas(ext_topologicalchargedensity, "Qdensity_B{{}}")
    }}
}}

// ============================================================
// CATATAN UNTUK ANALISIS POST-SIMULASI:
// 1. Verifikasi |Q| dengan snapshot m di field plateau — pastikan
//    |Q| integer = jumlah skyrmion diskrit.
// 2. Cek distribusi Qdensity: harus ada hot spot terlokalisasi
//    untuk skyrmion sejati, bukan distribusi difus (domain walls).
// 3. Field di mana dQ/dB besar = kandidat phase boundary.
// 4. Bandingkan Var A-E untuk membuat phase diagram (Ku, D) space.
// ============================================================
"""

# ============================================================
# GENERATOR SCRIPT
# ============================================================
print("=" * 60)
print(" GENERATOR FASE 1 — PHASE MAPPING FGaT (REVISED)")
print(" Protokol: LLG fisik, parameter literatur")
print("=" * 60)
print()
print(f"Parameter material (fixed):")
print(f"  Msat  = {MSAT:.2e} A/m  [Kajale et al., Nat. Commun. 2024]")
print(f"  Aex   = {AEX:.2e} J/m  [J. Phys. Chem. Lett. 2024]")
print(f"  alpha = {ALPHA_PHYSICAL} (fisik) / {ALPHA_RELAX} (relaksasi awal)")
print(f"  T     = 0 K (deterministik)")
print()
print(f"Parameter sweep (5 variasi):")

bash_lines = [
    "#!/bin/bash",
    "# Run script untuk Fase 1 Phase Mapping FGaT (Revised)",
    "# CATATAN: jalankan berurutan untuk menghindari konflik VRAM GPU",
    "",
    "set -e  # hentikan jika ada error",
    "",
]

for name, params in variations.items():
    ku  = params['Ku1']
    d   = params['Dind']

    # Hitung dimensionless stability parameter κ = D / sqrt(A*K)
    # κ > 1 → spiral/skyrmion phase; κ < 1 → ferromagnetic dominan
    kappa = d / (AEX * ku) ** 0.5
    # Skyrmion radius estimasi: r_sk ~ π * A / (2 * D) [Bogomolnyi ansatz]
    r_sk_nm = 3.14159 * AEX / (2 * d) * 1e9

    print(f"  Var {name}: Ku={ku:.1e} J/m3, D={d:.1e} J/m2  "
          f"→ κ={kappa:.3f}, r_sk≈{r_sk_nm:.0f} nm")

    filename = f"var_{name}_revised.mx3"
    with open(filename, 'w') as f:
        f.write(mx3_template.format(
            name=name,
            ku1=ku,
            dind=d,
            msat=MSAT,
            aex=AEX,
            alpha_relax=ALPHA_RELAX,
            alpha_physical=ALPHA_PHYSICAL,
        ))
    print(f"    → Dicetak: {filename}")

    bash_lines += [
        f"echo '--- Memulai Var {name}: Ku={ku:.1e}, D={d:.1e} ---'",
        f"mumax3 {filename}",
        f"echo '    Mengonversi OVF → NPY...'",
        f"mumax3-convert -numpy var_{name}_revised.out/*.ovf",
        f"echo '    Var {name} selesai.'",
        "",
    ]

bash_lines.append("echo '=== SEMUA VARIASI SELESAI ==='")

with open('run_fase1_revised.sh', 'w') as f:
    f.write('\n'.join(bash_lines))
os.chmod('run_fase1_revised.sh', 0o755)

print()
print("[*] Dicetak: run_fase1_revised.sh")
print()
print("Jalankan dengan:")
print("  bash run_fase1_revised.sh")
print()
print("=" * 60)
print(" CATATAN PENTING UNTUK THESIS")
print("=" * 60)
print("""
1. PARAMETER STATUS:
   Msat dan Aex diambil dari literatur eksperimental/DFT (tercantum
   di header file ini). Ini adalah APROKSIMASI — bukan hasil DFT
   kamu sendiri. Wajib dinyatakan eksplisit di thesis.

2. SWEEP PARAMETER:
   Ku dan Dind di-sweep karena:
   (a) Ku memiliki nilai berbeda untuk bulk vs thin film FGaT
   (b) Dind belum pernah diukur langsung untuk FGaT — tidak ada
       nilai konsensus di literatur.
   Ini bukan kelemahan — ini adalah kontribusi: kamu memetakan
   ruang parameter yang relevan.

3. KLAIM YANG VALID DARI SIMULASI INI:
   - Phase boundary (Ku, D) untuk stabilitas skyrmion di FGaT-like material
   - Stability window ΔB sebagai fungsi parameter material
   - Prediksi anomali dQ/dB yang dapat diuji via THE measurement di BRIN

4. KLAIM YANG TIDAK VALID:
   - Nilai field saturasi absolut (tergantung Msat yang perlu dikonfirmasi)
   - Finite-temperature behavior (T=0 simulasi)
   - Dinamika real-time skyrmion (perlu run(), bukan RunWhile convergence)

5. VERIFIKASI WAJIB SEBELUM KLAIM PHASE DIAGRAM:
   - Snapshot spin texture di setiap plateau |Q| > 0
   - Konfirmasi |Q| = N_skyrmion (integer, terlokalisasi)
   - Cek topological charge density q(r) — harus ada hot spot diskrit
""")