"""
fig_d7.py - Device 2 figures with the corrected gate capacitance C_g'' = eps/(d + t) [DEVIATION D7, 8 Dec 2026],
beside the printed form eps/(2d + t). Both use the Verilog-A twin with DIBL from TCAD (D5), the model of Figs. 8-9.
  (a) Fig. 6(b): I_D and G_M at V_DS = 5 V (fitted)          (b) Fig. 6(c): G_M2, G_M3 (predicted; paper's processing, printed item 14)
  (c) Fig. 7(b): output curves (predicted; labels from 6(b))  (d) Fig. 7(c): theta_SAT2 study, printed study values [P]
The measured G_M file is per mm (printed item 11): x 0.075 mm for the whole device.
Run:  GAN_DEVICE=2 python3 fig_d7.py   -> fig_d7_device2.png, results/d7_device2.json
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import fit2 as F
import fit2_dibl as D
from va_twin import Twin

W_MM, VDS = 0.075, 5.0
L = lambda n: np.loadtxt(f"paper_data/{n}.csv", delimiter=",", skiprows=3)
CASES = [("printed $\\varepsilon/(2d+t)$", "params_device2_dibl.json", "printed", "#2a78d6", "--"),
         ("corrected $\\varepsilon/(d+t)$", "params_device2_cg.json", "dt", "#c4501f", "-")]
H = 0.23            # V, the paper's G_M3 processing (fig6c.py, from its own G_M2 and G_M3 lines; printed item 14)


def line(name):
    a = L(name); o = np.argsort(a[:, 0]); v, i = np.unique(a[o, 0], return_index=True); return v, a[o, 1][i]


V = np.arange(-1.8 - H - 0.02, 1.0 + H + 0.02 + 1e-9, 0.005)
res, curves = {}, {}
for name, fn, cg, col, ls in CASES:
    j = json.load(open(fn)); p = list(j["fitted [CALIBRATE]"].values())
    D.BASE.update({"VOFF": j["dibl [TCAD]"]["v_off_n8"], "CGFORM": cg}); tw = D.twin(p)
    I = np.array([tw.id_ext(v, VDS) for v in V]) / W_MM
    g1 = np.gradient(I, V); g2 = np.gradient(g1, V); k = int(round(H / 0.005))
    g3 = np.full_like(g2, np.nan); g3[k:-k] = (g2[2 * k:] - g2[:-2 * k]) / (V[2 * k:] - V[:-2 * k])
    r = {}
    for q, y in (("GM", g1), ("GM2", g2), ("GM3", g3)):
        m = L(f"fig6c_measured_{q}"); m = m[(m[:, 0] >= -1.8) & (m[:, 0] <= 1.0)]
        r[q + "_rms_pct_of_peak"] = float(100 * np.sqrt(np.mean((np.interp(m[:, 0], V, y) - m[:, 1]) ** 2)) / np.abs(m[:, 1]).max())
    r["fig6b_ID_mA"], r["fig6b_gM_mS"] = map(float, D.rms(p)); r["fig7b_ID_mA"] = float(D.rms_out(p, 1))
    vgs = sorted(set(np.round(F.out7[:, 1], 3))); vd = np.linspace(0.05, 7, 50)
    out = {g: [tw.id_ext(g, x) * 1e3 for x in vd] for g in vgs}
    # Fig. 7(c): printed study values, DIBL off, same V_OFF as each case
    st = {}
    for th in (0.1, 0.3, 0.5):
        t7 = Twin({**tw.c, "SIGMA": 0.0, "TH1": 0.3, "VSAT0": 1e5, "NMAX": 5e16, "TH2": th})
        v7 = np.arange(-3, 1.0001, 0.02); gm = np.gradient([t7.id_ext(v, VDS) for v in v7], v7) / W_MM * 1e3
        pg = L(f"fig7c_paper_model_GM_th2_{th:.1f}")
        st[th] = (v7, gm); r[f"fig7c_th{th}_peak_mS_mm"] = float(gm.max()); r[f"fig7c_th{th}_paper_peak"] = float(pg[:, 1].max())
    res[cg] = r; curves[cg] = (I, g1, g2, g3, vd, out, st, col, ls, name)

fig, ax = plt.subplots(2, 2, figsize=(11, 8))
mi, mg = L("fig6b_measured_ID"), L("fig6b_measured_gm")
ax[0, 0].plot(mi[:, 0], mi[:, 1], "o", mfc="none", c="0.35", label="measured [P]")
a2 = ax[0, 0].twinx(); a2.plot(mg[:, 0], mg[:, 1] * W_MM, "s", mfc="none", c="0.35", ms=4)
for cg, (I, g1, g2, g3, vd, out, st, col, ls, name) in curves.items():
    ax[0, 0].plot(V, I * W_MM * 1e3, ls, c=col, label=name); a2.plot(V, g1 * W_MM * 1e3, ls, c=col)
    ax[0, 1].plot(V, g2, ls, c=col, label=f"$G_{{M2}}$, {name}"); ax[0, 1].plot(V, g3, ls, c=col, lw=0.8, alpha=0.7)
    for g, y in out.items(): ax[1, 0].plot(vd, y, ls, c=col, lw=0.8)
    for th, (v7, gm) in st.items(): ax[1, 1].plot(v7, gm, ls, c=col, lw=0.9)
for q, mk in (("GM2", "o"), ("GM3", "^")):
    m = L(f"fig6c_measured_{q}"); ax[0, 1].plot(m[:, 0], m[:, 1], mk, mfc="none", c="0.35", ms=4)
m = F.out7; ax[1, 0].plot(m[:, 2], m[:, 3], "o", mfc="none", c="0.35", ms=3)
for th in (0.1, 0.3, 0.5):
    pg = L(f"fig7c_paper_model_GM_th2_{th:.1f}"); ax[1, 1].plot(pg[:, 0], pg[:, 1], ":", c="k", lw=1)
ax[0, 0].set(xlabel="$V_{GS}$ (V)", ylabel="$I_D$ (mA)", xlim=(-1.8, 1.0), title="(a) Fig. 6(b), $V_{DS}$ = 5 V (fitted)")
a2.set_ylabel("$G_M$ (mS)"); ax[0, 0].legend(frameon=False, loc="center left")
ax[0, 1].set(xlabel="$V_{GS}$ (V)", ylabel="$G_{M2}$ (S/mm/V), $G_{M3}$ (S/mm/V$^2$, thin)", xlim=(-1.8, 1.0),
             title="(b) Fig. 6(c) (predicted)")
ax[1, 0].set(xlabel="$V_{DS}$ (V)", ylabel="$I_D$ (mA)", xlim=(0, 7), title="(c) Fig. 7(b) (predicted)")
ax[1, 1].set(xlabel="$V_{GS}$ (V)", ylabel="$G_M$ (mS/mm)", xlim=(-2, 1),
             title=r"(d) Fig. 7(c), $\theta_{SAT2}$ = 0.1, 0.3, 0.5; paper dotted")
for a in ax.flat: a.grid(c="#e1e0d9")
fig.tight_layout(); fig.savefig("fig_d7_device2.png", dpi=150)
os.makedirs("results", exist_ok=True); json.dump(res, open("results/d7_device2.json", "w"), indent=2)
for cg, r in res.items():
    print(cg, {k: round(v, 3) for k, v in r.items()})
