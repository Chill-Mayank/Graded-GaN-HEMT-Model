"""
gm3_table.py - Table III derivative rows of the GCON paper (Device 2, V_DS = 5 V, fitted window -1.5 ... +1.0 V).
Errors are rms as % of the measured peak of Fig. 6(c) [P]; g_m3 is processed like the published data (gm3proc.py, +-0.22 V).
The published model curves of Fig. 6(c) [P] are scored as printed (they are already processed, printed-paper item 14).
Run from the repo root:  GAN_DEVICE=2 GAN_CG=dt python3 gcon/gm3_table.py  -> gcon/data/gm3_table.json
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "asm"), os.path.join(ROOT, "gcon")]; os.chdir(ROOT)
import fit2_dibl as N
import fit_asm_d2 as A
import gm3proc as P
from asm_dc import ids

L = lambda n: np.loadtxt(f"paper_data/{n}.csv", delimiter=",", skiprows=3)
G2, G3, S2, S3 = P.load_measured(L)


def line(n):
    a = L(n); o = np.argsort(a[:, 0]); v, i = np.unique(a[o, 0], return_index=True)
    return v, a[o, 1][i]


v2, p2 = line("fig6c_paper_model_GM2"); v3, p3 = line("fig6c_paper_model_GM3")
rows = {"published [P]": dict(gm2_pct=100 * np.sqrt(np.mean((np.interp(G2[:, 0], v2, p2) - G2[:, 1]) ** 2)) / S2,
                               gm3_processed_pct=100 * np.sqrt(np.mean((np.interp(G3[:, 0], v3, p3) - G3[:, 1]) ** 2)) / S3)}
tw = N.twin(list(json.load(open(N.PARAMS))["fitted [CALIBRATE]"].values()))
c1 = A.card(list(json.load(open("asm/asm_device2.json"))["fitted [CALIBRATE]"].values()))
j = json.load(open("asm/asm_device2_2step.json"))
c2 = dict(j["fixed"], **j["step1 [CALIBRATE to TCAD]"], **j["step2 [CALIBRATE to P]"])
d = json.load(open("gcon/data/deriv_fits.json"))
twd = N.twin(list(d["graded"]["params"].values())); cad = A.card(list(d["asm"]["params"].values()))
for lab, f in (("graded (DC fit, %s)" % os.path.basename(N.PARAMS), lambda x: tw.id_ext(x, 5.0)),
               ("ASM one-step", lambda x: ids(x, 5.0, c1)), ("ASM two-step", lambda x: ids(x, 5.0, c2)),
               ("graded, derivative refit", lambda x: twd.id_ext(x, 5.0)), ("ASM, derivative refit", lambda x: ids(x, 5.0, cad))):
    e2, e3p, e3 = P.score_grid(f, L)
    rows[lab] = dict(gm2_pct=e2, gm3_processed_pct=e3p, gm3_exact_pct=e3)
sens = {}
for h in (0.18, 0.20, 0.22, 0.24, 0.26):
    sens[f"{h:.2f}"] = {k: round(P.score_grid(f, L, h=h)[1], 1) for k, f in
                        (("graded", lambda x: tw.id_ext(x, 5.0)), ("ASM one-step", lambda x: ids(x, 5.0, c1)))}
for k, r in rows.items():
    print(f"{k:42s}", "  ".join(f"{n} {v:5.1f}" for n, v in r.items()))
print("processed g_m3 vs H:", sens)
json.dump(dict(H_proc_V=P.H_PROC, rows=rows, gm3_processed_vs_H=sens), open("gcon/data/gm3_table.json", "w"), indent=2)
print("saved gcon/data/gm3_table.json")
