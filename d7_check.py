"""
d7_check.py - Device 2: the printed C_g'' (params_device2_dibl.json) against the corrected eps/(d + t) [DEVIATION D7]
(params_device2_cg.json), on every DC measure: Fig. 6(b) rms, Fig. 7(b) rms, g_m2 / g_m3 rms (% of measured peak,
gcon/fit_deriv.py definition), GVS80, and the gate charge against TCAD n8 at V_DS = 0.05 V.
Run:  GAN_DEVICE=2 python3 d7_check.py
"""
import json, os, sys
import numpy as np
import fit2_dibl as D
import fom, gate

L = lambda n: np.loadtxt(f"paper_data/{n}.csv", delimiter=",", skiprows=3)
G2, G3 = [L(f"fig6c_measured_{n}") for n in ("GM2", "GM3")]          # same data, window, step as gcon/fit_deriv.py
G2, G3 = [g[(g[:, 0] >= -1.5) & (g[:, 0] <= 1.0)] for g in (G2, G3)]
S2, S3 = np.abs(G2[:, 1]).max(), np.abs(G3[:, 1]).max()
H, W_MM = 0.02, 0.075


def score(f):
    def dd(v):
        i = np.array([f(v + k * H) for k in (-2, -1, 0, 1, 2)]) / W_MM
        return (i[3] - 2 * i[2] + i[1]) / H ** 2, (i[4] - 2 * i[3] + 2 * i[1] - i[0]) / (2 * H ** 3)
    r2 = [dd(v)[0] - g for v, g in G2]; r3 = [dd(v)[1] - g for v, g in G3]
    return 100 * np.sqrt(np.mean(np.square(r2))) / S2, 100 * np.sqrt(np.mean(np.square(r3))) / S3


t8 = np.loadtxt("gcon/data/dev2_n8_ns_all19.csv", delimiter=",", skiprows=3)
for name, fn, cg in (("printed eps/(2d+t)", "params_device2_dibl.json", "printed"), ("corrected eps/(d+t)", "params_device2_cg.json", "dt")):
    j = json.load(open(fn)); p = list(j["fitted [CALIBRATE]"].values())
    D.BASE.update({"VOFF": j["dibl [TCAD]"]["v_off_n8"], "CGFORM": cg})
    tw = D.twin(p)
    ri, rg = D.rms(p); o = D.rms_out(p, 1)
    f = lambda v: tw.id_ext(v, 5.0)
    s2, s3 = score(f)
    v = np.arange(-1.8, 1.3, 0.005); g = np.gradient([f(x) for x in v], v)
    u = tw.u * 1e-4
    ns = [gate.n_exact(x, j["dibl [TCAD]"]["v_off_n8"], u)[0] / t8[np.argmin(abs(t8[:, 0] - x)), 1] - 1 for x in (0.0, 0.4)]
    print(f"{name:20s} C_g''/q {u:.3g} cm^-2/V | Fig 6(b) {ri:.3f} mA {rg:.3f} mS | Fig 7(b) {o:.2f} mA | "
          f"g_m2 {s2:.1f} % g_m3 {s3:.1f} % | GVS80 {fom.gvs(v, g, 0.8)[0]:.2f} V | n_s vs TCAD at 0 / 0.4 V {100*ns[0]:+.0f} / {100*ns[1]:+.0f} %")
