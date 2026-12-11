"""
fit_deriv.py - can either model reproduce the measured linearity derivatives? Both models are refitted with the measured
g_m2 and g_m3 of Fig. 6(c) [P] added to the objective (V_DS = 5 V, V_GS -1.5 ... +1.0 V), on top of the Fig. 6(b) I_D and
G_M points of the DC fits. Free parameters, bounds and fixed TCAD inputs as in the DC fits (fit2_dibl.py, asm/fit_asm_d2.py).
Residual weights: I_D 1/mA and G_M 2/mS as before; g_m2 and g_m3 each scaled to the measured peak and weighted so that
they count as much as I_D and G_M together.
11 Dec 2026: the g_m3 target is the model's g_m3 processed like the published data (central difference of g_m2 over
+-0.22 V, gcon/gm3proc.py). The 9 Dec version fitted the exact third derivative to the smoothed data; its result is
superseded. Reported scores use gm3proc.score_grid (5 mV grid), the same as every other GCON number.
Run from the repo root: GAN_DEVICE=2 python3 gcon/fit_deriv.py   -> gcon/data/deriv_fits.json
"""
import json, os, sys, time
import numpy as np
from scipy.optimize import least_squares
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "asm"))
import fit2 as F
import fit2_dibl as N
import fit_asm_d2 as A
sys.path.insert(0, os.path.join(ROOT, "gcon"))
import gm3proc as P

L = lambda n: np.loadtxt(f"paper_data/{n}.csv", delimiter=",", skiprows=3)
G2, G3, S2, S3 = P.load_measured(L)
W_MM = 0.075
WD = 3.0                                   # weight of each derivative set relative to its peak


def extra(f):
    """f(v) -> I_D [A]; residuals of g_m2 and processed g_m3 against Fig. 6(c) [P], scaled to the measured peaks."""
    fm = lambda v: f(v) / W_MM
    r2 = [(P.gm2_point(fm, v) - g) / S2 for v, g in G2]
    r3 = [(P.gm3p_point(fm, v) - g) / S3 for v, g in G3]
    return WD * np.r_[r2, r3]


def score(f):
    """(g_m2 %, processed g_m3 %, exact g_m3 %) of the measured peaks."""
    return P.score_grid(f, L, W_MM)


out = {}
t0 = time.time()
# graded-channel model (our implementation), six free parameters
pn0 = list(json.load(open(N.PARAMS))["fitted [CALIBRATE]"].values())
fn = lambda p: (lambda v: N.twin(p).id_ext(v, 5.0))
resn = lambda p: np.r_[N.residuals(p), extra(fn(p))]
sn = least_squares(resn, pn0, bounds=([f[2] for f in F.FREE], [f[3] for f in F.FREE]), x_scale=[f[4] for f in F.FREE], max_nfev=200)
out["graded"] = dict(params=dict(zip(F.NAMES, map(float, sn.x))), rms_ID_mA=float(N.rms(sn.x)[0]), rms_GM_mS=float(N.rms(sn.x)[1]),
                     scores_after=score(fn(sn.x)), scores_before=score(fn(pn0)))
print("graded:", {k: v for k, v in out["graded"].items() if k != "params"}, f"({time.time() - t0:.0f} s)")
# ASM-HEMT, eight free parameters
pa0 = list(json.load(open("asm/asm_device2.json"))["fitted [CALIBRATE]"].values())
fa = lambda p: (lambda v, c=A.card(p): A.ids(v, 5.0, c))
resa = lambda p: np.r_[A.residuals(p), extra(fa(p))]
sa = least_squares(resa, pa0, bounds=([f[2] for f in A.FREE], [f[3] for f in A.FREE]), x_scale=[f[4] for f in A.FREE], max_nfev=300)
out["asm"] = dict(params=dict(zip(A.NAMES, map(float, sa.x))), rms_ID_mA=float(A.rms(sa.x)[0]), rms_GM_mS=float(A.rms(sa.x)[1]),
                  scores_after=score(fa(sa.x)), scores_before=score(fa(pa0)))
print("asm:", {k: v for k, v in out["asm"].items() if k != "params"}, f"({time.time() - t0:.0f} s)")
for k in ("graded", "asm"):
    print(k, {n: round(v, 4) for n, v in out[k]["params"].items()})
out["scores_order"] = ["gm2_pct", "gm3_processed_pct", "gm3_exact_pct"]
out["H_proc_V"] = P.H_PROC
json.dump(out, open("gcon/data/deriv_fits.json", "w"), indent=2)
print("saved gcon/data/deriv_fits.json")
