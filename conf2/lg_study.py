"""
lg_study.py - gate-length study, Device 2 (second conference paper, Sec. V). 13 Dec 2026.

Question: with every parameter fitted at L_G = 50 nm kept, does the compact model predict how the device changes with gate
length? Reference: our Sentaurus TCAD of Device 2 at L_G = 50, 100 and 200 nm, the frozen deck with only L_G changed
(tcad_final/device2/sde_dvs.cmd, md5 2c7b1cbe...; L_G decks ba8f8d4c... / 2a8800d4..., made by mk_lg.py, 13 Dec 2026).

Protocol, the same at every length as at 50 nm (TCAD inputs, nothing fitted):
  V_th(0.05 V), V_th(5 V): ELR on the TCAD gate sweeps (tcad_final/device2/d2_extract.py: elr, minus V_DS/2 at 0.05 V)
  V_OFF(L)  = V_OFF(50 nm) + [V_th,lin(L) - V_th,lin(50 nm)]      V_OFF(50 nm) = -0.6295 V [TCAD n8, d2_numbers.json]
  SIGMA(L)  = -[V_th,sat(L) - V_th,lin(L)] / (5 - 0.05 V)            (DIBL, as device2.py / fit2_dibl.py)
  model     = fit2_dibl twin with params_device2_cg.json (corrected C_g'', GCON D7), L = L_G, VOFF, SIGMA as above
A second variant, "only L", changes L alone and keeps V_OFF and SIGMA at their 50-nm values: the model's own scaling.
Caveat: an ELR threshold shift between 0.05 and 5 V also holds series-resistance and velocity-saturation effects, so at long
gates "DIBL" by this definition can shrink or change sign for reasons other than barrier lowering; it is kept because the
50-nm parameters were fitted with it (fit2_dibl.py, D5). The V_GS at 1 mA/mm is reported as a constant-current check.
Scores at V_DS = 0.05 and 5 V over V_GS = -1.5 ... +1.0 V (the range of the measured fit): rms I_D (mA/mm), rms as % of the
TCAD maximum, g_m peak (mS/mm) and its V_GS.

Run from the repo root:
  GAN_DEVICE=2 GAN_CG=dt python3 conf2/lg_study.py <dir>   with <dir>/lg50, <dir>/lg100, <dir>/lg200 each holding
  IdVg_n8_des.plt (V_DS = 0.05 V) and IdVg_n7_des.plt (V_DS = 5 V); missing lengths or files are skipped and reported.
  -> conf2/data/lg_study.json, conf2/fig6_lg.png
"""
import json, os, sys, importlib.util
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
assert os.environ.get("GAN_DEVICE") == "2" and os.environ.get("GAN_CG") == "dt", "run with GAN_DEVICE=2 GAN_CG=dt"
import fit2_dibl as D
from va_twin import Twin

# the TCAD readers of the frozen extractor, without running its main part
src = open("tcad_final/device2/d2_extract.py").read()
ns = {"__file__": os.path.abspath("tcad_final/device2/d2_extract.py"), "__name__": "d2_extract_head"}
exec(compile(src[: src.index("lin = next(")], "d2_extract_head", "exec"), ns)    # constants and readers only
sweep, elr, v_at = ns["sweep"], ns["elr"], ns["v_at"]

DIR = sys.argv[1] if len(sys.argv) > 1 else "conf2/lg_data"
LGS = (50, 100, 200)
VOFF50, VTH_LIN50_REC, SIGMA50 = -0.6295, -0.8422, 0.07678   # V, V, V/V [TCAD n8/n7, tcad_final/device2/expected_output.txt]
W_MM = 0.075
PJ = json.load(open("params_device2_cg.json")); FIT = PJ["fitted [CALIBRATE]"]
VW = (-1.5, 1.0)


def model_curve(L_nm, voff, sigma, vds, vg):
    c = {**D.BASE, **{D.KEY[n]: v for n, v in FIT.items()}, "L": L_nm * 1e-9, "VOFF": voff, "SIGMA": sigma}
    t = Twin(c)
    return np.array([t.id_ext(v, vds) for v in vg]) / W_MM          # A/mm


rows, curves = {}, {}
for L in LGS:
    f8, f7 = (os.path.join(DIR, f"lg{L}", n) for n in ("IdVg_n8_des.plt", "IdVg_n7_des.plt"))
    if not (os.path.exists(f8) and os.path.exists(f7)):
        print(f"L_G = {L} nm: missing {', '.join(os.path.basename(x) for x in (f8, f7) if not os.path.exists(x))}, skipped")
        continue
    v8, i8 = sweep(f8, 0.05); v7, i7 = sweep(f7, 5.0)
    vlin = elr(v8, i8)[0] - 0.05 / 2; vsat = elr(v7, i7)[0]
    rows[L] = dict(dV1mA_V=float(v_at(v7, i7) - v_at(v8, i8)), vth_lin_V=float(vlin), vth_sat_V=float(vsat), dibl_V=float(vsat - vlin), sigma=float(-(vsat - vlin) / 4.95),
                   v1mA_lin_V=v_at(v8, i8), v1mA_sat_V=v_at(v7, i7))
    curves[L] = dict(v8=v8, i8=i8, v7=v7, i7=i7)
if 50 in rows:
    print(f"check: V_th,lin(50 nm) {rows[50]['vth_lin_V']:.4f} V (recorded {VTH_LIN50_REC}); DIBL {rows[50]['dibl_V']:.4f} V (recorded -0.3801)")
ref = rows[50]["vth_lin_V"] if 50 in rows else VTH_LIN50_REC
vg = np.arange(VW[0], VW[1] + 1e-9, 0.01)
for L, r in rows.items():
    r["voff_model_V"] = VOFF50 + (r["vth_lin_V"] - ref)
    for tag, vds, vk, ik in (("lin", 0.05, "v8", "i8"), ("sat", 5.0, "v7", "i7")):
        it0 = np.interp(vg, curves[L][vk], curves[L][ik])
        io = model_curve(L, VOFF50, SIGMA50, vds, vg)                              # variant "only L"
        r[f"onlyL_rms_{tag}_mA_per_mm"] = float(np.sqrt(np.mean((io - it0) ** 2)) * 1e3)
        r[f"onlyL_rms_{tag}_pct"] = float(100 * np.sqrt(np.mean((io - it0) ** 2)) / np.abs(it0).max())
        curves[L][f"onlyL_{tag}"] = io
        gm_o = np.gradient(io, vg)
        r[f"onlyL_gm_peak_{tag}_model"] = [float(gm_o.max() * 1e3), float(vg[np.argmax(gm_o)])]
        r[f"onlyL_id0_{tag}_model_mA_per_mm"] = float(np.interp(0, vg, io) * 1e3)
        im = model_curve(L, r["voff_model_V"], r["sigma"], vds, vg)
        it = np.interp(vg, curves[L][vk], curves[L][ik])
        gm_m, gm_t = np.gradient(im, vg), np.gradient(it, vg)
        r[f"rms_{tag}_mA_per_mm"] = float(np.sqrt(np.mean((im - it) ** 2)) * 1e3)
        r[f"rms_{tag}_pct"] = float(100 * np.sqrt(np.mean((im - it) ** 2)) / np.abs(it).max())
        r[f"gm_peak_{tag}_tcad"] = [float(gm_t.max() * 1e3), float(vg[np.argmax(gm_t)])]
        r[f"gm_peak_{tag}_model"] = [float(gm_m.max() * 1e3), float(vg[np.argmax(gm_m)])]
        r[f"id0_{tag}_tcad_model_mA_per_mm"] = [float(np.interp(0, vg, it) * 1e3), float(np.interp(0, vg, im) * 1e3)]
        curves[L][f"model_{tag}"] = im; curves[L][f"tcad_{tag}"] = it
for L, r in rows.items():
    print(f"L_G {L:3d} nm: V_th lin {r['vth_lin_V']:+.3f} sat {r['vth_sat_V']:+.3f} V, DIBL {r['dibl_V']:+.3f} V (sigma {r['sigma']:.4f}), "
          f"V_OFF model {r['voff_model_V']:+.3f} V | rms 0.05 V {r['rms_lin_mA_per_mm']:.2f} mA/mm ({r['rms_lin_pct']:.1f} %), "
          f"5 V {r['rms_sat_mA_per_mm']:.1f} mA/mm ({r['rms_sat_pct']:.1f} %) [only L: {r['onlyL_rms_lin_pct']:.1f} / {r['onlyL_rms_sat_pct']:.1f} %] | g_m,max 5 V TCAD {r['gm_peak_sat_tcad'][0]:.0f} at "
          f"{r['gm_peak_sat_tcad'][1]:+.2f} V, model {r['gm_peak_sat_model'][0]:.0f} at {r['gm_peak_sat_model'][1]:+.2f} V")
os.makedirs("conf2/data", exist_ok=True)
json.dump(dict(protocol=__doc__.split("Run from")[0].strip(), voff_50nm_V=VOFF50, rows={str(k): v for k, v in rows.items()}),
          open("conf2/data/lg_study.json", "w"), indent=1)

if rows:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "Times New Roman", "serif"], "font.size": 8,
                         "legend.fontsize": 6.5, "xtick.labelsize": 7, "ytick.labelsize": 7, "mathtext.fontset": "stix",
                         "axes.linewidth": 0.6, "xtick.direction": "in", "ytick.direction": "in", "savefig.dpi": 600,
                         "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "legend.frameon": False})
    COL = {50: "k", 100: "#1f5fb4", 200: "#c4501f"}
    fig, ax = plt.subplots(2, 1, figsize=(3.5, 3.9))
    for L in rows:
        c = curves[L]
        for k, (tc, ls, lw) in enumerate((("tcad_sat", "-", 1.0), ("onlyL_sat", "--", 1.0), ("model_sat", ":", 0.9))):
            ax[0].plot(vg, c[tc] * 1e3, ls, color=COL[L], lw=lw, label=f"{L} nm" if k == 0 else None)
            ax[1].plot(vg, np.gradient(c[tc], vg) * 1e3, ls, color=COL[L], lw=lw)
    ax[0].set(xlim=VW, ylabel=r"$I_D$ (mA/mm), $V_{DS}$ = 5 V")
    ax[0].legend(title="$L_G$; solid: TCAD, dashed: model (only $L$),\ndotted: model (ELR DIBL input)", title_fontsize=6, loc="upper left")
    ax[1].set(xlim=VW, xlabel=r"$V_{GS}$ (V)", ylabel=r"$g_m$ (mS/mm)")
    for a, t in zip(ax, ("(a)", "(b)")):
        a.text(0.97, 0.05, t, transform=a.transAxes, ha="right", va="bottom")
    fig.tight_layout(h_pad=0.4); fig.savefig("conf2/fig6_lg.png"); print("saved conf2/fig6_lg.png")
