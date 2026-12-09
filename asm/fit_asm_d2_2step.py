"""
fit_asm_d2_2step.py - ASM-HEMT extraction for Device 2 in the standard two-step flow of the ASM-HEMT manual (Sec. 5.1):
  Step 1, linear region: VOFF, NFACTOR, U0 from I_D-V_GS at V_DS = 0.05 V. The paper gives no low-V_DS data, so our
          calibrated TCAD sweep stands in (run n8, tcad_final/device2; it matches the measured turn-on at 5 V within 7 mV).
  Step 2, saturation: CDSCD (subthreshold slope vs V_DS), VSAT, THESAT, DELTA, VSATACCS, MEXPACCS, RSC = RDC from the measured Fig. 6(b) I_D and G_M at
          V_DS = 5 V [P], with the step-1 values fixed. Same points and weights as fit_asm_d2.py.
Fixed inputs as fit_asm_d2.py (geometry [P]; access n_s and mobility, ETA0, TBAR [TCAD]); U0 is now extracted.
Bounds as fit_asm_d2.py (physical). Run from the repo root: GAN_DEVICE=2 python3 asm/fit_asm_d2_2step.py
-> asm/asm_device2_2step.json
"""
import json, os, sys, time
import numpy as np
from scipy.optimize import least_squares
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault("PAPER_DATA", os.path.join(ROOT, "paper_data"))
import fit_asm_d2 as A
from asm_dc import ids

lin = np.loadtxt(os.path.join(ROOT, "gcon/data/tcad_n8_idvg_0p05V.csv"), delimiter=",", skiprows=2)
lin = lin[(lin[:, 0] >= -1.4) & (lin[:, 0] <= 1.0)][::2]          # 10 mV TCAD grid -> 20 mV
ILIN = lin[:, 1] * A.W_MM                                            # A, whole device
BASE = dict(A.FIXED); BASE.pop("u0", None)
S1 = [("voff", -0.7, -3.0, 0.0, 0.3), ("nfactor", 0.5, 0.0, 5.0, 0.3), ("u0", 0.138, 0.03, 0.25, 0.03)]
S2 = [("cdscd", 1e-3, 0.0, 2.0, 0.1), ("vsat", 1.5e5, 5e4, 2.5e5, 5e4), ("thesat", 5.0, 1.0, 50.0, 2.0), ("delta", 2.0, 2.0, 10.0, 1.0),
      ("vsataccs", 1.5e5, 5e4, 2.5e5, 5e4), ("mexpaccs", 2.0, 0.5, 10.0, 1.0), ("rsc", 1e-4, 2e-5, 1e-3, 1e-4)]
START2 = {n: s for n, s, *_ in S2}


def card(d):
    c = dict(BASE, **d)
    c["mexpaccd"], c["rdc"] = c["mexpaccs"], c["rsc"]
    return c


def res1(p):
    c = card({**START2, **dict(zip([f[0] for f in S1], p))})
    m = np.array([ids(v, 0.05, c) for v in lin[:, 0]])
    sub = ILIN < 0.02 * ILIN.max()
    r_log = np.log10(np.maximum(m[sub], 1e-15)) - np.log10(ILIN[sub])          # decades, subthreshold
    r_lin = (m[~sub] - ILIN[~sub]) / ILIN.max() * 10                             # 10 per full scale, above V_OFF
    return np.r_[r_log, r_lin]


def fit(res, F, x0=None):
    x0 = x0 or [f[1] for f in F]
    return least_squares(res, x0, bounds=([f[2] for f in F], [f[3] for f in F]), x_scale=[f[4] for f in F], max_nfev=400)


if __name__ == "__main__":
    t0 = time.time()
    s1 = fit(res1, S1)
    p1 = dict(zip([f[0] for f in S1], s1.x))
    c1 = card({**START2, **p1})
    m = np.array([ids(v, 0.05, c1) for v in lin[:, 0]])
    on = ILIN > 0.02 * ILIN.max()
    print("step 1 (TCAD, V_DS = 0.05 V):", {k: round(v, 4) for k, v in p1.items()},
          f"rms above V_OFF {np.sqrt(np.mean(((m - ILIN)[on]) ** 2)) * 1e3:.3f} mA, "
          f"subthreshold {np.sqrt(np.mean((np.log10(m[~on]) - np.log10(ILIN[~on])) ** 2)):.2f} dec")

    def res2(p):
        c = card({**p1, **dict(zip([f[0] for f in S2], p))})
        r6 = [ids(v, 5.0, c) * 1e3 - i for v, i in A.id6]
        rg = [(ids(v + 0.01, 5.0, c) - ids(v - 0.01, 5.0, c)) / 0.02 * 1e3 - g for v, g in A.gm6]
        return np.r_[A.W_ID * np.array(r6), A.W_GM * np.array(rg)]
    s2 = fit(res2, S2)
    p2 = dict(zip([f[0] for f in S2], s2.x))
    r = res2(s2.x); n = len(A.id6)
    ri, rg = np.sqrt(np.mean(r[:n] ** 2)), np.sqrt(np.mean((r[n:] / A.W_GM) ** 2))
    c = card({**p1, **p2})
    out = lambda col: np.sqrt(np.mean([(ids(row[col], row[2], c) * 1e3 - row[3]) ** 2 for row in A.out7]))
    print(f"step 2 (measured, V_DS = 5 V): rms I_D {ri:.3f} mA, G_M {rg:.3f} mS; Fig. 7(b) {out(1):.2f} mA; "
          f"({time.time() - t0:.0f} s)")
    for k, v in p2.items():
        print(f"  {k:9s} {v:.5g}")
    json.dump({"source": "fit_asm_d2_2step.py: two-step ASM-HEMT flow, step 1 on TCAD n8 at 0.05 V, step 2 on Fig. 6(b)",
               "fixed": BASE, "step1 [CALIBRATE to TCAD]": p1, "step2 [CALIBRATE to P]": p2,
               "rms": {"fig6b_ID_mA": float(ri), "fig6b_gM_mS": float(rg), "fig7b_ID_mA_labels_from_fig6b": float(out(1))}},
              open(os.path.join(HERE, "asm_device2_2step.json"), "w"), indent=2)
    print("saved asm/asm_device2_2step.json")
