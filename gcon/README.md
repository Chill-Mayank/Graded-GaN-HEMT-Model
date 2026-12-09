# GCON 2027 paper (submission 15 Dec 2026; to the guide 13 Dec)

ASM-HEMT versus Nazir et al.'s graded-channel model on Device 2. Run from the repo root (Mac .venv):
```
GAN_DEVICE=2 python3 gcon/gcon_curves.py      # model curves -> gcon/data/
python3 gcon/plot_gcon.py                    # gcon/fig1_transfer.png, fig2_output.png, fig3_linearity.png
node gcon/build_paper.js gcon                # gcon/GCON2027_draft.docx with the figures embedded
```
Without the folder argument, `build_paper.js` writes boxed figure placeholders. All numbers in the text come from
asm/asm_device2.json, params_device2_dibl.json, tcad_final/device2 and paper_data/ (rms definitions as fit2.py).
To check before submission: author order and e-mails; reference details of [5], [6], [9] against the originals.

## v3 (8 Dec 2026): four upgrades
| Script | Output | What |
|---|---|---|
| `charge_curves.py` | `data/charge_models.csv` | Device 2 n_s at V_DS = 0.05 V: graded model and both ASM cards, vs TCAD n8 (`data/dev2_n8_ns_all19.csv`) |
| `../asm/fit_asm_d2_2step.py` | `../asm/asm_device2_2step.json` | industry two-step: step 1 to TCAD at 0.05 V, step 2 to measured 5 V |
| `fit_deriv.py`, `deriv_curves.py` | `data/deriv_fits.json`, `data/deriv_models.csv` | refit with g_m2, g_m3 in the objective |
| `../asm/fit_asm_d1.py` | `../asm/asm_device1.json` | Device 1 ASM fit, U0 = Hall 910, TBAR 16.1 nm from TCAD n16 |
| (inline run, 8 Dec) | `../asm/asm_device1_free.json` | Device 1 ASM, U0, U0ACCS, TBAR also free (best effort) |
| `d1_curves.py` | `data/d1_transfer.csv`, `data/d1_output.csv` | Device 1 curves: graded (params_device1.json) and both ASM cards |
| `plot_gcon.py` | `fig1 ... fig6 png` | numbered as in the paper |
| `build_paper.js` | `GCON2027_draft_v3.docx` | `node gcon/build_paper.js gcon GCON2027_draft_v3.docx` |
