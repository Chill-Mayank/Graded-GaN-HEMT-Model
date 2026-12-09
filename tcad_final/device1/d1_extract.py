"""
d1_extract.py - Device 1 final TCAD deck: the numbers the compact model takes from TCAD and the TCAD checks of
Figs. 6(a) and 7(a), read from the run outputs.

    python3 d1_extract.py              # outputs of the final runs (n20, n17, n18, n19, n16) in this folder
    python3 d1_extract.py <folder>     # in another folder (read only); results go to the current folder
    python3 d1_extract.py <folder> old # the earlier runs instead (n2, n13, n14, n15, n16), gate WF 6.0/6.2 eV;
                                       # n13 is then also shown shifted by +0.215 V on V_GS, the [CALC] that n17 replaces
Needs numpy; the equilibrium numbers also need h5py (skipped with a message if missing, as on the server).
Writes d1_numbers.json.

Definitions [TCAD unless stated]:
  Currents: AreaFactor = 1e3 um, so the .plt holds A/mm; device values use W = 150 um [P, Fig. 5(a)] (x 0.15).
  Cuts are vertical mesh lines nearest to y; x is depth, positive downward; grade top x = -1.12 um, GaN top -1.10 um
  (sde_dvs.cmd). Gate 1.0-1.7 um; access cuts y = 0.75 um (source side) and 3.5 um (drain side, as n2's cut).
  N_ACC: integral of eDensity over the semiconductor on the cut.  chi: ElectronAffinity at the grade top and in the
  GaN.  Grade polarization, two readings: pol_grade = q x integral of PE_Charge over the grade below its top vertex
  (the top vertex carries the surface sheet); pol_dP = P(grade top) - P(GaN) from PE_Polarization. The paper's
  Eq. (3) gives 3.16 uC/cm^2; the 29 Oct recheck recorded 3.41 uC/cm^2 without its method.
  Turn-on: V_GS where the device current reaches 10 mA at V_DS = 10 V (Table in the TCAD manual, Results B).
  g_m by np.gradient on the solver points.  Output slope: least-squares slope of I_D from V_DS = 6 to 10 V.
  n16 window: eDensity averaged over X -1.12 ... -1.02 um, Y 1.1 ... 1.6 um under the gate, x 1e-5 cm = sheet density.
"""
import json
import os
import re
import sys

import numpy as np

try:
    import h5py
except ImportError:
    h5py = None

FOLDER = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
OLD = len(sys.argv) > 2 and sys.argv[2] == "old"
P = lambda name: os.path.join(FOLDER, name)
W_MM = 0.150                                   # mm [P, Fig. 5(a)]
RUN = dict(eq="n2", tr="n13", o0="n14", o3="n15", ns="n16") if OLD else dict(eq="n20", tr="n17", o0="n18", o3="n19", ns="n16")
SHIFT = 0.215                                  # V, WF 6.2 -> 6.415 eV [CALIBRATE]

RECORDED = {   # final values and their sources; for n17 the [CALC] prediction from n13 shifted (TCAD manual, Results B)
    "nacc_drn":   (1.13e13, 0.02, "rel", "N_ACC in device1.py (n2, y = 3.5 um)"),
    "chi_top":    (3.281, 0.002, "abs", "CHI_TOP in device1.py"),
    "chi_gan":    (3.959, 0.002, "abs", "CHI_GAN in device1.py"),
    "pol_grade":  (3.41, 0.02, "rel", "3.41 behind V_OFF = -1.260 V (recheck 29 Oct, method not recorded)"),
    "pol_dP":     (3.41, 0.02, "rel", "3.41 behind V_OFF = -1.260 V (recheck 29 Oct, method not recorded)"),
    "v_10mA":     (-0.78, 0.02, "abs", "measured -0.78 V [P, Fig. 6(a)]; n13 + 0.215 V"),
    "id_0":       (39.7, 0.03, "rel", "n13 shifted 39.7 mA; measured 39.0"),
    "id_3":       (191.7, 0.03, "rel", "n13 shifted 191.7 mA; measured 151.9"),
    "gm_2p7":     (53.8, 0.03, "rel", "n13 shifted 53.8 mS; measured 32.5"),
    "n16_at0":    (3.13e12, 0.01, "rel", "n16, Step 3e"),
    "n16_at1":    (6.39e12, 0.01, "rel", "n16, Step 3e"),
    "n16_v1e11":  (-1.19, 0.01, "abs", "n16, Step 3e"),
}
out = {}


def put(key, value, unit, run, definition):
    out[key] = dict(value=value, unit=unit, run=run, definition=definition)


def integ(y, x):
    return np.trapezoid(y, x) if hasattr(np, "trapezoid") else np.trapz(y, x)


def read_plt(path):
    t = open(path).read()
    names = re.findall(r'"([^"]+)"', t[t.index("datasets"):t.index("functions")])
    body = t[t.index("Data {") + 6:]
    body = body[:body.rindex("}")] if "}" in body else body
    vals = np.array(body.split(), float)
    vals = vals[: len(vals) // len(names) * len(names)].reshape(-1, len(names))
    return {n: vals[:, i] for i, n in enumerate(names)}


def mono(x, *ys):
    k = np.argsort(x)
    x = x[k]
    keep = np.r_[True, np.diff(x) > 1e-9]
    return (x[keep],) + tuple(y[k][keep] for y in ys)


# ------------------------------------------------------------------ 1. equilibrium
NV = {1: 2, 2: 3, 3: 4}


def pol_top(path, y=3.5):
    """P_x at the grade's top vertex minus P_x in the GaN, on the cut nearest y (uC/cm^2)."""
    T = load_tdr(path)
    Yall = np.unique(np.round(T["Y"], 7))
    yc = float(Yall[np.argmin(abs(Yall - y))])
    vals = {}
    with h5py.File(path, "r") as f:
        st = f["collection/geometry_0/state_0"]
        for k in st:
            ds = st[k]
            if not isinstance(ds, h5py.Group) or ds.attrs.get("quantity", b"").decode() != "PE_Polarization":
                continue
            r = int(ds.attrs["region"])
            if r not in T["RV"]:
                continue
            p = ds["values"][:].reshape(len(T["RV"][r]), -1)[:, 0]
            s = abs(T["Y"][T["RV"][r]] - yc) < 1e-6
            vals[T["names"][r]] = (T["X"][T["RV"][r]][s], p[s])
    if "graded" not in vals or "channel" not in vals:
        return None
    xg, pg = vals["graded"]
    xc, pc = vals["channel"]
    return float((pg[np.argmin(xg)] - pc[np.argmin(xc)]) * 1e6)


def load_tdr(path, semi=("channel", "graded")):
    want = ("eDensity", "PE_Charge", "ElectronAffinity", "xMoleFraction")
    with h5py.File(path, "r") as f:
        g = f["collection/geometry_0"]
        V = g["vertex"][:]
        X, Y = V["x"], V["y"]

        def rverts(r):
            e = r["elements_0"][:]
            idx, i = [], 0
            while i < len(e):
                n = NV[int(e[i])]
                idx.extend(e[i + 1:i + 1 + n])
                i += 1 + n
            return np.unique(np.array(idx))

        names = {int(k.split("_")[1]): g[k].attrs["name"].decode()
                 for k in g if k.startswith("region_") and "material" in g[k].attrs}
        RV = {r: rverts(g[f"region_{r}"]) for r in names if names[r] in semi}
        fields = {}
        st = g["state_0"]
        for k in st:
            ds = st[k]
            if not isinstance(ds, h5py.Group) or "quantity" not in ds.attrs:
                continue
            q = ds.attrs["quantity"].decode()
            r = int(ds.attrs["region"])
            if q in want and r in RV and ds.attrs["location type"] == 0 and ds["values"].ndim == 1:
                fields.setdefault(q, {})[r] = ds["values"][:]
    return dict(X=X, Y=Y, RV=RV, names=names, fields=fields)


def cut(T, q, y, region=None):
    Yall = np.unique(np.round(T["Y"], 7))
    yc = float(Yall[np.argmin(abs(Yall - y))])
    rows = {}
    for r, vals in T["fields"][q].items():
        if region and T["names"][r] != region:
            continue
        s = abs(T["Y"][T["RV"][r]] - yc) < 1e-6
        for x, v in zip(T["X"][T["RV"][r]][s], vals[s]):
            rows.setdefault(round(float(x), 7), float(v))
    xs = np.array(sorted(rows))
    return yc, xs, np.array([rows[x] for x in xs])


f = P(f"{RUN['eq']}_Equi_des.tdr")
if h5py is None:
    print("h5py not installed: equilibrium numbers skipped")
elif not os.path.exists(f):
    print(f"{os.path.basename(f)}: not found, equilibrium skipped")
else:
    T = load_tdr(f)
    for key, y, side in (("nacc_drn", 3.5, "drain"), ("nacc_src", 0.75, "source")):
        yc, xs, n = cut(T, "eDensity", y)
        put(key, float(integ(n, xs * 1e-4)), "cm^-2", RUN["eq"], f"n_s on the {side}-side access cut, y = {yc:.4f} um")
    _, xs, chi = cut(T, "ElectronAffinity", 3.5)
    put("chi_top", float(chi[0]), "eV", RUN["eq"], f"electron affinity at the grade top (x = {xs[0]:.4f} um)")
    put("chi_gan", float(chi[-1]), "eV", RUN["eq"], f"electron affinity in the GaN (x = {xs[-1]:.4f} um)")
    _, xs, xm = cut(T, "xMoleFraction", 3.5, "graded")
    put("x_top", float(xm[0]), "-", RUN["eq"], "Al fraction at the grade's top vertex (0.4 at the surface [P])")
    _, xs, pe = cut(T, "PE_Charge", 3.5, "graded")
    m = xs > xs[0] + 1e-6
    put("pol_grade", float(integ(pe[m], xs[m] * 1e-4)) * 1.602176634e-19 * 1e6, "uC/cm^2", RUN["eq"],
        "bulk polarization charge of the grade, below its top vertex")
    put("pol_dP", (pol_top(f) or float("nan")), "uC/cm^2", RUN["eq"], "P(grade top) - P(GaN), PE_Polarization x-component")

# ------------------------------------------------------------------ 2. transfer at V_DS = 10 V
f = P(f"{RUN['tr']}_des.plt")
if os.path.exists(f):
    d = read_plt(f)
    m = np.isclose(d["drain OuterVoltage"], 10.0, atol=1e-6) & (d["time"] >= 2.0)
    v, i, tmax = mono(d["gate OuterVoltage"][m], d["drain TotalCurrent"][m] * W_MM * 1e3, d["Tmax"][m])
    variants = [(RUN["tr"], 0.0)] + ([(RUN["tr"] + " +0.215 V", SHIFT)] if OLD else [])
    for lab, sh in variants:
        vv = v + sh
        g = np.gradient(i, vv)
        j = np.where((i[:-1] < 10.0) & (i[1:] >= 10.0))[0]
        sfx = "" if sh == 0 else "_shift"
        if len(j):
            a = j[0]
            put("v_10mA" + sfx, float(vv[a] + (10.0 - i[a]) * (vv[a + 1] - vv[a]) / (i[a + 1] - i[a])), "V", lab,
                "V_GS at I_D = 10 mA, V_DS = 10 V")
        put("id_0" + sfx, float(np.interp(0.0, vv, i)), "mA", lab, "I_D at V_GS = 0, V_DS = 10 V")
        put("id_3" + sfx, float(np.interp(3.0, vv, i)), "mA", lab, "I_D at V_GS = 3 V, V_DS = 10 V")
        put("gm_2p7" + sfx, float(np.interp(2.7, vv, g)), "mS", lab, "g_m at V_GS = 2.7 V, V_DS = 10 V")
        k = int(np.argmax(g))
        put("gm_max" + sfx, [float(g[k]), float(vv[k])], "mS, V", lab, "largest g_m on the sweep and its V_GS")
    put("tmax_3", float(tmax[-1]), "K", RUN["tr"], "peak lattice temperature at the end of the sweep")
else:
    print(f"{os.path.basename(f)}: not found, transfer skipped")

# ------------------------------------------------------------------ 3. output curves at V_GS = 0 and 3 V
for key, run, vgs, t0 in (("o0", RUN["o0"], 0.0, 0.0), ("o3", RUN["o3"], 3.0, 3.0)):
    f = P(f"{run}_des.plt")
    if not os.path.exists(f):
        print(f"{os.path.basename(f)}: not found, output curve at V_GS = {vgs:g} V skipped")
        continue
    d = read_plt(f)
    m = np.isclose(d["gate OuterVoltage"], vgs, atol=1e-6) & (d["time"] >= t0)
    v, i, tm, ig = mono(d["drain OuterVoltage"][m], d["drain TotalCurrent"][m] * W_MM * 1e3, d["Tmax"][m],
                        d["gate TotalCurrent"][m])
    put(f"{key}_id", [float(np.interp(x, v, i)) for x in (1.0, 6.0, 10.0)], "mA", run,
        f"I_D at V_DS = 1 / 6 / 10 V, V_GS = {vgs:g} V")
    s = (v >= 6.0) & (v <= 10.0)
    put(f"{key}_slope", float(np.polyfit(v[s], i[s], 1)[0]), "mA/V", run, f"slope of I_D, V_DS 6-10 V, V_GS = {vgs:g} V")
    put(f"{key}_ig0", float(abs(ig[0])), "A/mm", run, f"|I_G| at V_DS = {v[0]:g} V, V_GS = {vgs:g} V")
    put(f"{key}_tmax", float(tm[-1]), "K", run, f"peak lattice temperature at V_DS = 10 V, V_GS = {vgs:g} V")

# ------------------------------------------------------------------ 4. n16: electrons under the gate at V_DS = 0
f = P(f"{RUN['ns']}_des.plt")
if os.path.exists(f):
    d = read_plt(f)
    col = [c for c in d if c.startswith("AveWindow")][0]
    v, n = mono(d["gate OuterVoltage"], d[col] * 1e-5)
    put("n16_at0", float(np.interp(0.0, v, n)), "cm^-2", RUN["ns"], "window n_s at V_GS = 0")
    put("n16_at1", float(np.interp(1.0, v, n)), "cm^-2", RUN["ns"], "window n_s at V_GS = +1 V")
    put("n16_v1e11", float(np.interp(11.0, np.log10(n), v)), "V", RUN["ns"], "V_GS where window n_s = 1e11 cm^-2")
    put("n16_slope", float((np.interp(1.0, v, n) - np.interp(0.0, v, n)) / 1.0), "cm^-2/V", RUN["ns"],
        "secant 0 to +1 V (Step 3e recorded 3.07e12, window not recorded)")
    put("n16_dndv0", float(np.interp(0.0, v, np.gradient(n, v))), "cm^-2/V", RUN["ns"], "dn_s/dV_GS at V_GS = 0")
    s = (n > 1e8) & (n < 1e11)
    put("n16_ss", float(np.min(np.diff(v[s]) / np.diff(np.log10(n[s]))) * 1e3), "mV/dec", RUN["ns"],
        "minimum subthreshold slope of window n_s, 1e8-1e11 cm^-2")
else:
    print(f"{os.path.basename(f)}: not found, n16 skipped")

# ------------------------------------------------------------------ report
with open(os.path.join(os.getcwd(), "d1_numbers.json"), "w") as fo:
    json.dump(out, fo, indent=1)


def fmt(v):
    return " / ".join(fmt(x) for x in v) if isinstance(v, list) else f"{v:.4g}"


print(f"\nDevice 1 final TCAD deck{' (earlier runs)' if OLD else ''}   (folder: {FOLDER})\n")
print(f"{'key':14s} {'run':14s} {'value':>26s}  {'unit':8s} {'recorded':>9s}  check  source of the recorded value")
for k, d in out.items():
    base = k.replace("_shift", "")
    rec = RECORDED.get(base)
    rs = chk = use = ""
    if rec and not isinstance(d["value"], list):
        ok = abs(d["value"] - rec[0]) <= (rec[1] * abs(rec[0]) if rec[2] == "rel" else rec[1])
        rs, chk, use = f"{rec[0]:.4g}", "same" if ok else "DIFF", rec[3]
    print(f"{k:14s} {d['run']:14s} {fmt(d['value']):>26s}  {d['unit']:8s} {rs:>9s}  {chk:5s}  {use}")
print(f"\nwrote d1_numbers.json in {os.getcwd()}")
