# ASM-HEMT on Device 2 (GCON 2027 paper)

ASM-HEMT 101.0.0 (CMC standard GaN model; Verilog-A: github.com/sourabhberkeley/ASM-HEMT, ECL-2.0) compared with
Nazir et al.'s graded-channel model on Device 2 (IEEE TED 72(9), 2025, Figs. 6(b), 6(c), 7(b)).

| File | What |
| --- | --- |
| `asm_dc.py` | ASM-HEMT DC drain current in Python, transcribed line by line from `asmhemt.va` (SHMOD = TRAPMOD = GATEMOD = 0) |
| `asm_check.scs` | Spectre check at default parameters (access R off / on); 8 Dec: Python = Spectre `asm_gan` within 1e-5 / 1e-3 at 66 points |
| `fit_asm_d2.py` | fit to Fig. 6(b), same points, weights and rms as `fit2_dibl.py`; Fig. 7(b) checked; run `GAN_DEVICE=2 python3 asm/fit_asm_d2.py` |
| `asm_device2.json` | fitted card, fixed inputs with sources, rms |
| `asm_d2_fit.scs` | the fitted card in Spectre: transfer at 5 V, output at V_GS = -1, 0, +1 V |
| `spectre_asm_d2_fit.csv` | Spectre 20.1 results of `asm_d2_fit.scs` (8 Dec); Python agrees within 5e-4 |
| `check_asm_d1_spectre.py` | writes `asm_d1_fit.scs` (fitted Device 1 card, full precision) and compares a Spectre nutascii raw with `asm_dc.py` |
| `asm_d1_fit.scs`, `asm_d1_fit.raw` | the Device 1 card in Spectre `asm_gan` (12 Dec 2026, 0 errors, 0 warnings): transfer at 10 V, output at V_GS -1 ... +3 V |
| `spectre_asm_d1_fit.csv` | Spectre vs Python, 240 points: transfer max 3.6e-5, outputs max 5.3e-4 (knees only; 6e-6 at 10 V); PASS by Step 10a (1e-4 / 5e-3) |

Fixed from TCAD (Device 2 final deck): U0 = U0ACCS/D = 0.138 m^2/Vs, NS0ACCS/D = 3.6e16 m^-2, ETA0 = 0.1089 (the n6 -> n7
shift of -0.38 V), TBAR = 14.55 nm with eps_r = 9.5 (n8 C_g''). Geometry from the paper.
Result (8 Dec): rms 0.25 mA / 0.88 mS on Fig. 6(b) (Nazir model, our fit: 0.18 / 0.86); Fig. 7(b) 1.16 mA (1.41).
VSAT and VSATACCS at the 2.5e5 m/s bound, RSC at its 2e-5 Ohm m floor; THESAT 9.06, NFACTOR 1.26, DELTA 8.0.
