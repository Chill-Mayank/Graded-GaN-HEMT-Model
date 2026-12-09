# Final TCAD decks

One folder per simulated structure, holding exactly the files whose runs give the TCAD numbers in the thesis and in the compact model. Each folder has its own run script, its own extraction script and the output to expect. Sentaurus T-2022.03-SP2, terminal flow. The run-by-run history (one change per run, with the reason) stays in `tcad_scripts/` and in the TCAD replication manual.

Decisions (6 Dec 2026): all four structures get a final deck. Reruns happen only where a check is needed, plus one full rerun of everything before submission. Structure A is frozen at n5 (8 Dec; n4 until then) with no fitted sheet charge, and its sheet-density gap is not reported. TCAD runs whatever the compact model needs, as in Nazir et al.

## Status

| Folder | Structure | Paper figures it supports | Model inputs | Status |
| --- | --- | --- | --- | --- |
| `device2/` | Device 2, Fig. 5(b): 50 nm gate, Al₀.₂₇GaN barrier on a 6 nm grade | Fig. 6(b) TCAD check; C_g″ (Sec. III) | V_OFF, DIBL, μ_LF, N_ACC | final, 6 Dec: files = runs n5, n7, n8; extraction reproduces every recorded value |
| `device1/` | Device 1, Fig. 5(a): 0.7 µm gate on a 20 nm grade, no barrier | Figs. 6(a), 7(a) TCAD check | gate WF, χ, grade polarization, N_ACC | final physics 9 Dec (option B): Ni gate 5.15 eV, grade relax 0.70; run n28 is the final transfer curve (rms 3.5 mA / 4.4 mS vs Fig. 6(a)); calibration in `device1_cal/`; see `device1/README.md` |
| `structA/` | Sec. II stack ([14]-like: grade 0 → 0.27 under an Al₀.₂₇GaN barrier) | Figs. 1(a), 2(b) | none | final, 8 Dec: run n5 = n4 with the buffer relaxed (as Device 2); n_s 3.326×10¹² cm⁻² (n4 3.385, −1.8 %) |
| `lg_study/` | Device 2 with L_G = 50–700 nm, graded and abrupt | none (extension) | none | Stage 4 |

## What the compact model takes from TCAD

The model never reads TCAD files. The numbers below are typed into `device1.py` / `device2.py` with a [TCAD] tag, and each final folder's extraction script prints them again from the run outputs.

| Model file, name | Value | Run | Meaning |
| --- | --- | --- | --- |
| `device2.py` `V_OFF_N8` | −0.63 V | Device 2 n8 | charge equation fitted to n_s(V_GS) under the gate at V_DS = 0.05 V |
| `device2.py` `DIBL_5V` | −0.38 V | Device 2 n8 → n7 | threshold shift from V_DS = 0.05 V to 5 V |
| `device2.py` `MU_LF` | 1380 cm²/V·s | Device 2 n8 | n-weighted electron mobility under the gate, V_GS = 0 |
| `device2.py` `N_ACC`, `U0_ACC` | 3.6×10¹² cm⁻², 1380 cm²/V·s | Device 2 n8 | access-region sheet density and its mobility (start value), V_GS = 0 |
| `device1.py` `WF_GATE` | 6.415 eV | Device 1 n13 | [CALIBRATE]: n13's turn-on (10 mA at −0.995 V, WF 6.2 eV) moved +0.215 V onto the measured −0.78 V [P, Fig. 6(a)] |
| `device1.py` `CHI_TOP`, `CHI_GAN` | 3.281, 3.959 eV | Device 1 | electron affinity at the grade top (x = 0.4) and in GaN, as Sentaurus uses them |
| `device1.py` `V_OFF` (factor 3.41/3.16) | −1.260 V | Device 1 deck (recheck, 29 Oct) | grade polarization in TCAD, 3.41 µC/cm², against 3.16 from the paper's Eq. (3) |
| `device1.py` `N_ACC` | 1.13×10¹³ cm⁻² | Device 1 n2 | access sheet density, cut at y = 3.5 µm (Hall 1.1×10¹³ [R11]) |

Device 1's low-field mobility in the model is the Hall value, 910 cm²/V·s [R11], not a TCAD number; the TCAD mobility was calibrated to it (888 cm²/V·s).

## Final check before submission

Copy each folder to a new folder next to the originals on the server (for example `.../hemt/final_dev2`), never into the original project folders. Run one job at a time, then run the folder's extraction script and compare with its `expected_output.txt`.

| Folder | Runs | Wall time on our server |
| --- | --- | --- |
| `device2/` | mesh, n5, n8, n7 | about 4 h |
| `device1/` | mesh, n25, n28; n16/n18/n19 rebuilt with the n28 physics | about 5.5 h |
| `structA/` | mesh, n4, n5 (equilibrium), `svisual -b cut_sA.tcl` | minutes |
| `lg_study/` | set in Stage 4 | – |

## Stages

1. Device 2 final deck: done, 6 Dec.
2. Device 1 final deck: done, 9 Dec (option B physics, run n28; the 6.415 eV runs n17–n20 superseded).
3. Structure A final deck: done, 8 Dec (run n5, buffer relaxed; n_s −1.8 % against n4).
4. Gate-length set as one parametric deck.
5. Full rerun of every folder before submission.
