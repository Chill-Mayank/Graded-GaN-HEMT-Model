"""
fit_asm_d1.py - ASM-HEMT 101.0.0 (asm_dc.py) fitted to Device 1 of Nazir et al. (long-channel PolFET of [11]: 20 nm AlGaN
graded x = 0.4 -> 0 directly under the gate, no barrier). Same data, weights and rms as our fit of Nazir's model (fit.py):
Fig. 6(a) I_D and G_M at V_DS = 10 V and Fig. 7(a) output curves [P], all fitted.
Fixed: L = 0.7 um, W = 150 um, L_SG = 0.5 um, L_GD = 3.5 um [P]; U0 = U0ACCS/D = 910 cm^2/Vs [R11, Hall, as fit.py];
NS0ACCS/D = 1.13e13 cm^-2 [TCAD n2]; TBAR = 13.89 nm with eps_r = 9.5 [TCAD n30, final option-B physics (10 Dec 2026):
n_s slope 3.781e12 cm^-2/V, 0 to +1 V; was 16.0 nm from n16 (3.282e12), the superseded WF-6.415 deck];
ETA0 at its default (long channel; Nazir's model has no DIBL here either); SHMOD = 0 (as our model).
Fitted [CALIBRATE]: VOFF, VSAT, THESAT, NFACTOR, DELTA, VSATACCS, MEXPACCS, RSC = RDC (bounds as Device 2).
Run from the repo root: python3 asm/fit_asm_d1.py  -> asm/asm_device1.json
"""
import json, os, sys, time
import numpy as np
from scipy.optimize import least_squares
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from asm_dc import ids

L = lambda n: np.loadtxt(os.path.join(ROOT, "paper_data", f"{n}.csv"), delimiter=",", skiprows=3)
id6 = L("fig6a_measured_ID"); id6 = id6[id6[:, 0] > -1.4]
gm6 = L("fig6a_measured_gm"); gm6 = gm6[(gm6[:, 0] > -1.4) & (gm6[:, 0] < 2.95)]
out7 = L("fig7a_measured"); out7 = out7[out7[:, 1] > 0]
W_ID, W_GM, VDS = 1.0, 2.0, 10.0
EPS = 9.5 * 8.8541878128e-12
FIXED = dict(l=0.7e-6, w=150e-6, nf=1, lsg=0.5e-6, ldg=3.5e-6, epsilon=EPS, tbar=EPS / (1.602176634e-19 * 3.781e16),
             u0=0.091, ns0accs=1.13e17, ns0accd=1.13e17, u0accs=0.091, u0accd=0.091, rdsmod=1)
FREE = [("voff", -1.3, -4.0, 0.0, 0.3), ("vsat", 1.5e5, 5e4, 2.5e5, 5e4), ("thesat", 1.0, 0.05, 50.0, 1.0),
        ("nfactor", 0.5, 0.0, 5.0, 0.3), ("delta", 2.0, 2.0, 10.0, 1.0), ("vsataccs", 1.5e5, 5e4, 2.5e5, 5e4),
        ("mexpaccs", 2.0, 0.5, 10.0, 1.0), ("rsc", 1e-4, 2e-5, 1e-3, 1e-4)]
NAMES = [f[0] for f in FREE]


def card(p):
    c = dict(FIXED, **dict(zip(NAMES, p))); c["mexpaccd"], c["rdc"] = c["mexpaccs"], c["rsc"]; return c


def residuals(p):
    c = card(p)
    r6 = [ids(v, VDS, c) * 1e3 - i for v, i in id6]
    r7 = [ids(v, vd, c) * 1e3 - i for v, vd, i in out7]
    rg = [(ids(v + 0.01, VDS, c) - ids(v - 0.01, VDS, c)) / 0.02 * 1e3 - g for v, g in gm6]
    return np.r_[W_ID * np.array(r6), W_ID * np.array(r7), W_GM * np.array(rg)]


def rms(p):
    r = residuals(p); n6, n7 = len(id6), len(out7)
    return (np.sqrt(np.mean(r[:n6] ** 2)), np.sqrt(np.mean(r[n6:n6 + n7] ** 2)), np.sqrt(np.mean((r[n6 + n7:] / W_GM) ** 2)))


if __name__ == "__main__":
    t0 = time.time(); best = None
    for v0 in (-1.6, -1.2, -0.8):
        x0 = [f[1] for f in FREE]; x0[0] = v0
        s = least_squares(residuals, x0, bounds=([f[2] for f in FREE], [f[3] for f in FREE]), x_scale=[f[4] for f in FREE], max_nfev=400)
        best = s if best is None or s.cost < best.cost else best
    r = rms(best.x)
    print(f"TBAR = {FIXED['tbar'] * 1e9:.2f} nm; fitted ({time.time() - t0:.0f} s): rms Fig. 6(a) I_D {r[0]:.3f} mA, "
          f"Fig. 7(a) {r[1]:.3f} mA, G_M {r[2]:.3f} mS")
    for n, v in zip(NAMES, best.x):
        print(f"  {n:9s} {v:.5g}")
    json.dump({"source": "fit_asm_d1.py", "fixed": FIXED, "fitted [CALIBRATE]": dict(zip(NAMES, map(float, best.x))),
               "rms": {"fig6a_ID_mA": r[0], "fig7a_ID_mA": r[1], "fig6a_gM_mS": r[2]}},
              open(os.path.join(HERE, "asm_device1.json"), "w"), indent=2)
    print("saved asm/asm_device1.json")
