"""
charge_curves.py - gate-region electron sheet density of Device 2 at V_DS = 0.05 V:
our Sentaurus TCAD run n8 [TCAD] vs the charge of our fitted Device 2 model (gate.n_exact with C_g'' = eps/(d + t) [D7]
and V_OFF,n8 from params_device2_cg.json) vs ASM-HEMT's 2DEG charge n_s = (C_g/q)(V_g0 - psi_s), with the one-step
card (asm/asm_device2.json) and the two-step card (asm/asm_device2_2step.json, step 1 fitted to TCAD I_D at 0.05 V).
Run from the repo root:  python3 gcon/charge_curves.py   -> gcon/data/charge_models.csv
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path[:0] = [ROOT, os.path.join(ROOT, "asm")]
import gate
from asm_dc import ids_intrinsic, DEFAULTS, P_Q

J = json.load(open("params_device2_cg.json"))                     # the DC model's own charge [DEVIATION D7, 8 Dec 2026]
VOFF, U = J["dibl [TCAD]"]["v_off_n8"], J["u_cm2_per_V"]           # -0.629 V [CALIBRATE to TCAD n8], eps/(d + t) = 3.50e12
c1 = json.load(open("asm/asm_device2.json")); card1 = dict(DEFAULTS, **c1["fixed"], **c1["fitted [CALIBRATE]"])
c2 = json.load(open("asm/asm_device2_2step.json"))
card2 = dict(DEFAULTS, **c2["fixed"], **c2["step1 [CALIBRATE to TCAD]"], **c2["step2 [CALIBRATE to P]"])


def ns_asm(v, card):
    o = {}; ids_intrinsic(v, 0.05, card, o)
    return card["epsilon"] / card["tbar"] / P_Q * (o["vg0"] - o["psis"]) * 1e-4    # cm^-2


v = np.round(np.arange(-1.4, 0.4001, 0.02), 3)
rows = [(x, float(gate.n_exact(x, VOFF, U)[0]), ns_asm(x, card1), ns_asm(x, card2)) for x in v]
with open("gcon/data/charge_models.csv", "w") as f:
    f.write("# Device 2, V_DS = 0.05 V, sheet density (cm^-2); TCAD points: dev2_n8_ns_all19.csv\nVGS_V,ns_graded,ns_asm_1step,ns_asm_2step\n")
    for r in rows:
        f.write("%.3f,%.5e,%.5e,%.5e\n" % r)
t = np.loadtxt("gcon/data/dev2_n8_ns_all19.csv", delimiter=",", skiprows=3)
for x in (-1.0, -0.6, 0.0, 0.4):
    k = np.argmin(abs(v - x)); j = np.argmin(abs(t[:, 0] - x))
    print("VGS %+.1f  TCAD %.3e  graded %.3e  ASM1 %.3e  ASM2 %.3e" % (x, t[j, 1], rows[k][1], rows[k][2], rows[k][3]))
