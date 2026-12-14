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

## v7 (11 Dec 2026): g_m3 compared like for like
The measured G_M3 of Fig. 6(c) [P] is a central difference of the measured G_M2 over ±0.22 V (rms 0.054 S/mm/V²;
exact derivative 0.370), like the paper's model curve (±0.23 V, printed-paper item 14). Model g_m3 is now processed
the same way everywhere. Run from the repo root (D7 gate capacitance):
```
export GAN_DEVICE=2 GAN_CG=dt
python3 gcon/fit_deriv.py        # data/deriv_fits.json   (refit target: processed g_m3; supersedes 9 Dec)
python3 gcon/gcon_curves.py      # data/transfer_models.csv, adds GM3p_ours, GM3p_asm
python3 gcon/deriv_curves.py     # data/deriv_models.csv, GM3 columns processed
python3 gcon/gm3_table.py        # data/gm3_table.json: Table III g_m2 / g_m3 rows and the ±H sensitivity
python3 gcon/plot_gcon.py        # fig4_linearity.png g_m3 panel processed
node gcon/build_paper.js gcon GCON2027_draft_v7.docx
```
| Device 2, % of measured peak | g_m2 | g_m3 processed | g_m3 exact |
|---|---|---|---|
| published [P] | 8.0 | 12.6 | – |
| graded, D7, DC fit | 13.4 | 24.4 | 78.1 |
| ASM one-step | 10.7 | 19.3 | 54.7 |
| ASM two-step | 12.6 | 22.7 | 71.3 |
| graded, derivative refit | 13.3 | 24.3 | 77.1 |
| ASM, derivative refit | 10.5 | 19.0 | 52.7 |

The refit no longer moves either model, so `fig5_derivfit.png` is not in the paper (one sentence instead); the
Device 1 figure is now Fig. 5. Processed g_m3 vs H = 0.18 ... 0.26 V: graded 33.8 ... 18.7 %, ASM 25.1 ... 17.1 %.

## v8 (11 Dec 2026): robustness of the conclusions
The measured curves are vector-extracted (exact plotted positions), so the test is the fit choices: G_M weight 1 / 2 / 4
per mS, bounds the fits hit opened, starts x0.7 / x1.4. `robust_d2.py` -> data/robust_d2.json, `robust_d1.py` -> data/robust_d1.json.
- Device 2: graded I_D 0.15-0.20 mA, G_M 0.94 mS, g_m3 (processed) 24.4-24.5 % in all; ASM 19.3-19.5 % within its physical
  bounds (at vsat, vsataccs, rsc); opened to unphysical 5e5 m/s / 2e-6 Ohm m: 0.111 mA, 0.501 mS, 14.5 %. Ranking
  published 12.6 < ASM < graded holds in every variant.
- Device 1: graded at no bound, g_m peak 0.22-0.24 V, GVS80 2.62-2.79 V (measured 0.30 V, 2.89 V); ASM peak 0.80-1.34 V,
  errors 2.6-4.5x graded. Paper's "three to four times" corrected to "2.8 to 3.9 times" (output curves 2.8x in the paper fit).

## v9 (12 Dec 2026): freeze check
`freeze_check.py` recomputes 46 numbers of Tables I, III, IV and the charge section from the committed cards and data, with
each fit's own rms definition (D2 2-step rms stored in its json; D1 in its own process), and compares them with the printed
values -> data/freeze_check.json. All data generators (gcon_curves, charge_curves, deriv_curves, gm3_table, d1_curves) were
rerun from a fresh clone of main 317b432 and reproduce the committed files byte for byte. Corrected in v9 (v8 value -> v9):
- ASM-HEMT 1-step GVS80, Table III and Sec. V: 1.37 -> 1.38 V (stale from an earlier run)
- ON-state charge at 0 V, both ASM cards: "24 %" -> "24-26 %" (1-step 25.8 %, 2-step 23.7 %)
- subthreshold slope: "about 1.4 (135 against 94 mV/dec)" -> "about 1.5 (135 against 88 mV/dec between -1.3 and -1.1 V)";
  94 was TCAD at -1.0 ... -0.9 V, a different interval from the ASM value
- Spectre agreement, abstract: "within 0.05 %" -> "within 0.1 %" (default card with access R: 1e-3; D1 card 5.3e-4);
  Sec. III now also cites the Device 1 card (6e-4 at 240 points, knees).

## v10 (12 Dec 2026): audit of the text-only numbers
- Unbounded ASM-HEMT sentence reproduced by `asm/fit_asm_d2_unbounded.py` (-> asm/asm_device2_unbounded.json): with U0 <= 3000
  cm^2/Vs, VSAT <= 6e5 m/s, RSC >= 0.002 Ohm mm it gives 0.075 mA / 0.421 mS, U0 and VSAT at those limits; with wider limits
  it goes further (5000 cm^2/Vs, 1e6 m/s, 0.073 mA / 0.329 mS). Text now says the parameters run to whatever limits are set.
- Measured g_m2 is a plain derivative of measured g_m (rms 0.053 S/mm/V flat for +-0.01 ... +-0.11 V, the 0.1 V data step),
  not smoothed like g_m3; the published model g_m2 is a +-0.05 V difference. If the models' g_m2 is taken over +-0.1 V,
  g_m2 errors 13.4 -> 11.1 % and 10.7 -> 9.6 %, g_m3 24.4 -> 21.0 % and 19.3 -> 17.8 %: one sentence added to Sec. VI.
- Measured g_m2 peak 0.88 S/mm/V (text said "about 0.85"); models 1.19 / 1.01. beta: "ends at its bound, and widening it
  changes no result" (robust_d2.py). Acknowledgment now names the sections and level of AI use (IEEE requirement).
- Checked and unchanged: 872 / 0.88e5 / 631 / 0.75e5; V_OFF -0.629 -> -1.009 V; turn-on -1.464 vs -1.457 V; free fit
  3.32e12; D1 free TBAR 15.6 nm; Table II two-step values; 2500 / 1380 = 1.8.

## v11 (12 Dec 2026): the graded model in Spectre
Sec. III, the abstract (trimmed from 292 to under 250 words, same claims) and the conclusion now state that the graded-channel model also runs in Cadence Spectre as Verilog-A
(`va/graded_hemt.va`, `cgform=1`): `va_cg.py check` on the fitted Device 2 card (va/dc_device2_cg.raw), rerun 12 Dec,
transfer at 5 V 1e-5 %, at 0.05 V 0.013 %, output curves 0.076 % (knees only); PASS by Step 10a.

## v12 (14 Dec 2026): language and structure rewrite
- New title: "Assessment of the ASM-HEMT Compact Model for Polarization-Graded GaN HEMTs: Gate Charge, Extraction, and Linearity".
- Text rewritten in IEEE Transactions style (abstract 247 words, organization paragraph, Sec. III-C on Spectre verification,
  V_tv and V_g0 defined under Eq. (2), Eq. (2) written with a square root). No result changed.
- IEEE ordering fixed: references and tables now numbered in order of first citation (corrections table is now Table II;
  ASM parameters III; Device 2 errors IV; Device 1 errors V). build_paper.js numbers citations itself ([@key]).
- Four references added and checked: Khandelwal TED 2019 (ASM GaN Part 1), Radhakrishna TED 2019 (MVSG), Jazaeri TED 2019
  (EPFL), Papamichail APL 2023 (graded-channel linearity); Spectre cited as software.
- Number check: the set of numbers in the body text of v12 equals that of v11 (pandoc + regex, references excluded).
  Wording change with a number: "lowers the errors by a third" -> "by about 30 %" (Table V: errors fall to 71 %).
