"""
robust_d2.py - do the GCON Device 2 conclusions survive the fit choices?  (11 Dec 2026, plan item 4)

The measured curves were read from the PDF's vector drawing (exact plotted positions), so digitizing noise is not the
uncertainty that matters. The choices that can move the results are the fit settings, refitted here for both models:
  W_GM 1 / 4    G_M weight per mS (paper fits: W_ID 1 per mA, W_GM 2 per mS)
  relaxed       bounds the fits hit opened: graded beta <= 100 (was 20); ASM vsat, vsataccs <= 5e5 m/s (2.5e5), rsc >= 2e-6 (2e-5)
  start x0.7 / x1.4   all free parameters scaled from the fitted values (clipped into the bounds), refitted
Scored as Tables II/III of the paper: rms I_D (mA), G_M (mS) on Fig. 6(b) [P]; Fig. 7(b) check (mA, labels from Fig. 6(b));
g_m2 and processed g_m3 as % of the measured peaks of Fig. 6(c) [P] (gcon/gm3proc.py, +-0.22 V).
Run from the repo root:  GAN_DEVICE=2 GAN_CG=dt python3 gcon/robust_d2.py  -> gcon/data/robust_d2.json
"""
import json, os, sys, time
import numpy as np
from scipy.optimize import least_squares
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "asm"), os.path.join(ROOT, "gcon")]; os.chdir(ROOT)
assert os.environ.get("GAN_DEVICE") == "2" and os.environ.get("GAN_CG") == "dt", "run with GAN_DEVICE=2 GAN_CG=dt"
import fit2 as F
import fit2_dibl as D
import fit_asm_d2 as A
import gm3proc as P
from asm_dc import ids

L = lambda n: np.loadtxt(f"paper_data/{n}.csv", delimiter=",", skiprows=3)
pg0 = np.array(list(json.load(open(D.PARAMS))["fitted [CALIBRATE]"].values()))
pa0 = np.array(list(json.load(open("asm/asm_device2.json"))["fitted [CALIBRATE]"].values()))
LO_G, HI_G = np.array([f[2] for f in F.FREE], float), np.array([f[3] for f in F.FREE], float)
LO_A, HI_A = np.array([f[2] for f in A.FREE], float), np.array([f[3] for f in A.FREE], float)
SC_G, SC_A = [f[4] for f in F.FREE], [f[4] for f in A.FREE]
HI_G_RELAX = HI_G.copy(); HI_G_RELAX[F.NAMES.index("beta")] = 100.0
LO_A_RELAX, HI_A_RELAX = LO_A.copy(), HI_A.copy()
HI_A_RELAX[A.NAMES.index("vsat")] = HI_A_RELAX[A.NAMES.index("vsataccs")] = 5e5
LO_A_RELAX[A.NAMES.index("rsc")] = 2e-6

VARIANTS = [("paper fit (reproduce)", 2.0, False, 1.0), ("W_GM 1", 1.0, False, 1.0), ("W_GM 4", 4.0, False, 1.0),
            ("relaxed bounds", 2.0, True, 1.0), ("start x0.7", 2.0, False, 0.7), ("start x1.4", 2.0, False, 1.4)]


def run_graded(wgm, relax, k):
    F.W_GM = wgm
    lo, hi = LO_G, (HI_G_RELAX if relax else HI_G)
    x0 = np.clip(pg0 * k, lo + 1e-9 * abs(lo) + 1e-12, hi - 1e-9 * abs(hi))
    s = least_squares(D.residuals, x0, bounds=(lo, hi), x_scale=SC_G, max_nfev=200)
    F.W_GM = 2.0
    ri, rg = D.rms(s.x); tw = D.twin(list(s.x))
    e2, e3p, _ = P.score_grid(lambda v: tw.id_ext(v, 5.0), L)
    at = [n for n, v, l, h in zip(F.NAMES, s.x, lo, hi) if np.isclose(v, l, rtol=1e-4) or np.isclose(v, h, rtol=1e-4)]
    return dict(id_mA=ri, gm_mS=rg, fig7b_mA=D.rms_out(list(s.x), 1), gm2_pct=e2, gm3p_pct=e3p, at_bound=at,
                params=dict(zip(F.NAMES, map(float, s.x))))


def run_asm(wgm, relax, k):
    A.W_GM = wgm
    lo, hi = (LO_A_RELAX, HI_A_RELAX) if relax else (LO_A, HI_A)
    best = None
    starts = [pa0 * k] if k != 1.0 else [pa0]
    if k == 1.0:                                       # the paper fit's own multi-start on VOFF, around the fitted card
        for vs in (-1.2, -0.8):
            q = pa0.copy(); q[0] = vs; starts.append(q)
    for q in starts:
        x0 = np.clip(q, lo * (1 + 1e-6) + 1e-12, hi * (1 - 1e-6))
        x0[0] = np.clip(q[0], lo[0] + 1e-3, hi[0] - 1e-3)
        s = least_squares(A.residuals, x0, bounds=(lo, hi), x_scale=SC_A, max_nfev=400)
        if best is None or s.cost < best.cost:
            best = s
    A.W_GM = 2.0
    ri, rg = A.rms(best.x); c = A.card(best.x)
    e2, e3p, _ = P.score_grid(lambda v: ids(v, 5.0, c), L)
    at = [n for n, v, l, h in zip(A.NAMES, best.x, lo, hi) if np.isclose(v, l, rtol=1e-4) or np.isclose(v, h, rtol=1e-4)]
    return dict(id_mA=ri, gm_mS=rg, fig7b_mA=A.rms_out(best.x, 1), gm2_pct=e2, gm3p_pct=e3p, at_bound=at,
                params=dict(zip(A.NAMES, map(float, best.x))))


out = {}
for name, wgm, relax, k in VARIANTS:
    t0 = time.time()
    g, a = run_graded(wgm, relax, k), run_asm(wgm, relax, k)
    out[name] = dict(graded=g, asm=a)
    f = lambda r: (f"I_D {r['id_mA']:.3f} G_M {r['gm_mS']:.3f} 7b {r['fig7b_mA']:.2f} g_m2 {r['gm2_pct']:4.1f} "
                   f"g_m3p {r['gm3p_pct']:4.1f} bound {','.join(r['at_bound']) or '-'}")
    print(f"{name:22s} ({time.time() - t0:4.0f} s)\n   graded {f(g)}\n   ASM    {f(a)}", flush=True)
    json.dump(out, open("gcon/data/robust_d2.json", "w"), indent=1)
print("saved gcon/data/robust_d2.json")
