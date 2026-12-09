"""
fit_asm_d2.py - ASM-HEMT 101.0.0 (asm_dc.py, checked against Spectre asm_gan to <= 1e-3) fitted to Device 2 of
Nazir et al., IEEE TED 72(9), 2025: Fig. 6(b) I_D and G_M at V_DS = 5 V [P], the same points, weights and rms
definitions as our fit of Nazir's model (fit2.py / fit2_dibl.py). Fig. 7(b) is checked, not fitted, as there.
Run inside the repo:  GAN_DEVICE=2 python3 fit_asm_d2.py      -> asm_device2.json

Fixed inputs, each with its source:
  L = 50 nm, W = 2 x 37.5 um, L_SG = L_GD = 0.6 um           [P, Sec. III, Fig. 5(b)]
  epsilon = 9.5 eps0, TBAR = 14.55 nm                        [ASSUME eps_r as our model; TBAR from TCAD n8 C_g''/q slope]
  NS0ACCS = NS0ACCD = 3.6e16 m^-2, U0ACCS = U0ACCD = 0.138    [TCAD n8, V_GS = 0, access cuts]
  U0 = 0.138 m^2/Vs                                          [TCAD n8, MU_LF: the same input as our Nazir-model fit]
Bounds keep the fitted values physical: VSAT, VSATACCS 0.5-2.5e5 m/s (GaN); RSC >= 2e-5 Ohm m (0.02 Ohm mm).
  ETA0 = 0.1089, VDSCALE = 5 V                               [TCAD n6 -> n7 threshold shift -0.38 V mapped onto
                                                                ASM's Voff,DIBL between V_DS = 0.05 and 5 V]
  SHMOD = TRAPMOD = GATEMOD = 0; CDSCD, UA, UB, LAMBDA, K0ACC at defaults (0 / 1e-3)
Fitted [CALIBRATE]: VOFF, VSAT, THESAT, NFACTOR, DELTA, VSATACCS, MEXPACCS, RSC = RDC.
"""
import json
import os
import sys
import time
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from asm_dc import ids

DATA = os.environ.get("PAPER_DATA", os.path.join(HERE, "..", "paper_data"))
VDS6, W_MM = 5.0, 0.075
W_ID, W_GM = 1.0, 2.0                                     # per mA and per mS, as fit2.py


def load(name):
    return np.loadtxt(os.path.join(DATA, f"{name}.csv"), delimiter=",", skiprows=3)


id6 = load("fig6b_measured_ID"); id6 = id6[id6[:, 0] > -1.5]
gm6 = load("fig6b_measured_gm"); gm6 = gm6[gm6[:, 0] > -1.5]; gm6[:, 1] *= W_MM
out7 = load("fig7b_measured"); out7 = out7[out7[:, 2] > 0]

VDSX = lambda v: np.sqrt(v * v + 0.01) - 0.1
FAC = lambda v: VDSX(v) * 5.0 / np.sqrt(VDSX(v) ** 2 + 25.0)
ETA0 = 0.38 / (FAC(5.0) - FAC(0.05))                     # [TCAD], = 0.1089

FIXED = dict(l=50e-9, w=37.5e-6, nf=2, lsg=0.6e-6, ldg=0.6e-6, tbar=14.55e-9, epsilon=9.5 * 8.8541878128e-12,
             ns0accs=3.6e16, ns0accd=3.6e16, u0accs=0.138, u0accd=0.138, u0=0.138, eta0=ETA0, vdscale=5.0, rdsmod=1)
FREE = [  # name, start, lower, upper, scale, unit
    ("voff", -1.2, -3.0, 0.0, 0.3, "V"),
    ("vsat", 1.5e5, 5e4, 2.5e5, 5e4, "m/s"),
    ("thesat", 1.0, 1.0, 50.0, 2.0, "1/V"),
    ("nfactor", 0.5, 0.0, 5.0, 0.3, "-"),
    ("delta", 2.0, 2.0, 10.0, 1.0, "-"),
    ("vsataccs", 1.5e5, 5e4, 2.5e5, 5e4, "m/s"),
    ("mexpaccs", 2.0, 0.5, 10.0, 1.0, "-"),
    ("rsc", 1e-4, 2e-5, 1e-3, 1e-4, "Ohm m"),
]
NAMES = [f[0] for f in FREE]


def card(p):
    c = dict(FIXED, **dict(zip(NAMES, p)))
    c["mexpaccd"], c["vsataccs"], c["rdc"] = c["mexpaccs"], c["vsataccs"], c["rsc"]
    return c


def mid(c, vg, vd):
    return ids(vg, vd, c) * 1e3


def mgm(c, vg, vd=VDS6, h=0.01):
    return (mid(c, vg + h, vd) - mid(c, vg - h, vd)) / (2 * h)


def residuals(p):
    c = card(p)
    r6 = [mid(c, v, VDS6) - i for v, i in id6]
    rg = [mgm(c, v) - g for v, g in gm6]
    return np.r_[W_ID * np.array(r6), W_GM * np.array(rg)]


def rms(p):
    r = residuals(p); n = len(id6)
    return np.sqrt(np.mean((r[:n] / W_ID) ** 2)), np.sqrt(np.mean((r[n:] / W_GM) ** 2))


def rms_out(p, col):
    c = card(p)
    return np.sqrt(np.mean([(mid(c, row[col], row[2]) - row[3]) ** 2 for row in out7]))


if __name__ == "__main__":
    p0 = [f[1] for f in FREE]
    print(f"{len(id6)} I_D and {len(gm6)} G_M points of Fig. 6(b); ETA0 = {ETA0:.4f} [TCAD]")
    print("start: rms I_D %.3f mA, G_M %.3f mS" % rms(p0))
    best = None
    t0 = time.time()
    for vstart in (-1.6, -1.2, -0.8):                    # a few starts on VOFF, keep the best
        q0 = list(p0); q0[0] = vstart
        s = least_squares(residuals, q0, bounds=([f[2] for f in FREE], [f[3] for f in FREE]),
                          x_scale=[f[4] for f in FREE], max_nfev=400)
        if best is None or s.cost < best.cost:
            best = s
    ri, rg = rms(best.x)
    o0, o1 = rms_out(best.x, 0), rms_out(best.x, 1)
    print(f"fitted ({time.time() - t0:.0f} s): rms I_D {ri:.3f} mA, G_M {rg:.3f} mS; "
          f"Fig. 7(b) check {o0:.2f} mA (assumed labels) / {o1:.2f} mA (labels from Fig. 6(b))")
    for (n, *_), v in zip(FREE, best.x):
        print(f"  {n:9s} {v:.5g}")
    json.dump({"source": "fit_asm_d2.py: ASM-HEMT 101.0.0 (Python, checked vs Spectre asm_gan) fitted to Fig. 6(b)",
               "fixed": {k: v for k, v in FIXED.items()}, "fitted [CALIBRATE]": dict(zip(NAMES, map(float, best.x))),
               "rms": {"fig6b_ID_mA": float(ri), "fig6b_gM_mS": float(rg), "fig7b_ID_mA_assumed_labels": float(o0),
                       "fig7b_ID_mA_labels_from_fig6b": float(o1)}},
              open(os.path.join(HERE, "asm_device2.json"), "w"), indent=2)
    print("saved asm_device2.json")
