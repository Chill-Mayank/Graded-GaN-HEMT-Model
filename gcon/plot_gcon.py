"""
plot_gcon.py - the three figures of the GCON 2027 paper, from real data files only.
Run from the repo root after gcon_curves.py, charge_curves.py, deriv_curves.py, d1_curves.py:  python3 gcon/plot_gcon.py  -> gcon/fig1 ... fig6 png (numbered as in the paper)
Measured and the paper's model line: paper_data/ (read from the PDF's vector drawing, Nazir et al. 2025).
Our implementation of Nazir et al.'s model and ASM-HEMT: gcon/data/ (gcon_curves.py).
IEEE single column: 3.5 in wide, Times New Roman 8 pt, 600 dpi.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
have = {f.name for f in font_manager.fontManager.ttflist}
SERIF = next((n for n in ("Times New Roman", "Liberation Serif", "Times") if n in have), "serif")
plt.rcParams.update({"font.family": "serif", "font.serif": [SERIF], "font.size": 8, "axes.labelsize": 8,
                     "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7, "mathtext.fontset": "stix",
                     "axes.linewidth": 0.6, "xtick.direction": "in", "ytick.direction": "in", "lines.linewidth": 1.0,
                     "savefig.dpi": 600, "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "legend.frameon": False})
L = lambda n: np.loadtxt(f"paper_data/{n}.csv", delimiter=",", skiprows=3)
T = np.loadtxt("gcon/data/transfer_models.csv", delimiter=",", skiprows=2)
O = np.loadtxt("gcon/data/output_models.csv", delimiter=",", skiprows=2)
ST = dict(meas=dict(ls="none", marker="o", ms=2.6, mfc="none", mew=0.6, color="k", label="Measured [1]"),
          paper=dict(ls="-", color="0.55", lw=1.0, label="Model of [1] (published)"),
          ours=dict(ls="--", color="#1f5fb4", lw=1.0, label="Model of [1] (this work)"),
          asm=dict(ls="-.", color="#c4501f", lw=1.0, label="ASM-HEMT (this work)"))
W_MM = 0.075

# Fig. 1: transfer and transconductance at V_DS = 5 V
fig, ax = plt.subplots(figsize=(3.5, 2.5))
m, p = L("fig6b_measured_ID"), L("fig6b_paper_model_ID")
ax.plot(m[:, 0], m[:, 1], **ST["meas"]); ax.plot(p[:, 0], p[:, 1], **ST["paper"])
ax.plot(T[:, 0], T[:, 1], **ST["ours"]); ax.plot(T[:, 0], T[:, 5], **ST["asm"])
ax.set_xlabel(r"$V_{GS}$ (V)"); ax.set_ylabel(r"$I_D$ (mA)"); ax.set_xlim(-1.6, 1.0); ax.set_ylim(0, None)
a2 = ax.twinx()
m, p = L("fig6b_measured_gm"), L("fig6b_paper_model_gm")
a2.plot(m[:, 0], m[:, 1], **{**ST["meas"], "marker": "s", "label": None})
a2.plot(p[:, 0], p[:, 1], **{**ST["paper"], "label": None})
a2.plot(T[:, 0], T[:, 2] * 1e3, **{**ST["ours"], "label": None}); a2.plot(T[:, 0], T[:, 6] * 1e3, **{**ST["asm"], "label": None})
a2.set_ylabel(r"$g_m$ (mS/mm)"); a2.set_ylim(0, None)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=2.2, columnspacing=1.0)
ax.text(0.97, 0.04, r"$V_{DS}$ = 5 V; circles $I_D$, squares $g_m$", transform=ax.transAxes, ha="right", fontsize=7)
fig.savefig("gcon/fig1_transfer.png"); plt.close(fig)

# Fig. 2: output curves (V_GS labels from Fig. 6(b), as in fig7b_measured.csv)
fig, ax = plt.subplots(figsize=(3.5, 2.5))
m = L("fig7b_measured")
for k, v in enumerate(sorted(set(np.round(O[:, 0], 3)))):
    s = np.isclose(O[:, 0], v)
    ax.plot(O[s, 1], O[s, 2], **{**ST["ours"], "label": ST["ours"]["label"] if k == 0 else None})
    ax.plot(O[s, 1], O[s, 3], **{**ST["asm"], "label": ST["asm"]["label"] if k == 0 else None})
    q = np.isclose(np.round(m[:, 1], 3), v)
    ax.plot(m[q, 2], m[q, 3], **{**ST["meas"], "label": ST["meas"]["label"] if k == 0 else None})
ax.set_xlabel(r"$V_{DS}$ (V)"); ax.set_ylabel(r"$I_D$ (mA)"); ax.set_xlim(0, 7); ax.set_ylim(0, None)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=2.2, columnspacing=1.0)
fig.savefig("gcon/fig2_output.png"); plt.close(fig)

# Fig. 3: g_m, g_m2, g_m3 at V_DS = 5 V; model g_m3 processed like the measured G_M3 of [1] (+-0.22 V)
fig, axs = plt.subplots(3, 1, figsize=(3.5, 4.4), sharex=True)
for a, nm, j, unit in zip(axs, ("GM", "GM2", "GM3"), (2, 3, 4),
                          (r"$g_m$ (S/mm)", r"$g_{m2}$ (S/mm/V)", r"$g_{m3}$ (S/mm/V$^2$)")):
    m, p = L(f"fig6c_measured_{nm}"), L(f"fig6c_paper_model_{nm}")
    a.plot(m[:, 0], m[:, 1], **ST["meas"]); a.plot(p[:, 0], p[:, 1], **ST["paper"])
    jo, ja = (9, 10) if nm == "GM3" else (j, j + 4)          # g_m3: processed like the data of [1] (gm3proc.py)
    a.plot(T[:, 0], T[:, jo], **ST["ours"]); a.plot(T[:, 0], T[:, ja], **ST["asm"])
    a.set_ylabel(unit); a.set_xlim(-1.6, 1.0); a.axhline(0, color="0.8", lw=0.5, zorder=0)
axs[0].legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=2.2, columnspacing=1.0)
axs[-1].set_xlabel(r"$V_{GS}$ (V)")
fig.align_ylabels(axs)
fig.savefig("gcon/fig4_linearity.png"); plt.close(fig)

# Fig. 4: g_m2 and g_m3 after the refit that includes them (fit_deriv.py)
D = np.loadtxt("gcon/data/deriv_models.csv", delimiter=",", skiprows=2)
fig, axs = plt.subplots(2, 1, figsize=(3.5, 3.1), sharex=True)
for a, nm, j, unit in zip(axs, ("GM2", "GM3"), (2, 3), (r"$g_{m2}$ (S/mm/V)", r"$g_{m3}$ (S/mm/V$^2$)")):
    m, p = L(f"fig6c_measured_{nm}"), L(f"fig6c_paper_model_{nm}")
    a.plot(m[:, 0], m[:, 1], **ST["meas"]); a.plot(p[:, 0], p[:, 1], **ST["paper"])
    a.plot(D[:, 0], D[:, j], **{**ST["ours"], "label": "Model of [1], refit with $g_{m2}$, $g_{m3}$"})
    a.plot(D[:, 0], D[:, j + 3], **{**ST["asm"], "label": "ASM-HEMT, refit with $g_{m2}$, $g_{m3}$"})
    a.set_ylabel(unit); a.set_xlim(-1.6, 1.0); a.axhline(0, color="0.8", lw=0.5, zorder=0)
axs[0].legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=2.2, columnspacing=0.8)
axs[-1].set_xlabel(r"$V_{GS}$ (V)"); fig.align_ylabels(axs)
fig.savefig("gcon/fig5_derivfit.png"); plt.close(fig)

# Fig. 5: gate-region sheet density vs TCAD, V_DS = 0.05 V
C = np.loadtxt("gcon/data/charge_models.csv", delimiter=",", skiprows=2)
t = np.loadtxt("gcon/data/dev2_n8_ns_all19.csv", delimiter=",", skiprows=3)
fig, axs = plt.subplots(1, 2, figsize=(3.5, 1.8), gridspec_kw=dict(wspace=0.38))
for a, log in zip(axs, (True, False)):
    k = 1.0 if log else 1e-12
    a.plot(t[:, 0], t[:, 1] * k, ls="none", marker="o", ms=2.6, mfc="none", mew=0.6, color="k", label="TCAD (this work)")
    a.plot(C[:, 0], C[:, 1] * k, **{**ST["ours"], "label": "Model of [1]"})
    a.plot(C[:, 0], C[:, 2] * k, **{**ST["asm"], "label": "ASM-HEMT, one-step"})
    a.plot(C[:, 0], C[:, 3] * k, ls=":", color="#c4501f", lw=1.1, label="ASM-HEMT, two-step")
    a.set_xlabel(r"$V_{GS}$ (V)")
    if log:
        a.set_yscale("log"); a.set_ylim(1e8, 1e13); a.set_xlim(-1.4, 0.4); a.set_ylabel(r"$n_s$ (cm$^{-2}$)")
    else:
        a.set_ylim(0, 4.2); a.set_xlim(-0.8, 0.4); a.set_ylabel(r"$n_s$ ($10^{12}$ cm$^{-2}$)")
axs[0].legend(loc="lower left", bbox_to_anchor=(-0.05, 1.0), ncol=2, handlelength=2.2, columnspacing=1.0)
fig.savefig("gcon/fig3_charge.png"); plt.close(fig)

# Fig. 6: Device 1, (a) transfer and g_m at V_DS = 10 V, (b) output curves
T1 = np.loadtxt("gcon/data/d1_transfer.csv", delimiter=",", skiprows=2)
O1 = np.loadtxt("gcon/data/d1_output.csv", delimiter=",", skiprows=2)
fig, (ax, bx) = plt.subplots(2, 1, figsize=(3.5, 4.2))
free = dict(ls=":", color="#c4501f", lw=1.1, label="ASM-HEMT, $U_0$, $T_{BAR}$ free")
m = L("fig6a_measured_ID"); ax.plot(m[:, 0], m[:, 1], **ST["meas"])
ax.plot(T1[:, 0], T1[:, 1], **ST["ours"]); ax.plot(T1[:, 0], T1[:, 3], **{**ST["asm"], "label": "ASM-HEMT, $U_0$ = Hall"})
ax.plot(T1[:, 0], T1[:, 5], **free)
ax.set_xlabel(r"$V_{GS}$ (V)"); ax.set_ylabel(r"$I_D$ (mA)"); ax.set_xlim(-2, 3); ax.set_ylim(0, None)
a2 = ax.twinx(); m = L("fig6a_measured_gm")
a2.plot(m[:, 0], m[:, 1], **{**ST["meas"], "marker": "s", "label": None})
a2.plot(T1[:, 0], T1[:, 2], **{**ST["ours"], "label": None}); a2.plot(T1[:, 0], T1[:, 4], **{**ST["asm"], "label": None})
a2.plot(T1[:, 0], T1[:, 6], **{**free, "label": None}); a2.set_ylabel(r"$g_m$ (mS)"); a2.set_ylim(0, None)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=2.2, columnspacing=1.0)
ax.text(0.03, 0.9, "(a) $V_{DS}$ = 10 V", transform=ax.transAxes, fontsize=7)
m = L("fig7a_measured")
for k, v in enumerate(sorted(set(np.round(O1[:, 0], 2)))):
    s = np.isclose(O1[:, 0], v)
    bx.plot(O1[s, 1], O1[s, 2], **{**ST["ours"], "label": None}); bx.plot(O1[s, 1], O1[s, 3], **{**ST["asm"], "label": None})
    q = np.isclose(m[:, 0], v); bx.plot(m[q, 1], m[q, 2], **{**ST["meas"], "label": None})
bx.set_xlabel(r"$V_{DS}$ (V)"); bx.set_ylabel(r"$I_D$ (mA)"); bx.set_xlim(0, 10); bx.set_ylim(0, None)
bx.text(0.03, 0.9, r"(b) $V_{GS}$ = $-$1 to 3 V, step 0.5 V", transform=bx.transAxes, fontsize=7)
fig.tight_layout(h_pad=0.8)
fig.savefig("gcon/fig6_device1.png"); plt.close(fig)
print(f"font: {SERIF}; wrote gcon/fig1..fig6 png")
