"""
deriv_curves.py - g_m, g_m2, g_m3 of both models after the derivative-including refit (gcon/data/deriv_fits.json, fit_deriv.py).
Device 2, V_DS = 5 V. Same grid and np.gradient method as gcon_curves.py.
Run from the repo root:  GAN_DEVICE=2 python3 gcon/deriv_curves.py  -> gcon/data/deriv_models.csv
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "asm")]; os.chdir(ROOT)
import fit2_dibl as N
import fit_asm_d2 as A
sys.path.insert(0, os.path.join(ROOT, "gcon"))
import gm3proc as P
d = json.load(open("gcon/data/deriv_fits.json"))
tn = N.twin(list(d["graded"]["params"].values())); ca = A.card(list(d["asm"]["params"].values()))
W_MM = 0.075
vg = np.round(np.arange(-1.8, 1.3001, 0.005), 4)
cols = []
for f in (lambda v: tn.id_ext(v, 5.0), lambda v: A.ids(v, 5.0, ca)):
    i = np.array([f(v) for v in vg]) / W_MM
    g1, g2, g3, g3p = P.derivs_grid(vg, i)
    cols += [g1, g2, g3p]
with open("gcon/data/deriv_models.csv", "w") as fo:
    fo.write("# Device 2, V_DS = 5 V, after the refit with g_m2 and g_m3 (fit_deriv.py); S/mm, S/mm/V, S/mm/V^2; GM3 processed like Fig. 6(c) [P] (+-0.22 V, gcon/gm3proc.py)\n")
    fo.write("VGS_V,GM_graded,GM2_graded,GM3_graded,GM_asm,GM2_asm,GM3_asm\n")
    for k, v in enumerate(vg):
        fo.write(f"{v:.4f}," + ",".join(f"{c[k]:.6e}" for c in cols) + "\n")
print("wrote gcon/data/deriv_models.csv")
