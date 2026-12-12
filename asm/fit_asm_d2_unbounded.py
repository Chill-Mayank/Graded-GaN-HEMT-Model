"""
fit_asm_d2_unbounded.py - ASM-HEMT on Device 2 without the physical bounds (the sentence of GCON Sec. IV:
"Without these bounds, ASM-HEMT reaches a lower error on Device 2 ..."). 12 Dec 2026, freeze check.

Same points, weights, rms and start as fit_asm_d2.py, but U0 free (the paper fit fixes U0 = U0ACCS = 0.138 m^2/Vs [TCAD]) and
the bounds widened. Every widened parameter stops at its new limit, so the result depends on the limits chosen:
  "paper": U0 <= 3000 cm^2/Vs, VSAT, VSATACCS <= 6e5 m/s, RSC = RDC >= 2e-6 Ohm m (0.002 Ohm mm)  -> the numbers printed in GCON
  "wider": U0 <= 5000 cm^2/Vs, VSAT, VSATACCS <= 1e6 m/s, RSC >= 2e-7 Ohm m                      -> it simply goes further
Run from the repo root:  GAN_DEVICE=2 python3 asm/fit_asm_d2_unbounded.py  -> asm/asm_device2_unbounded.json
"""
import json, os, sys
import numpy as np
from scipy.optimize import least_squares
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, ROOT]; os.chdir(ROOT)
import fit_asm_d2 as A

CASES = {"paper": (0.3, 6e5, 2e-6), "wider": (0.5, 1e6, 2e-7)}     # U0 max (m^2/Vs), VSAT max (m/s), RSC min (Ohm m)
p_fit = np.array(list(json.load(open("asm/asm_device2.json"))["fitted [CALIBRATE]"].values()))
out = {}
for variant, (u_max, v_max, r_min) in CASES.items():
    tied = False
    LO, HI = np.array([f[2] for f in A.FREE], float), np.array([f[3] for f in A.FREE], float)
    for n in ("vsat", "vsataccs"):
        HI[A.NAMES.index(n)] = v_max
    LO[A.NAMES.index("rsc")] = r_min

    def card(q):
        c = A.card(q[:-1]); c["u0"] = q[-1]
        if tied:
            c["u0accs"] = c["u0accd"] = q[-1]
        return c

    def resid(q):
        c = card(q)
        r6 = [A.mid(c, v, A.VDS6) - i for v, i in A.id6]
        rg = [A.mgm(c, v) - g for v, g in A.gm6]
        return np.r_[A.W_ID * np.array(r6), A.W_GM * np.array(rg)]

    best = None
    for u_start in (0.138, 0.25):
        x0 = np.r_[np.clip(p_fit, LO * (1 + 1e-6) + 1e-12, HI * (1 - 1e-6)), u_start]
        x0[0] = p_fit[0]
        s = least_squares(resid, x0, bounds=(np.r_[LO, 0.01], np.r_[HI, u_max]), x_scale=[f[4] for f in A.FREE] + [0.05], max_nfev=600)
        best = s if best is None or s.cost < best.cost else best
    r = resid(best.x); n = len(A.id6)
    ri, rg = np.sqrt(np.mean((r[:n] / A.W_ID) ** 2)), np.sqrt(np.mean((r[n:] / A.W_GM) ** 2))
    c = card(best.x)
    at = [nm for nm, v, l, h in zip(A.NAMES + ["u0"], best.x, np.r_[LO, 0.01], np.r_[HI, u_max])
          if np.isclose(v, l, rtol=1e-4) or np.isclose(v, h, rtol=1e-4)]
    out[variant] = dict(rms_id_mA=ri, rms_gm_mS=rg, u0_cm2_per_Vs=c["u0"] * 1e4, u0accs_cm2_per_Vs=c["u0accs"] * 1e4,
                        vsat_m_per_s=c["vsat"], vsataccs_m_per_s=c["vsataccs"], rsc_ohm_mm=c["rsc"] * 1e3, at_bound=at,
                        params=dict(zip(A.NAMES + ["u0"], map(float, best.x))))
    print(f"{variant:6s} rms {ri:.3f} mA {rg:.3f} mS | U0 {c['u0']*1e4:.0f} cm2/Vs, U0ACCS {c['u0accs']*1e4:.0f} | "
          f"VSAT {c['vsat']:.3g}, VSATACCS {c['vsataccs']:.3g} m/s | RSC {c['rsc']*1e3:.4f} Ohm mm | bound {','.join(at) or '-'}")
json.dump(out, open("asm/asm_device2_unbounded.json", "w"), indent=1)
print("saved asm/asm_device2_unbounded.json")
