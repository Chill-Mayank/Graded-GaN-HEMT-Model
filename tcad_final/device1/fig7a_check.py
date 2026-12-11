"""
fig7a_check.py - Device 1 output curves: final TCAD (option B) against Fig. 7(a) of Nazir et al., IEEE TED 72(9), 2025 [P].

    python3 tcad_final/device1/fig7a_check.py <folder with n31_des.plt and n34_des.plt>
Run from the repo root. Writes tcad_final/device1/fig7a_tcad.csv, fig7a_check.json and fig7a_check.png.

Runs [TCAD] (decks in this folder, md5 in MD5SUMS):
  n31  V_GS = 0 V,  V_DS 0 -> 10 V, self-heating, option-B physics (Ni gate 5.15 eV, sdevice_n25.par)
  n34  V_GS = +3 V, as n31's partner n32 with gate nonlocal tunnelling off [CALIBRATE] (n32 gate took 199 mA at V_DS = 0)
Currents: AreaFactor 1e3 um -> .plt in A/mm; device W = 150 um [P, Fig. 5(a)] -> x 150 for mA.
Measured and paper-model curves: paper_data/fig7a_measured.csv, fig7a_paper_model.csv (digitized from [P]).
"""
import json, os, re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "tcad_final", "device1")
SRC = sys.argv[1] if len(sys.argv) > 1 else HERE
W_MM_X1000 = 150.0                                    # A/mm -> mA for W = 150 um [P]


def read_plt(path):
    t = open(path).read()
    names = re.findall(r'"([^"]+)"', t[t.index("datasets"):t.index("functions")])
    b = t[t.index("Data {") + 6:]
    b = b[:b.rindex("}")]
    v = np.array(b.split(), float)
    v = v[: len(v) // len(names) * len(names)].reshape(-1, len(names))
    return {n: v[:, i] for i, n in enumerate(names)}


def curve(run, vgs, t0):
    d = read_plt(os.path.join(SRC, f"{run}_des.plt"))
    m = np.isclose(d["gate OuterVoltage"], vgs, atol=1e-6) & (d["time"] >= t0)
    x = d["drain OuterVoltage"][m]; k = np.argsort(x)
    keep = np.r_[True, np.diff(x[k]) > 1e-9]
    g = lambda c, s=1.0: (d[c][m][k] * s)[keep]
    return x[k][keep], g("drain TotalCurrent", W_MM_X1000), g("gate TotalCurrent", W_MM_X1000), g("Tmax")


def ref(name, vgs):
    a = np.loadtxt(os.path.join(ROOT, "paper_data", f"{name}.csv"), delimiter=",", skiprows=3)
    a = a[np.isclose(a[:, 0], vgs)]
    return a[np.argsort(a[:, 1]), 1], a[np.argsort(a[:, 1]), 2]


PTS = (0.5, 1, 2, 4, 6, 8, 10)
out, rows = {}, []
fig, (ax, axg) = plt.subplots(1, 2, figsize=(9.2, 3.8), gridspec_kw=dict(width_ratios=[2.2, 1]))
for run, vgs, t0, col in (("n31", 0.0, 0.0, "#2a6f97"), ("n34", 3.0, 3.0, "#c0392b")):
    v, i, ig, tm = curve(run, vgs, t0)
    vm, im = ref("fig7a_measured", vgs); vp, ip = ref("fig7a_paper_model", vgs)
    s = (v >= 6) & (v <= 10); sm = (vm >= 6) & (vm <= 10)
    out[run] = dict(VGS_V=vgs, VDS_V=list(PTS),
                    ID_tcad_mA=[round(float(np.interp(q, v, i)), 2) for q in PTS],
                    ID_meas_mA=[round(float(np.interp(q, vm, im)), 2) for q in PTS],
                    slope_6_10_tcad_mA_per_V=round(float(np.polyfit(v[s], i[s], 1)[0]), 3),
                    slope_6_10_meas_mA_per_V=round(float(np.polyfit(vm[sm], im[sm], 1)[0]), 3),
                    Tmax_10V_K=round(float(tm[-1]), 1), IG_max_abs_mA=round(float(abs(ig).max()), 3),
                    IG_at_VDS0_mA=round(float(ig[0]), 3))
    rows += [(vgs, a, b, c, e) for a, b, c, e in zip(v, i, ig, tm)]
    ax.plot(v, i, "-", color=col, lw=1.8, label=f"TCAD {run}, $V_{{GS}}$ = {vgs:+g} V")
    ax.plot(vm, im, "o", ms=4, mfc="white", mec=col, mew=1.1, label=f"measured [1], {vgs:+g} V")
    ax.plot(vp, ip, ":", color=col, lw=1.1, label=f"model of [1], {vgs:+g} V")
    axg.plot(v, ig, "-", color=col, lw=1.6, label=f"{run}, {vgs:+g} V")
ax.set_xlabel("$V_{DS}$ (V)"); ax.set_ylabel("$I_D$ (mA)"); ax.set_xlim(0, 10); ax.set_ylim(-5, 180)
ax.axhline(0, color="0.8", lw=0.6, zorder=0); ax.legend(fontsize=7, frameon=False, loc="lower right", ncol=2)
ax.set_title("Device 1, W = 150 µm", fontsize=9)
axg.set_xlabel("$V_{DS}$ (V)"); axg.set_ylabel("$I_G$ (mA)"); axg.set_xlim(0, 10)
axg.axhline(0, color="0.8", lw=0.6, zorder=0); axg.legend(fontsize=7, frameon=False); axg.set_title("Gate current, TCAD", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig7a_check.png"), dpi=200)

with open(os.path.join(HERE, "fig7a_tcad.csv"), "w") as f:
    f.write("# Device 1 output curves [TCAD] n31 (V_GS 0) and n34 (V_GS +3 V), option-B physics; fig7a_check.py\n")
    f.write("# W = 150 um [P]; Tmax = peak lattice temperature\nVGS_V,VDS_V,ID_mA,IG_mA,Tmax_K\n")
    for r in rows:
        f.write(",".join(f"{x:.6g}" for x in r) + "\n")
json.dump(out, open(os.path.join(HERE, "fig7a_check.json"), "w"), indent=1)
for k, o in out.items():
    print(k, json.dumps(o))
