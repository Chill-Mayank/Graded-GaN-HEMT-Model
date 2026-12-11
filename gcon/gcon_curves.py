"""
gcon_curves.py - model curves for the GCON 2027 paper, Device 2 (Nazir et al., IEEE TED 72(9), 2025, Fig. 5(b)).
Run from the repo root:  GAN_DEVICE=2 python3 gcon/gcon_curves.py
Writes gcon/data/transfer_models.csv and gcon/data/output_models.csv:
  ours  = Nazir et al.'s graded-channel model, our implementation (Verilog-A twin), params_device2_dibl.json
  asm   = ASM-HEMT 101.0.0 (asm/asm_dc.py = Spectre asm_gan within 5e-4), asm/asm_device2.json
Per-mm quantities use W = 0.075 mm [P]. Derivatives by np.gradient on a 5 mV grid.
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "asm"))
os.chdir(ROOT)
import fit2_dibl as N
import fit_asm_d2 as A
sys.path.insert(0, os.path.join(ROOT, "gcon"))
import gm3proc as P
W_MM = 0.075
pa = list(json.load(open("asm/asm_device2.json"))["fitted [CALIBRATE]"].values())
pn = list(json.load(open(N.PARAMS))["fitted [CALIBRATE]"].values())
ca, tn = A.card(pa), N.twin(pn)
os.makedirs("gcon/data", exist_ok=True)
vg = np.round(np.arange(-1.8, 1.3001, 0.005), 4)          # beyond the plotted -1.6..1.0 V so np.gradient edges stay off the plots
cols = {}
for lab, f in (("ours", lambda v, d: tn.id_ext(v, d)), ("asm", lambda v, d: A.ids(v, d, ca))):
    i = np.array([f(v, 5.0) for v in vg]) / W_MM               # A/mm
    g1, g2, g3, g3p = P.derivs_grid(vg, i)                      # g3p: processed like the data of [1], gm3proc.py
    cols[lab] = (i * W_MM * 1e3, g1, g2, g3, g3p)
with open("gcon/data/transfer_models.csv", "w") as fo:
    fo.write("# Device 2, V_DS = 5 V. ID in mA (whole device); GM S/mm, GM2 S/mm/V, GM3 S/mm/V^2 (exact); GM3p processed like Fig. 6(c) [P] (+-0.22 V, gcon/gm3proc.py). gcon_curves.py\n")
    fo.write("VGS_V,ID_ours_mA,GM_ours,GM2_ours,GM3_ours,ID_asm_mA,GM_asm,GM2_asm,GM3_asm,GM3p_ours,GM3p_asm\n")
    for k, v in enumerate(vg):
        fo.write(f"{v:.4f}," + ",".join(f"{c[j][k]:.6e}" for c in (cols['ours'], cols['asm']) for j in range(4))
                 + "," + ",".join(f"{c[4][k]:.6e}" for c in (cols['ours'], cols['asm'])) + "\n")
vgs_list = sorted(set(np.round(np.loadtxt("paper_data/fig7b_measured.csv", delimiter=",", skiprows=3)[:, 1], 3)))
vd = np.round(np.arange(0.0, 7.0001, 0.05), 3)
with open("gcon/data/output_models.csv", "w") as fo:
    fo.write("# Device 2 output curves at the V_GS labels taken from Fig. 6(b) (fig7b_measured.csv column 2). ID in mA. gcon_curves.py\n")
    fo.write("VGS_V,VDS_V,ID_ours_mA,ID_asm_mA\n")
    for v in vgs_list:
        for x in vd:
            fo.write(f"{v:.3f},{x:.3f},{tn.id_ext(v, x) * 1e3:.6e},{A.ids(v, x, ca) * 1e3:.6e}\n")
print("wrote gcon/data/transfer_models.csv and output_models.csv;", len(vgs_list), "output curves")
