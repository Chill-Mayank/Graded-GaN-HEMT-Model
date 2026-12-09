# Structure A: final TCAD deck

The stack of the paper's Sec. II (Figs. 1(a), 2(b)), "a deck similar to [14]": Al₀.₀₄GaN buffer 0.8 µm / GaN 40 nm / AlGaN graded
x = 0 → 0.27 over 6 nm / Al₀.₂₇GaN barrier 9 nm / SiN 50 nm, L_G = 50 nm, V_GS = V_DS = 0. Sentaurus T-2022.03-SP2, terminal flow.
Final run: **n5** (8 Dec 2026). n4 (15 Oct) is kept for comparison only.

| File | Role |
| --- | --- |
| `sde_dvs.cmd` | structure, mole fraction (nested windows, 0.1 nm steps), contacts, mesh |
| `sdevice.par` | run n4 parameters: the 40 nm GaN relaxed (copied from Device 1) |
| `sdevice_n5.par` | run n5: the Al₀.₀₄GaN buffer relaxed, channel, grade and barrier strained to a₀ = 3.1859 Å [CALC, Vegard], as Device 2 n5 |
| `n4_full.cmd`, `n5_full.cmd` | equilibrium with density gradient; n5 = n4 + the strain reference, nothing else |
| `Molefraction.txt` | AlGaN from GaN (x = 0) to AlN (x = 1) |
| `run_sA.sh` | `mesh`, `n4`, `n5`, `all`, `check` |
| `cut_sA.tcl`, `ns_sA.sh` | vertical cut at the gate centre (Y = 0.8 µm) by `svisual -b`, then peak density and n_s (±60 nm around the peak) |
| `expected_output.txt` | the 8 Dec result |

Physics as Device 2 (Fermi–Dirac, strain polarization, SRH + radiative, thermionic heterointerfaces, anisotropic permittivity,
surface donors 3×10¹³ cm⁻² [EX]), plus density gradient (MaterialDB defaults), and the gate work function 5.45 eV
[CALIBRATE in classical run n3 to the gate barrier 1.94 eV of Fig. 2(b)].

## Result (8 Dec 2026)

| Run | Strain reference | Peak n | n_s | Paper, Fig. 1(a) |
| --- | --- | --- | --- | --- |
| n4 | GaN relaxed; buffer strained to GaN | 9.80×10¹⁸ cm⁻³ | 3.385×10¹² cm⁻² | 9.1×10¹⁸ cm⁻³, 4.4×10¹² cm⁻² |
| **n5** | **buffer relaxed; layers above strained to it** | **9.67×10¹⁸ cm⁻³** | **3.326×10¹² cm⁻²** (−1.8 %) | |

The strain reference moves n_s by only 1.8 % here, unlike the 26 % of Device 2 (n4 → n5). Both Structure A runs are
self-consistent strain states: in n4 the strained buffer carries the piezoelectric charge at the back interface, in n5 the
compressed GaN does, and the two sheets nearly cancel in their effect on the channel. Device 2's n4 had the buffer relaxed
*and* the GaN unstrained, so no piezoelectric charge at the back interface at all; that state was the outlier.

Classical against density gradient (n3 against n4, the same GaN-relaxed deck): n_s 3.376 against 3.385×10¹² cm⁻² (0.3 %);
only the peak changes (1.20×10¹⁹ against 9.8×10¹⁸ cm⁻³). This supports the classical Device 2 runs.

Decision 6 Dec: the sheet-density gap to the paper (n5 24 % low) is not reported as a result; no sheet charge is fitted.
