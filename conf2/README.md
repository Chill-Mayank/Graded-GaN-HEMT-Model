# Second conference paper: implementation, RF verification, TCAD inputs

Draft started 13 Dec 2026. Distinct from the GCON paper (`gcon/`), which it cites as [2]: GCON claims the ASM-HEMT
comparison, the corrected C_g'' (D7), the g_m3 processing and the printed-equation corrections; this paper claims the
Verilog-A implementation and its Spectre verification, the closed-form charge failure, the source-drain asymmetry of the
terminal charges, the TCAD-derived DIBL and strain reference, the TCAD forward-gate-current check, the RF and large-signal
comparison with the measured data of [1], and (pending) the gate-length study.

```
python3 conf2/plot_conf2.py                      # fig1 ... fig5 png and data/numbers.json (each device in its own process)
node conf2/build_conf2.js conf2 conf2_draft.docx # the paper (IEEE two-column, US Letter)
```

| Figure | Content | Source |
|---|---|---|
| fig1_charge | closed form vs numerical charge; g_m notch, same fitted parameters | gate.py, current.py (CHARGE switch), params_device1.json |
| fig2_caps | C_gs, C_gd vs V_DS; ratio limit 1/(2a-1) | terminal_charges.py, capacitances.py |
| fig3_sparams | Device 2 S-parameters, corrected C_g'' | rf_twin.py, params_device2_cg.json, rf_device2_cg.json (fig9.py, GAN_CG=dt) |
| fig4_ss_d1 | Device 1 H21, U; f_T, f_MAX | rf_twin.py, fig11.py values (R_G 17.5 ohm, C_GD,Fr 16.7 fF) |
| fig5_ls_d1 | Device 1 large signal, Spectre HB | va/hb_device1.raw, va/hb2_device1.raw (fig10.py readers) |

Checks made while writing (13 Dec 2026):
- Eq. (14) root not real below V_GS = -0.482 V (Device 1, V_OFF -1.26 V, C_g''/q 2.63e12) and -0.062 V (Device 2, printed
  C_g''); gate.py defaults are the Fig. 4 structure (V_OFF -3 V) and must not be used for this check.
- The g_m notch is reproduced with committed code and the same fitted parameters (16.1 mS at -0.405 V; numerical 39.0,
  measured 38.2); it replaces docs/data/closed_vs_numeric.npz (sandbox, Nov 2026, no generator in the repo) as the source.
- fig9.py rerun with GAN_CG=dt reproduces rf_device2_cg.json to the 4th digit (optimizer tolerance); the committed file is kept.
- DIBL-off with the same parameters is not a clean comparison (the shift acts on the intrinsic V_DS); the text cites the
  committed refit without DIBL (3.78 mA, printed C_g'') instead.
- McAndrew 2006 verified (IEEE TED 53(9) 2202-2206, doi 10.1109/TED.2006.881005); add to REFERENCES.md.

## Section V, gate-length scaling (14 Dec 2026)

`GAN_DEVICE=2 GAN_CG=dt python3 conf2/lg_study.py <dir>` with <dir>/lg{50,100,200}/IdVg_n{8,7}_des.plt
(TCAD record: tcad_final/device2_lg/README.md). Writes conf2/data/lg_study.json and conf2/fig6_lg.png.
Two model variants, all 50-nm parameters kept: "only L", and V_OFF + sigma from the ELR thresholds at each length.
Result (5 V, rms % of TCAD max): only L 2.9 / 4.3 / 6.7; ELR input 2.9 / 10.4 / 17.9.
ELR threshold shift (0.05 -> 5 V): -0.38 / -0.06 / +0.14 V; at 1 mA/mm: -0.61 / -0.29 / -0.14 V [TCAD].
Decision (14 Dec, option A): report both; no constant-current sigma variant (would be chosen after seeing the data).
