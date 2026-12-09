"""
asm_dc.py - ASM-HEMT 101.0.0 DC drain current in Python, transcribed line by line from the open-source Verilog-A
(github.com/sourabhberkeley/ASM-HEMT, vacode/asmhemt.va, 03-16-2018; Educational Community License 2.0;
(c) S. Khandelwal and IIT Kanpur). Macro and variable names follow the Verilog-A so each line can be checked.

Included: VG0 (vgmin floor), PSIS and PSID (closed form + two Newton steps, as coded), Vdsat/Vdeff, IDS with mobility
degradation (ua, ub), velocity saturation (thesat), CLM (lambda), DIBL (eta0, vdscale), subthreshold slope
(nfactor, cdscd), access resistances RDSMOD = 1 (solved self-consistently, as the circuit simulator would).
Fixed: SHMOD = 0 (Tdev = simulator temperature, 27 C), TRAPMOD = 0, GATEMOD = 0, no field plates, Vds >= 0.
SI units throughout (the code's units; note vsataccs is used in m/s although its label says cm/s).
"""
import numpy as np
from scipy.optimize import brentq

P_Q = 1.6021918e-19            # constants.h (Verilog-AMS)
P_CELSIUS0 = 273.15
KBOQ = 8.617087e-5             # asmhemt.va line 33
DOS = 3.240e17                 # line 27
EP_PSI = 0.3
EXPL_THRESHOLD, MAX_EXPL, MIN_EXPL = 80.0, 5.540622384e34, 1.804851387e-35

DEFAULTS = dict(
    l=0.25e-6, w=200e-6, nf=1, tnom=27.0, temp=27.0, tbar=2.5e-8, epsilon=10.66e-11,
    voff=-2.0, u0=170e-3, ua=0.0, ub=0.0, vsat=1.9e5, delta=2.0, at=0.0, ute=-0.5, lambda_=0.0,
    eta0=1e-9, vdscale=5.0, kt1=0.0, thesat=1.0, nfactor=0.5, cdscd=1e-3,
    gamma0i=2.12e-12, gamma1i=3.73e-12, imin=1e-15,
    rdsmod=1, vsataccs=50e3, ns0accs=5e17, ns0accd=5e17, k0accs=0.0, k0accd=0.0, kns0=0.0,
    u0accs=155e-3, u0accd=155e-3, mexpaccs=2.0, mexpaccd=2.0, rsc=1e-4, rdc=1e-4, krsc=0.0, krdc=0.0,
    ats=0.0, utes=0.0, uted=0.0, lsg=1e-6, ldg=1e-6, gdsmin=1e-12,
)


def lexp(x):
    if x > EXPL_THRESHOLD:
        return MAX_EXPL * (1.0 + x - EXPL_THRESHOLD)
    if x < -EXPL_THRESHOLD:
        return MIN_EXPL
    return np.exp(x)


def hypmax(x, xmin, c):
    return xmin + x - 0.5 * (xmin + x - np.sqrt((x - xmin) ** 2 + c))


def _ef(vg, vtv, cch, beta, alphan, alphad, g0, g1):
    """Shared body of the PSIS / PSID macros: Fermi potential ef3 for gate overdrive vg (lines 110-166, 186-233)."""
    vgop = 0.5 * vg + 0.5 * np.sqrt(vg * vg + 4.0 * EP_PSI * EP_PSI)
    vgon = vgop * alphan / np.sqrt(vgop * vgop + alphan * alphan)
    vgod = vgop * alphad / np.sqrt(vgop * vgop + alphad * alphad)
    hx = ((vgop + vtv * (1.0 - np.log(beta * vgon)) - (g0 / 3.0) * (cch * vgop) ** (2 / 3))
          / (vgop * (1.0 + vtv / vgod) + (2.0 * g0 / 3.0) * (cch * vgop) ** (2 / 3)))
    t0 = vg / (2.0 * vtv)
    if t0 < 200.0:
        t1, t2 = lexp(t0 / 4.0), lexp(-3.0 * t0 / 4.0)
        nsx = 2.0 * vtv * cch * (3.0 * t0 / 4.0 + np.log(t1 + t2)) / (1.0 / hx + (cch / DOS) * lexp(-vg / (2.0 * vtv)))
    else:
        nsx = 2.0 * vtv * cch * t0 / (1.0 / hx + (cch / DOS) * lexp(-vg / (2.0 * vtv)))
    ef = vg - nsx / cch
    if abs(ef - vg) <= 1.0e-19:
        return ef, vgop
    c23 = cch ** (2 / 3)
    for _ in range(2):                                   # ef2, ef3: two Newton steps, as coded
        vge = vg - ef
        vge = 0.5 * vge + 0.5 * np.sqrt(vge * vge + 4.0e-18)
        tg0 = ef / vtv - g0 * c23 * vge ** (2 / 3) / vtv
        tg1 = ef / vtv - g1 * c23 * vge ** (2 / 3) / vtv
        t4 = cch * vge - DOS * vtv * np.log(lexp(tg0) + 1.0) - DOS * vtv * np.log(lexp(tg1) + 1.0)
        t5 = (-cch - lexp(tg0) * DOS * (1.0 + (2 / 3) * g0 * c23 * vge ** (-1 / 3)) / (1.0 + lexp(tg0))
              - lexp(tg1) * DOS * (1.0 + (2 / 3) * g1 * c23 * vge ** (-1 / 3)) / (1.0 + lexp(tg1)))
        ef = ef - t4 / t5
    return ef, vgop


def ids_intrinsic(vgs, vds, p, out=None):
    """Intrinsic Ids (A) at intrinsic Vgs, Vds >= 0 (lines 702-773)."""
    tnom = p["tnom"] + P_CELSIUS0
    tdev = p["temp"] + P_CELSIUS0
    vdsx = np.sqrt(vds * vds + 0.01) - 0.1
    cdsc = 1.0 + p["nfactor"] + p["cdscd"] * vdsx
    vtv = KBOQ * tdev * cdsc
    voff_dibl = p["voff"] - p["eta0"] * (vdsx * p["vdscale"]) / np.sqrt(vdsx * vdsx + p["vdscale"] ** 2)
    voff_dibl_temp = voff_dibl - (tdev / tnom - 1.0) * p["kt1"]
    cg = p["epsilon"] / p["tbar"]
    # VG0
    t0 = p["l"] / (2.0 * p["w"] * P_Q * DOS * vtv * vtv)
    vgmin = voff_dibl_temp + vtv * np.log(t0 * p["imin"])
    vggmin = 0.5 * ((vgs - vgmin) + np.sqrt((vgs - vgmin) ** 2 + 1.0e-4)) + vgmin
    vg0 = vggmin - voff_dibl_temp
    # PSIS
    beta = cg / (P_Q * DOS * vtv)
    alphan, alphad, cch = np.e / beta, 1.0 / beta, cg / P_Q
    psis, vgopacc = _ef(vg0, vtv, cch, beta, alphan, alphad, p["gamma0i"], p["gamma1i"])
    # PSID
    mulf = p["u0"] * (tdev / tnom) ** p["ute"]
    vsat_t = p["vsat"] * (tdev / tnom) ** p["at"]
    e = (cg / p["epsilon"]) * abs(vg0 - psis)
    mu_eff = mulf / (1.0 + p["ua"] * e + p["ub"] * e * e)
    t0 = 2.0 * vsat_t / mu_eff
    t1 = 0.5 * vg0 + 0.5 * np.sqrt(vg0 * vg0 + 4.0 * EP_PSI * EP_PSI)
    vdsat = t0 * p["l"] * t1 / (t0 * p["l"] + t1)
    vdeff = vds * (1.0 + (vds / vdsat) ** p["delta"]) ** (-1.0 / p["delta"])
    efd, _ = _ef(vg0 - vdeff, vtv, cch, beta, alphan, alphad, p["gamma0i"], p["gamma1i"])
    psid = efd + vdeff
    psim, psisd = 0.5 * (psis + psid), psid - psis
    # IDS
    ids0 = (vg0 - psim + vtv) * psisd
    e = (cg / p["epsilon"]) * abs(vg0 - psim)
    mu_eff = mulf / (1.0 + p["ua"] * e + p["ub"] * e * e)
    geff = mu_eff * cg * p["w"] * p["nf"] / p["l"]
    geff_clm = geff * (1.0 + p["lambda_"] * (vdsx - vdeff))
    vf = np.sqrt(1.0 + p["thesat"] ** 2 * psisd * psisd)
    ids = geff_clm / vf * ids0
    if out is not None:
        out.update(vg0=vg0, psis=psis, psid=psid, vgopacc=vgopacc, vdsat=vdsat, vdeff=vdeff, tdev=tdev, tnom=tnom)
    return ids


def r_access(ids, vgopacc, p, side, tdev, tnom):
    """Rsource / Rdrain (Ohm), lines 812-839."""
    s = side == "s"
    ns0 = hypmax((p["ns0accs"] if s else p["ns0accd"]) * (1.0 - p["kns0"] * (tdev / tnom - 1.0)), 1.0, 1e-3)
    qsacc = P_Q * ns0 * (1.0 + (p["k0accs"] if s else p["k0accd"]) * vgopacc)
    isat = p["w"] * p["nf"] * qsacc * p["vsataccs"] * (tdev / tnom) ** p["ats"]
    u0a = (p["u0accs"] if s else p["u0accd"]) * (tdev / tnom) ** (p["utes"] if s else p["uted"])
    r0 = (p["lsg"] if s else p["ldg"]) / (p["w"] * p["nf"] * qsacc * u0a)
    mexp = p["mexpaccs"] if s else p["mexpaccd"]
    t1 = 1.0 - abs(ids / isat) ** mexp
    if t1 <= 0:
        return np.inf, isat
    rc = (p["rsc"] * (1 + p["krsc"] * (tdev / tnom - 1))) if s else (p["rdc"] * (1 + p["krdc"] * (tdev / tnom - 1)))
    return rc / (p["w"] * p["nf"]) + r0 / t1 ** (1.0 / mexp), isat


def ids(vgs, vds, p=None, **kw):
    """Terminal drain current (A) at external Vgs, Vds >= 0, source at 0 V; gdsmin included."""
    p = dict(DEFAULTS, **(p or {}), **kw)
    if not p["rdsmod"]:
        return ids_intrinsic(vgs, vds, p) + p["gdsmin"] * vds
    if vds == 0:
        return 0.0

    def resid(i):
        # intrinsic node voltages for a trial current i; Rs, Rd depend on i and on vgopacc at the intrinsic gate
        vgsi, vdsi = vgs, vds
        for _ in range(50):
            o = {}
            ids_intrinsic(vgsi, max(vdsi, 0.0), p, o)
            rs, _ = r_access(i, o["vgopacc"], p, "s", o["tdev"], o["tnom"])
            rd, _ = r_access(i, o["vgopacc"], p, "d", o["tdev"], o["tnom"])
            if not np.isfinite(rs + rd):
                return -i
            nvg, nvd = vgs - i * rs, vds - i * (rs + rd)
            if abs(nvg - vgsi) < 1e-13 and abs(nvd - vdsi) < 1e-13:
                break
            vgsi, vdsi = nvg, nvd
        if vdsi < 0:
            return -i
        return ids_intrinsic(vgsi, vdsi, p) + p["gdsmin"] * vdsi - i

    o = {}
    ids_intrinsic(vgs, vds, p, o)
    _, isat_s = r_access(0.0, o["vgopacc"], p, "s", o["tdev"], o["tnom"])
    hi = min(ids_intrinsic(vgs, vds, p) + p["gdsmin"] * vds, isat_s * 0.999999)
    if resid(hi) >= 0:
        return hi
    return brentq(resid, 0.0, hi, xtol=1e-18, rtol=1e-12, maxiter=200)


if __name__ == "__main__":
    vg = np.arange(-3.0, 2.0001, 0.5)
    for rd in (0, 1):
        print(f"defaults, rdsmod={rd}   Vgs = " + " ".join(f"{v:g}" for v in vg))
        for vds in (0.05, 5.0, 10.0):
            print(f"  Vds={vds:5.2f}  " + "  ".join(f"{ids(v, vds, rdsmod=rd):.5e}" for v in vg))
