# Device 1: final TCAD deck

Long-channel PolFET of Nazir et al., IEEE TED 72(9), 2025, Fig. 5(a) (device of ref. [11]). Sentaurus T-2022.03-SP2, terminal flow. Written 6 Dec 2026.

The gate work function is 6.415 eV in every run [CALIBRATE, decided 29 Oct]. The 10 V runs that produced the thesis's Device 1 TCAD curves (n13–n15, 15 Oct) used 6.2 eV, and their curves were shifted by +0.215 V [CALC]. The final runs repeat them with that single change, so the shift becomes a simulated result:

| Final run | = earlier run with one change | Bias | Gives |
| --- | --- | --- | --- |
| n20 | n13's physics, all contacts at 0 V | equilibrium | `N_ACC`, `CHI_TOP`, `CHI_GAN`, grade polarization; replaces n2 (13 Oct: WF 6.0 eV, contacts Resist 10, before the mobility calibration) |
| n16 | unchanged (ran 4 Nov with 6.415 eV) | V_DS = 0, V_GS −3 → +1 V, isothermal | electrons under the gate vs V_GS (Step 3e check of the charge model) |
| n17 | n13, WF 6.2 → 6.415 eV | V_DS = 10 V, V_GS −1.6 → +3 V, self-heating | Fig. 6(a) TCAD check: turn-on, I_D, g_m |
| n18 | n14, WF 6.2 → 6.415 eV | V_GS = 0, V_DS 0 → 10 V, self-heating | Fig. 7(a) TCAD check |
| n19 | n15, WF 6.2 → 6.415 eV | V_GS = 3 V, V_DS 0 → 10 V, self-heating | Fig. 7(a) TCAD check |

Tags: [P] paper · [R11] ref. [11] · [EX] Synopsys GaN example · [CALC] · [ASSUME] · [CALIBRATE] · [DEVIATION] · [NUM]

## Files

| File | Role |
| --- | --- |
| `sde_dvs.cmd` | structure, grade, doping, contacts, field plate, mesh (SDE); unchanged from the server |
| `sdevice_n13.par` | lattice orientation, tunnelling masses, GaN relaxed, mobility scaled to the Hall value, thermal parameters; unchanged |
| `Molefraction.txt` | AlGaN runs from GaN (x = 0) to AlN (x = 1); same file as Device 2 |
| `n16_full.cmd` | unchanged |
| `n17_full.cmd`, `n18_full.cmd`, `n19_full.cmd` | n13, n14, n15 with the gate WF changed; also the stale comments of the old `common_des.cmd` header replaced |
| `n20_full.cmd` | equilibrium with n13's physics |
| `run_d1.sh` | mesh and runs; `par` runs n17–n19 side by side; `check` prints start/end time and the model lines |
| `d1_extract.py` | the Device 1 model inputs and TCAD checks; `old` reads n2 and n13–n16 instead |
| `before_final_runs.txt` | `d1_extract.py ... old` on the original runs, with n13 shifted +0.215 V: the prediction n17 must confirm |
| `MD5SUMS` | checksums of the four unchanged files, to compare with `GaN_Long_Channel` |

## Structure (sde_dvs.cmd)

| Item | Value | Source |
| --- | --- | --- |
| Substrate | 0.1 µm Oxide stand-in for semi-insulating SiC, SiC κ = 3.7 W/cm·K | [ASSUME]; κ: Ioffe NSM archive, 4H-SiC 3.7 W/(cm·K) at 300 K (REFERENCES.md) |
| GaN | 1.0 µm, semi-insulating | thickness [ASSUME], not given in [R11] or the paper |
| Graded channel | AlₓGa₁₋ₓN, 20 nm, x = 0 → 0.4 at the top, 200 windows of 0.1 nm; no barrier | [P, Fig. 5(a)], [R11]; windows [NUM] |
| Passivation | LPCVD SiNₓ, 150 nm | [R11] |
| L_SG / L_G / L_GD | 0.5 / 0.7 / 3.5 µm | [P, Fig. 5(a)], [R11] |
| Field plate | 0.3 µm long, 0.1 µm thick | length [R11]; thickness [ASSUME] |
| Contacts | S/D metal 0.5 µm long | [ASSUME] |
| Width | 2D, AreaFactor 10³ µm (per mm); W = 150 µm | [P] |

## Physics (n17–n20; n16 is the isothermal subset)

| Setting | Value | Source |
| --- | --- | --- |
| Statistics, polarization | Fermi–Dirac; `Piezoelectric_Polarization(strain)`, GaN relaxed; no polarization sheet at the GaN/substrate face | [P]; `strain` only [DEVIATION] |
| Mobility | Masetti + Caughey–Thomas; electron μ_max × 0.694, giving 888 cm²/V·s against the 910 Hall value | [CALIBRATE to R11] |
| Saturation velocity | MaterialDB defaults (GaN 1.8×10⁷ cm/s) | [EX]; lowering it (n9/n10) was rejected |
| Gate | Schottky, WF 6.415 eV, Resist 10 Ω, nonlocal tunnelling | [CALIBRATE to P, Fig. 6(a) turn-on] |
| Source/drain | Schottky WF 4.3 eV, Resist 400 Ω (0.4 Ω·mm), nonlocal tunnelling | [CALIBRATE] |
| Surface donors | 3.3×10¹³ cm⁻² at 1.2 eV, grade/SiN | [CALIBRATE]: access n_s ≈ Hall 1.1×10¹³ [R11] |
| Traps | acceptors 10¹⁵ cm⁻³ at 0.45 eV in the GaN; DeepLevels acceptors | [EX] [ASSUME] |
| Self-heating | thermodynamic model; bottom thermode R″ = 2.9×10⁻⁴ cm²K/W (R_th ≈ 5 K·mm/W), contacts 2 cm²K/W | [EX] setup; R″ [CALC] |
| Solve | transient ramps (backward Euler) for n17–n19; quasi-stationary for n16 | as run |

## How to run (server)

```bash
cd /home/TESLA/Synopsys1/STDB/hemt/final_dev1
md5sum -c MD5SUMS
nohup sh run_d1.sh par > run_d1.log 2>&1 &
sh run_d1.sh check
python3 d1_extract.py
```

`check` should show today's start dates, Molefraction 1, strain 1, WorkFunction = 6.415 eV 1, sdevice_n13.par 1, relax = 1 1. The server has no h5py, so there `d1_extract.py` skips the n20 numbers; run it on the Mac copy of `n20_Equi_des.tdr` (or in the chat) for those.

## What to expect

From `before_final_runs.txt` [CALC]: if the work function only shifts the gate axis, n17 gives turn-on −0.780 V, I_D 39.7 mA at V_GS = 0 and 191.7 mA at +3 V, g_m 53.8 mS at 2.7 V (measured [P, Fig. 6(a)]: −0.78 V, 39.0 mA, 151.9 mA, 32.5 mS). Differences of about 2 % are possible: the buffer acceptors do not emit on the run's time scale, so their charge depends on the bias path (found 29 Oct). n18/n19 have no earlier 6.415 eV counterpart; n18 should sit near the measured V_GS = 0 curve (n14 at matched drive: 50.2 vs 49.4 mA).

## Open items

- Grade polarization behind `V_OFF = −1.260 V`: the 29 Oct recheck recorded 3.41 µC/cm² (2.13×10¹³ cm⁻²) without its method. From n2, ∫PE_Charge over the grade gives 3.24 µC/cm² and P(top) − P(GaN) from PE_Polarization gives 2.72 µC/cm²; neither reproduces 3.41. The model's V_OFF is also supported independently by the Fig. 6(a) turn-on (Step 4a), but the number's provenance is open.
- n16's "ON slope 3.07×10¹² cm⁻²/V" (Step 3e) does not reproduce with a stated window: the 0 → +1 V secant is 3.26×10¹² and dn_s/dV at 0 V is 2.94×10¹². It is a cross-check only, not a model input.
- TCAD's gate diode conducts at V_GS = 3 V, V_DS < 2 V (0.61 A/mm in n15); the measurement shows no such current.

## 9 Dec 2026: physics correction (option B), final

The gate work function 6.415 eV gave a Schottky barrier of 3.13 eV on Al0.4GaN, which no metal gives (Ni/GaN 1.02 eV,
Ni/Al0.15GaN 1.28-1.31 eV [Qiao et al., JAP 87, 801, 2000; Yu et al.]). Calibration set `../device1_cal` (8-9 Dec):

| Run | Physics | Turn-on | I_D(0) / I_D(+3 V) | g_m(2.7 V) | rms I_D / g_m vs Fig. 6(a) |
|---|---|---|---|---|---|
| n17 | WF 6.415 eV, grade fully strained | -0.780 V | 39.7 / 191.7 mA | 53.8 mS | 16.8 mA / 11.8 mS |
| **n28** | **Ni gate 5.15 eV, grade relax 0.70, surface donors 1.2 eV** | -0.721 V | 35.2 / 158.6 mA | 38.7 mS | **3.5 mA / 4.4 mS** |
| n29 | as n28, donors 1.95 eV (access n_s to Hall) | -0.741 V | 37.8 / 177.4 mA | 36.0 mS | 13.2 mA / 9.95 mS |
| measured [P] | | -0.78 V | 39.0 / 151.9 mA | 32.5 mS | |

**Final Device 1 physics = n28**: `n25_full.cmd` (equilibrium), `n28_full.cmd` (Id-Vg at 10 V), `sdevice_n25.par`
(grade relax 0.70 [CALIBRATE to the equilibrium gate charge of the old deck]). The turn-on lands 59 mV early; accepted, not re-run.
Access n_s is 6.7e12 cm^-2 against Hall 1.1e13 [R11]; tuning the donors to Hall (n29) worsens the transfer curve 3x, so the
Hall value is not taken to describe this device's access region (documented, not forced).
n17-n20 above are superseded; n18/n19 (output curves) and n16 are rebuilt with the n28 physics only for the final check (Stage 5).

Compact model (no refit): V_OFF = -1.26 V is unchanged by construction (the relaxation was set to give the old gate charge);
N_ACC stays 1.13e13 cm^-2, now labelled as the Hall value [R11] rather than TCAD.

## 10 Dec 2026: n30 (gate sweep with the final physics) and the ASM-HEMT barrier thickness

`n30_full.cmd` = n16 with the n28 physics (Ni gate 5.15 eV, `sdevice_n25.par`); n31/n32 = n18/n19 likewise (output curves,
Fig. 7(a) check; running 10 Dec). `run_b.sh` checks the server load before starting.
Charge slope under the gate, IntegrWindow eDensity over the gate (x -1.12..-1.02 um, y 1.1..1.6 um), V_GS 0 -> +1 V, V_DS = 0:
n16 (superseded deck) 3.282e12 cm^-2/V -> **n30 3.781e12 cm^-2/V (+15 %)**; n_s(0 V) 3.17e12 -> 3.15e12 (unchanged, as calibrated).
ASM-HEMT TBAR (eps_r 9.5) 16.0 -> **13.89 nm**; `asm/fit_asm_d1.py` refitted: rms 1.87 mA / 3.48 mS / 2.89 mA (was 1.95 / 3.60 / 2.99).
The graded-channel model's C_g'' = eps/t = 2.63e12 cm^-2/V (sheet at the grade bottom, as in [P]) is unchanged.

## 11 Dec 2026: n31/n32 output curves, gate forward conduction, n33

| I_D (mA) at V_DS | 0.5 | 1 | 2 | 4 | 6 | 10 V | slope 6-10 V | T_max 10 V |
|---|---|---|---|---|---|---|---|---|
| V_GS = 0: measured [P, Fig. 7(a)] | 14.9 | 27.3 | 38.2 | 39.6 | 39.6 | 40.5 | 0.22 mA/V | – |
| n31 (option B) | 10.9 | 20.6 | 30.8 | 34.0 | 35.2 | 36.0 | 0.21 | 328 K |
| V_GS = +3 V: measured [P] | 18.8 | 36.6 | 71.9 | 127.5 | 153.6 | 151.0 | −0.83 | – |
| n32 (option B) | −30.8 | −13.9 | 19.9 | 75.8 | 118.2 | 161.9 | +11.0 | 366 K |

n31: right shape, ~11 % low as in the n28 transfer; the larger shortfall at low V_DS is access resistance (TCAD access n_s
6.7e12 vs Hall 11e12 [R11], documented above). n32: the gate forward-conducts. I_G 199 mA at V_DS = 0, falling to 1.4 mA at
10 V; inner gate voltage 2.99-3.00 V (R_G plays no part); -I_S 152-163 mA nearly flat, I_D = -I_S - I_G. The barrier with the
Ni work function is ~1.87 eV [CALC: 5.15 - chi_top 3.285 eV], below the 3 V forward bias; the measured device passes
I_D = 0.5 mA at V_GS = +3 V, V_DS = 0, so its gate leaks at most a few mA (the blocking mechanism is not given in [R11]).
n28 (I_G 0 up to 2.5 V, 2.2 mA at 3 V, V_DS = 10 V) and n30 (V_GS <= 1 V) are unaffected.

`n33_full.cmd` = n32 with one change: gate eRecVelocity = hRecVelocity = 1e2 cm/s [CALIBRATE] (thermionic default ~1e6-1e7
cm/s). Estimate [CALC]: J ~ q v n_interface ~ 1.6e-19 x 1e2 x 1e19 = 160 A/cm^2 over 0.7 um x 150 um ~ 0.2 mA, below the
measured bound. Work function kept, so electrostatics and the n_s calibration are unchanged. Generated on the server from
n32 by `mk_n33.py` (md5 checked); started 11 Dec 2026 10:36, keyword echoed in the .out.

n33 result: no effect (I_G 199.16 mA at V_GS 3 V, V_DS 0; I_D 161.89 mA at 10 V, identical to n32). The forward gate current
flowed through the nonlocal gate tunnelling model (`eBarrierTunneling "GateNLM"`, from the Synopsys example), which the
thermionic recombination velocity does not control.

`n34_full.cmd` = n33 with one change: `eBarrierTunneling "GateNLM"` removed [CALIBRATE] (source/drain tunnelling, the ohmic
emulation, kept; the NonLocal mesh and the par-file section stay, unused). Started 11 Dec 2026 20:14.
| V_GS = +3 V, I_D (mA) at V_DS | 0 | 0.5 | 1 | 2 | 4 | 6 | 8 V |
|---|---|---|---|---|---|---|---|
| measured [P, Fig. 7(a)] | 0.5 | 18.8 | 36.6 | 71.9 | 127.5 | 153.6 | 152.3 |
| n32 (gate tunnelling on) | −47.3 | −30.8 | −13.9 | 19.9 | 75.8 | 118.2 | 147.0 |
| n34 (off) | −2.5 | 12.2 | 26.5 | 52.4 | 95.7 | 127.8 | 149.9 |
| n34 I_G | 12.4 | 10.9 | 9.4 | 6.7 | 2.2 | 0.08 | 0.00 |
Gate current down 16x (199 -> 12.4 mA at V_DS = 0; zero above 6 V). The remaining shortfall below ~6 V (-35 % at 0.5 V,
-17 % at 6 V, with I_G added back still about -20 %) is the soft knee from the higher access resistance, the same as n31 at
V_GS = 0 (-27 % at 0.5 V): TCAD access n_s 6.7e12 vs Hall 11e12 [R11]. Raising the access charge was tried (n26/n27 donor
levels, n29 Hall donors) and cost the transfer fit (n29 rms 13.2 mA / 9.95 mS vs n28 3.5 / 4.4), so it is documented, not
tuned. n28/n30 unaffected (n28 I_G 0.0 mA for V_GS -1 ... +2.5 V).
n34 near the end of the ramp (22:06, not yet "finished"): I_D 161.7 mA at the last point (~10 V; measured 151.0, +7 %),
slope 6-10 V +9.17 mA/V (measured -0.83; n31 at V_GS 0: 0.21 vs 0.22), T_max 363 K, |I_G| max 12.4 mA (at V_DS = 0).
n31 |I_G| max 0.000 mA: its V_GS = 0 curve is free of gate leakage even with gate tunnelling on. At +3 V the TCAD curve
saturates late (V_DS,sat > 8 V vs ~6 V measured) and shows no droop: the higher access resistance moves the knee out, and
the measured droop (self-heating and/or trapping in the real device) is not reproduced.
Final Fig. 7(a) TCAD check: n31 (V_GS = 0) and n34 (V_GS = +3 V).

### Fig. 7(a) check, final (`fig7a_check.py`, n31/n34 .plt copied to the Mac 11 Dec 22:10; output fig7a_check.png/.json, fig7a_tcad.csv)
n34 finished: I_D(10 V) 162.6 mA (meas 151.0), slope 6-10 V +8.82 mA/V (meas -0.83), T_max 366 K. At V_GS = 0 the TCAD knee sits
where measured (~1.8 V); at +3 V it does not appear before 10 V (measured ~5.5 V). Probable cause [ASSUME, not checked with a
velocity cut]: the access region nears its own saturation current, q n_s v_sat ~ 1.6e-19 x 6.7e12 x 1.5e7 = 16 A/cm = 1.6 A/mm
with the TCAD access n_s, against ~1.1 A/mm drawn at +3 V; with the Hall 11e12 the limit would be ~2.6 A/mm. That is the same
access-charge limitation, in its current-limiting form at high drive.
