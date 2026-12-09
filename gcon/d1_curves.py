"""
d1_curves.py - Device 1 (graded PolFET of [11]) curves for the GCON paper: our fit of Nazir et al.'s model (params_device1.json,
fit.py) and ASM-HEMT with (a) the physical card (asm/asm_device1.json: U0 = Hall 910 cm^2/Vs [R11], TBAR from TCAD n16) and
(b) the best-effort card (asm/asm_device1_free.json: U0, U0ACC and TBAR also free).
Run from the repo root:  python3 gcon/d1_curves.py  -> gcon/data/d1_transfer.csv, gcon/data/d1_output.csv
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path[:0] = [ROOT, os.path.join(ROOT, "asm")]
import fit
from asm_dc import ids

pg = list(json.load(open("params_device1.json"))["fitted [CALIBRATE]"].values())
a1 = json.load(open("asm/asm_device1.json")); A1 = dict(a1["fixed"], **a1["fitted [CALIBRATE]"])
a2 = json.load(open("asm/asm_device1_free.json")); A2 = dict(a1["fixed"], **a2["fitted"])
for A in (A1, A2):
    A["mexpaccd"], A["rdc"], A["u0accd"] = A["mexpaccs"], A["rsc"], A["u0accs"]
f_g = lambda v, vd: fit.model_id(pg, v, vd)
f_1 = lambda v, vd: ids(v, vd, A1) * 1e3
f_2 = lambda v, vd: ids(v, vd, A2) * 1e3
v = np.round(np.arange(-2.0, 3.0001, 0.02), 3)
with open("gcon/data/d1_transfer.csv", "w") as f:
    f.write("# Device 1, V_DS = 10 V; I_D mA, g_m mS (central difference +-10 mV)\nVGS,ID_graded,GM_graded,ID_asm,GM_asm,ID_asmfree,GM_asmfree\n")
    for x in v:
        row = [x]
        for g in (f_g, f_1, f_2):
            row += [g(x, 10), (g(x + .01, 10) - g(x - .01, 10)) / .02]
        f.write(",".join("%.6g" % y for y in row) + "\n")
vd = np.round(np.arange(0, 10.0001, 0.1), 2)
with open("gcon/data/d1_output.csv", "w") as f:
    f.write("# Device 1 output curves, I_D mA\nVGS,VDS,ID_graded,ID_asm,ID_asmfree\n")
    for g in np.arange(-1.0, 3.0001, 0.5):
        for x in vd:
            f.write("%.2f,%.2f,%.6g,%.6g,%.6g\n" % (g, x, f_g(g, x), f_1(g, x) if x > 0 else 0, f_2(g, x) if x > 0 else 0))
print("rms graded", ["%.3f" % r for r in fit.rms(pg)])
