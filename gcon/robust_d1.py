"""
robust_d1.py - do the GCON Device 1 conclusions survive the fit choices?  (11 Dec 2026, plan item 4)

Device 1 claims of the paper: ASM-HEMT's errors are three to four times the graded-channel model's (Table IV) and it cannot
place the g_m peak (graded 0.24 V, ASM 1.18 V, measured ~0.3 V [P]). Both are refitted here under:
  W_GM 1 / 4        G_M weight per mS (paper fits: W_ID 1 per mA, W_GM 2 per mS)
  relaxed bounds    ASM: vsat, vsataccs <= 5e5 m/s (2.5e5), delta <= 30 (10), rsc >= 2e-6 Ohm m (2e-5); graded: no
                    parameter sits at a bound, so beta <= 100 is opened only for symmetry
  start x0.7 / x1.4 all free parameters scaled from the fitted values (clipped into the bounds), refitted
Scored: rms I_D of Fig. 6(a), I_D of Fig. 7(a), G_M of Fig. 6(a) [P] (as fit.py / fit_asm_d1.py); g_m peak V_GS and GVS80
(fom.gvs, g_m >= 0.8 max) at V_DS = 10 V on a 20 mV grid, central difference +-10 mV.
Run from the repo root:  python3 gcon/robust_d1.py  -> gcon/data/robust_d1.json
"""
import json, os, sys, time
import numpy as np
from scipy.optimize import least_squares
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "asm")]; os.chdir(ROOT)
import fit as G
import fit_asm_d1 as A
import fom
from asm_dc import ids

pg0 = np.array(list(json.load(open("params_device1.json"))["fitted [CALIBRATE]"].values()))
pa0 = np.array(list(json.load(open("asm/asm_device1.json"))["fitted [CALIBRATE]"].values()))
LO_G, HI_G = np.array([f[2] for f in G.FREE], float), np.array([f[3] for f in G.FREE], float)
LO_A, HI_A = np.array([f[2] for f in A.FREE], float), np.array([f[3] for f in A.FREE], float)
SC_G, SC_A = [f[4] for f in G.FREE], [f[4] for f in A.FREE]
HI_G_R = HI_G.copy(); HI_G_R[G.NAMES.index("beta")] = 100.0
LO_A_R, HI_A_R = LO_A.copy(), HI_A.copy()
HI_A_R[A.NAMES.index("vsat")] = HI_A_R[A.NAMES.index("vsataccs")] = 5e5
HI_A_R[A.NAMES.index("delta")] = 30.0
LO_A_R[A.NAMES.index("rsc")] = 2e-6
VG = np.round(np.arange(-2.0, 3.0001, 0.02), 3)

m = np.loadtxt("paper_data/fig6a_measured_gm.csv", delimiter=",", skiprows=3)
MEAS = dict(gm_peak_V=float(m[np.argmax(m[:, 1]), 0]), gvs80_V=float(fom.gvs(m[:, 0], m[:, 1], 0.8)[0]))
VARIANTS = [("paper fit (reproduce)", 2.0, False, 1.0), ("W_GM 1", 1.0, False, 1.0), ("W_GM 4", 4.0, False, 1.0),
            ("relaxed bounds", 2.0, True, 1.0), ("start x0.7", 2.0, False, 0.7), ("start x1.4", 2.0, False, 1.4)]


def shape(f_mA):
    g = np.array([(f_mA(v + 0.01) - f_mA(v - 0.01)) / 0.02 for v in VG])
    return float(VG[np.argmax(g)]), float(fom.gvs(VG, g, 0.8)[0])


def fit_one(mod, x_start, lo, hi, sc, wgm, nfev, vstarts=None):
    mod.W_GM = wgm
    best = None
    for q in ([x_start] if vstarts is None else [x_start] + vstarts):
        x0 = np.clip(q, lo + 1e-6 * np.abs(lo) + 1e-12, hi - 1e-6 * np.abs(hi))
        s = least_squares(mod.residuals, x0, bounds=(lo, hi), x_scale=sc, max_nfev=nfev)
        best = s if best is None or s.cost < best.cost else best
    mod.W_GM = 2.0
    at = [n for n, v, l, h in zip(mod.NAMES, best.x, lo, hi) if np.isclose(v, l, rtol=1e-4, atol=1e-9) or np.isclose(v, h, rtol=1e-4)]
    return best.x, at


out = dict(measured=MEAS)
for name, wgm, relax, k in VARIANTS:
    t0 = time.time()
    xg, atg = fit_one(G, pg0 * k, LO_G, HI_G_R if relax else HI_G, SC_G, wgm, 300)
    vst = None
    if k == 1.0:
        vst = []
        for vs in (-1.6, -1.2):
            q = pa0.copy(); q[0] = vs; vst.append(q)
    xa, ata = fit_one(A, pa0 * k if k != 1.0 else pa0, LO_A_R if relax else LO_A, HI_A_R if relax else HI_A, SC_A, wgm, 400, vst)
    if k != 1.0:
        xa[0] = xa[0]
    rg, ra = G.rms(list(xg)), A.rms(xa)
    c = A.card(xa)
    pkg, gvg = shape(lambda v: G.model_id(list(xg), v, 10.0))
    pka, gva = shape(lambda v: ids(v, 10.0, c) * 1e3)
    res = dict(graded=dict(id6a=rg[0], id7a=rg[1], gm6a=rg[2], gm_peak_V=pkg, gvs80_V=gvg, at_bound=atg,
                           params=dict(zip(G.NAMES, map(float, xg)))),
               asm=dict(id6a=ra[0], id7a=ra[1], gm6a=ra[2], gm_peak_V=pka, gvs80_V=gva, at_bound=ata,
                        params=dict(zip(A.NAMES, map(float, xa)))))
    res["ratio_asm_over_graded"] = [ra[i] / rg[i] for i in range(3)]
    out[name] = res
    f = lambda r: (f"6a I_D {r['id6a']:.2f} 7a {r['id7a']:.2f} G_M {r['gm6a']:.2f} | g_m peak {r['gm_peak_V']:+.2f} V "
                   f"GVS80 {r['gvs80_V']:.2f} V | bound {','.join(r['at_bound']) or '-'}")
    print(f"{name:22s} ({time.time() - t0:4.0f} s)  ASM/graded {', '.join('%.1f' % x for x in res['ratio_asm_over_graded'])}\n"
          f"   graded {f(res['graded'])}\n   ASM    {f(res['asm'])}", flush=True)
    json.dump(out, open("gcon/data/robust_d1.json", "w"), indent=1)
print("measured: g_m peak %+.2f V, GVS80 %.2f V" % (MEAS["gm_peak_V"], MEAS["gvs80_V"]))
print("saved gcon/data/robust_d1.json")
