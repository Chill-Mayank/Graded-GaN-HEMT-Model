# Device 2: final TCAD deck

Short-channel graded HEMT of Nazir et al., IEEE TED 72(9), 2025, Fig. 5(b). Sentaurus T-2022.03-SP2, terminal flow. Frozen 6 Dec 2026.

The structure, parameter and command files here are byte-identical copies of the files that ran on the server: mesh n1 (10 Nov) and runs n5 (10 Nov), n7 and n8 (16 Nov). Every Device 2 TCAD number in the thesis and in the compact model (`device2.py`) comes from these three runs. `d2_extract.py` reads them back from the run outputs, and on 6 Dec it reproduced every recorded value from the original output files (table below). The run history, with one change and its reason per run, is in `tcad_scripts/device2/` (n2 → n8).

Tags: [P] paper · [R14] ref. [14] · [EX] Synopsys GaN example · [CALC] · [ASSUME] · [CALIBRATE] · [DEVIATION] · [NUM] numerical only

## Files

| File | Role | md5 |
| --- | --- | --- |
| `sde_dvs.cmd` | structure, Al mole fraction, doping, contacts, mesh (SDE); builds `n1_msh.tdr` | `2c7b1cbeac46003df1a859685dcaf954` |
| `sdevice_n5.par` | lattice orientation, gate tunnelling masses, buffer relaxed, layers above strained to the buffer lattice | `aaff80276d1f7f24c8ed1f9004ae4a48` |
| `n5_full.cmd` | run n5: equilibrium | `8850b33e2060a3b6d476c532934f5310` |
| `n8_full.cmd` | run n8: gate sweep at V_DS = 0.05 V with 19 snapshots | `2f31cdfe7fb5855d2a9623345aaf5841` |
| `n7_full.cmd` | run n7: gate sweep at V_DS = 5 V | `67622d390bc1cc8fb2edf5ce34c332f2` |
| `Molefraction.txt` | tells SDevice that AlGaN runs from GaN (x = 0) to AlN (x = 1); without it AlGaN gets silicon parameters | `07ff4285253aba71b1c1fb0b6a1c1caf` |
| `run_d2.sh` | mesh and the three runs, one after another; `check` prints start/end time and the model lines of each `.out` | |
| `d2_extract.py` | every number the compact model takes from TCAD, printed beside the recorded value; reads the outputs in this folder or in a folder given as argument (read only) and writes `d2_numbers.json`, `dev2_n8_ns.csv` to the current folder | |
| `expected_output.txt` | what `d2_extract.py` printed on the original output files (6 Dec) | |
| `MD5SUMS` | checksums of the six run files, for `md5sum -c MD5SUMS`; checked equal to the server's `GaN_Dev2` copies on 6 Dec | |
| `dev2_n8_ns_all19.csv` | n_s and centroid under the gate at all 19 n8 snapshots | |

Run n6 is not here: n8 is n6 plus TDR snapshots, the same deck otherwise. Up to V_GS = −1.87 V they took the same solver steps and agree within 0.014 %. From −1.4 V on, n8 also stops at its snapshot voltages, so its points differ slightly: on the full n8 file (server, 6 Dec) V_th at 0.05 V is −0.8422 V against n6's −0.8431 V, and the DIBL shift is −0.3801 V against −0.3792 V.

## Structure (sde_dvs.cmd)

| Item | Value | Source |
| --- | --- | --- |
| Substrate | 0.1 µm Oxide stand-in, polarization off at its interface | [ASSUME]: Fig. 5(b) says only "Substrate" |
| Buffer | Al₀.₀₄Ga₀.₉₆N, 0.8 µm | x [P, Fig. 5(b)]; thickness [R14] |
| Deep acceptors | DeepLevels 5×10¹⁶ cm⁻³ in the lower 0.2 µm of the buffer | [EX] [ASSUME] |
| Channel | GaN, 40 nm | [R14] |
| Graded layer | AlₓGa₁₋ₓN, 6 nm, x = 0 (GaN side) → 0.15 (top), 60 nested windows of 0.1 nm | [P, Fig. 5(b) and Sec. III]; windows [NUM] |
| Barrier | Al₀.₂₇Ga₀.₇₃N, 9 nm | x [P, Fig. 5(b)]; thickness [R14] |
| Passivation | SiN, 50 nm | [R14] |
| L_SG / L_G / L_GD | 0.6 / 0.05 / 0.6 µm | [P, Fig. 5(b)] |
| Source/drain | regrown n⁺ GaN, 5×10¹⁹ cm⁻³, 0.5 µm long, reaching 20 nm into the GaN | regrown n⁺ [P, Fig. 5(b)]; doping, depth, length [ASSUME] |
| Background doping | 1×10¹⁰ cm⁻³ | [ASSUME] |
| Width | 2D with AreaFactor 10³ µm, so currents are per mm; W = 2 × 37.5 µm = 75 µm | [P, Sec. III] |
| Mesh | ≤ 0.5 nm normal to the 2DEG interfaces; 1 nm × 10 nm in the channel; 2 nm lateral at the gate and the n⁺ edges | [NUM] |

## Physics (n5_full.cmd, sdevice_n5.par; the same in n7 and n8)

| Setting | Value | Source |
| --- | --- | --- |
| Statistics | Fermi–Dirac | [P] |
| Polarization | `Piezoelectric_Polarization(strain)`; buffer `relax = 1`; channel, grade, barrier and n⁺ blocks strained to a₀ = 3.1859 Å | model [P]; `strain` only [DEVIATION, as all our decks]; relaxed buffer [Ambacher et al., JAP 85, 3222, 1999]; a₀ of Al₀.₀₄GaN by Vegard [CALC] |
| Recombination | SRH + radiative | SRH [P]; radiative [EX] |
| Mobility | Masetti doping dependence + Caughey–Thomas saturation, MaterialDB defaults | [EX]; not calibrated: the paper and [14] give no Device 2 mobility |
| Heterointerfaces | thermionic emission | [EX] |
| Poisson | anisotropic permittivity | [EX] |
| Gate | Schottky, work function 5.45 eV, nonlocal tunnelling (GateNLM, m_t = 0.25), Resist 10 | 5.45 eV [CALIBRATE on Structure A, Fig. 2(b)]; Device 2 needs no shift: 1 mA/mm at −1.464 V against −1.457 V measured [P, Fig. 6(b)] |
| Source/drain | ohmic on n⁺ GaN, Resist 10 | ohmic [standard for regrown n⁺]; Resist [ASSUME] |
| Surface donors | 3×10¹³ cm⁻² at 0.36 eV above midgap, AlGaN/SiN interface | [EX] [ASSUME] |
| Channel acceptors | 1×10¹⁵ cm⁻³ at 0.45 eV, GaN channel | [EX] [ASSUME] |
| Quantum correction | none (classical) | [NUM]: density gradient diverged in n2/n3 and is not in the paper's TCAD list [P] |
| Temperature | 300 K, no self-heating | [ASSUME] |

## Runs

| Run | Deck | Bias | Writes | Wall time |
| --- | --- | --- | --- | --- |
| mesh | `sde_dvs.cmd` | – | `n1_msh.tdr` | 5 s |
| n5 | `n5_full.cmd` | V_GS = V_DS = 0 | `n5_Equi_des.tdr`, `n5_des.plt` | 31 s |
| n8 | `n8_full.cmd` | V_DS = 0.05 V; V_GS −3 → +1 V, steps ≤ 20 mV; snapshots every 0.1 V from −1.4 to +0.4 V | `IdVg_n8_des.plt`, `n8_vg_0000_des.tdr` … `n8_vg_0018_des.tdr` | ≈ 1 h |
| n7 | `n7_full.cmd` | V_DS = 5 V [P, Fig. 6(b) bias]; V_GS −3 → +1 V | `IdVg_n7_des.plt` | ≈ 3 h (12.8 h CPU, 4.5 GB) |

## How to run (server)

Use a new folder next to the originals, never `GaN_Dev2` itself, and run one job at a time. Make the folder, copy this folder's files into it, then:

```bash
cd /home/TESLA/Synopsys1/STDB/hemt/final_dev2
nohup sh run_d2.sh all > run_d2.log 2>&1 &
sh run_d2.sh check
python3 d2_extract.py
```

`run_d2.sh` skips any run whose `.out` already exists. `check` should show, for each run, a start date from today and these counts: Molefraction 1, strain 1, WorkFunction = 5.45 eV 1, relax = 1 1, a0 = 3.1859 5. Then compare the `d2_extract.py` table with `expected_output.txt`. Differences to expect: the run column reads n8 where it says n6, `ns_vs_vgs` has 19 rows instead of 7, the V_OFF fit is skipped on the server (it needs `gate.py`), and in the repo a second fit to all 19 snapshots is printed below the first.

The script also reads the original outputs without touching them: from a folder next to `GaN_Dev2`, `python3 d2_extract.py ../GaN_Dev2` writes its results to the current folder.

## What the compact model takes from these runs (device2.py)

| device2.py | Value | Run | How |
| --- | --- | --- | --- |
| `V_OFF_N8` | −0.63 V | n8 | least-squares fit of the paper's charge equation (`gate.n_exact`) to log n_s under the gate, at V_GS = −1, −0.9, −0.8, −0.7, −0.4, 0 and +0.4 V; the same fit gives C_g″/q = 3.32×10¹² cm⁻²/V |
| `DIBL_5V` | −0.38 V | n8 → n7 | V_th(5 V) − V_th(0.05 V) = −1.222 − (−0.843) V. ELR at the g_m peak; at 0.05 V minus V_DS/2 [Ortiz-Conde et al., Microelectron. Reliab. 42, 583, 2002] |
| `V_OFF` | −1.01 V | – | `V_OFF_N8 + DIBL_5V`: the model has no DIBL and Fig. 6(b) is measured at 5 V |
| `MU_LF` | 1380 cm²/V·s | n8, V_GS = 0 | eMobility weighted by eDensity on the vertical cut at the gate centre (1384) |
| `N_ACC` | 3.6×10¹² cm⁻² | n8, V_GS = 0 | n_s on cuts through the middle of the source and drain access regions, y = 0.80 / 1.45 µm (3.63 / 3.58×10¹²) |
| `U0_ACC` | 1380 cm²/V·s | n8, V_GS = 0 | start value; the same access cuts give 1372 / 1373 |

n_s is eDensity integrated from the barrier top (x = −0.955 µm) down to x = −0.85 µm: barrier, grade, the 40 nm GaN and the top 50 nm of the buffer.

## Expected output

From the original `GaN_Dev2` outputs (n5, the full n8 file with all 19 snapshots, n7), run in the repo on 6 Dec 2026. The server's Python has no h5py, so it prints only the rows that come from the current files; the V_OFF fit needs `gate.py` and runs only in the repo. Every recorded value is reproduced. Fitting all 19 snapshots instead of the seven used on 16 Nov moves V_OFF by −4.6 mV (−0.6341 V against −0.6295 V), which leaves `V_OFF_N8 = −0.63 V` unchanged. The 19 sheet densities are in `dev2_n8_ns_all19.csv`.

```
key           run                                   value  unit         recorded  check  used as
ns_gate_eq    n5                                2.347e+12  cm^-2        2.35e+12  same   n5: n_s under the gate (README)
ns_acc_eq     n5                    3.658e+12 / 3.658e+12  cm^-2                         
vth_lin       n8                                  -0.8422  V               -0.84  same   n6: V_th (ELR) at 0.05 V
v1mA_lin      n8                                  -0.8592  V               -0.86  same   n6: 1 mA/mm
gm_lin        n8                            109.3 / -0.72  mS/mm, V                      
ss_lin        n8                                     88.4  mV/dec                        
vgs_range_lin n8                                -2.99 / 1  V                             
vth_sat       n7                                   -1.222  V               -1.22  same   n7: V_th (ELR) at 5 V (-0.84 - 0.38)
v1mA_sat      n7                                   -1.464  V              -1.464  same   n7: 1 mA/mm (measured -1.457 V [P, Fig. 6(b)])
gm_sat        n7                          395.9 / -0.5113  mS/mm, V                      
id0_sat       n7                                    477.2  mA/mm                         
ss_sat        n7                                    106.8  mV/dec                        
vgs_range_sat n7                                -2.99 / 1  V                             
dibl_shift    n8 -> n7                            -0.3801  V               -0.38  same   DIBL_5V in device2.py
dibl_sigma    n8 -> n7                            0.07678  V/V                           
ns_vs_vgs     n8                                  19 rows                                -> dev2_n8_ns.csv
dns_dv        n8                                3.608e+12  cm^-2/V                       
d_eff         n8                                    14.55  nm                            
mu_gate0      n8                                     1384  cm^2/Vs          1380  same   MU_LF in device2.py (cm^2/Vs)
nacc_src      n8                                3.626e+12  cm^-2        3.63e+12  same   N_ACC in device2.py (3.6e12, mean of the two cuts)
nacc_drn      n8                                3.579e+12  cm^-2        3.58e+12  same   N_ACC in device2.py
mu_acc_src    n8                                     1372  cm^2/Vs          1380  same   U0_ACC in device2.py (start value)
mu_acc_drn    n8                                     1373  cm^2/Vs                       
voff_fit      n8                                  -0.6295  V               -0.63  same   V_OFF_N8 in device2.py
u_fit         n8                                3.318e+12  cm^-2/V      3.32e+12  same   C_g''/q fitted with V_OFF (make_figures.py)
voff_fit_all  n8                                  -0.6341  V                             
u_fit_all     n8                                 3.33e+12  cm^-2/V
```

## Limits of this deck

- Classical drift–diffusion with no quantum correction, so the electron peak sits closer to the interface than in a Schrödinger–Poisson or density-gradient solution.
- Isothermal. The paper's DC data are continuous-sweep measurements [P], so self-heating may shape the high-current output curves of Fig. 7(b); this deck cannot show it.
- Traps, background doping, the substrate and the n⁺ contact geometry are assumptions ([EX]/[ASSUME]); none is calibrated to a Device 2 measurement.
- The mobility is the MaterialDB default for undoped GaN, because no Device 2 Hall data exist in the paper or [14].

## 9 Dec 2026: output conductance check (run n9, no model change)

`n9_full.cmd` = n7 with output curves at V_GS = 0 and -0.5 V (isothermal). Saturation g_ds over V_DS 3-7 V:
TCAD 1.44 / 1.80 mS; measured DC [P, Fig. 7(b)] 1.35 / 1.75 mS; compact model (DIBL, D5) 2.37 / 2.50 mS.
TCAD at 3 V: 2.44 / 2.65 mS; measured RF g_ds [P, Fig. 9(c)] about 3.5 mS at a comparable bias.
Reading: the deck is right at DC (no self-heating needed); the compact model's linear DIBL term overestimates DC g_ds by
~0.6-0.9 mS (Fig. 7(b) rms 1.40 mA already includes this); the RF excess over TCAD is frequency dispersion (traps, thermal),
outside both TCAD at DC and the paper's model. Documented as a limitation; the model is not refitted.
