"""
d2_extract.py - Device 2 final TCAD deck: every number the compact model takes from TCAD, read from the run outputs.

Run it in the folder that holds the outputs of run_d2.sh, or point it at another folder (read only):
    python3 d2_extract.py              # outputs in this folder
    python3 d2_extract.py <folder>     # outputs in <folder>; the results are written to the current folder
Needs numpy; the snapshot and equilibrium numbers also need h5py (skipped with a message if it is missing).
In the repo (Mac .venv) it also refits V_OFF with the model's charge equation (gate.py, two folders up, and scipy);
on the server that one step is skipped and says so.

Inputs (names written by the final decks; a missing file only skips the numbers that need it):
  n5_Equi_des.tdr        run n5, equilibrium (V_GS = V_DS = 0)
  IdVg_n8_des.plt        run n8, gate sweep -3 -> +1 V at V_DS = 0.05 V. IdVg_n6_des.plt is read in its place if n8's is
                         absent: n8 is n6 plus snapshots, same deck otherwise (their currents agree within 0.014 %)
  IdVg_n7_des.plt        run n7, gate sweep -3 -> +1 V at V_DS = 5 V (the bias of the paper's Fig. 6(b))
  n8_vg_00NN_des.tdr     run n8 snapshots, V_GS = -1.4 ... +0.4 V in 0.1 V steps (the gate voltage is read from each file)
Outputs (in the current folder): d2_numbers.json (every value with unit, run and definition) and dev2_n8_ns.csv
  (same format as docs/data/dev2_n8_ns.csv).

Definitions [TCAD unless stated]:
  Currents in A/mm: the decks use AreaFactor = 1e3 um, so a 2D current of A/um becomes A per mm of gate width.
  Cuts are vertical mesh lines (the nearest to the requested y); x is depth, positive downward, barrier top at
  x = -0.955 um (sde_dvs.cmd). n_s = integral of eDensity from the barrier top down to x = -0.85 um (barrier, grade,
  40 nm GaN and the top 50 nm of the buffer), as n8_ns.py did for the recorded numbers.
  Charge centroid: depth below the barrier top weighted by eDensity.  mu: eMobility weighted by eDensity on that cut.
  Gate centre y = 1.125 um; access cuts y = 0.80 um (source side) and 1.45 um (drain side), the middles of the
  two 0.6 um SiN spans [P, Fig. 5(b)].
  V_th, ELR: tangent at the g_m maximum, extrapolated to I_D = 0; at V_DS = 0.05 V minus V_DS/2 (extrapolation in the
  linear region [Ortiz-Conde et al., Microelectron. Reliab. 42, 583, 2002]); at 5 V without that term. g_m by
  np.gradient on the solver points.  V_GS at 1 mA/mm: log-linear between the two points that bracket it.
  DIBL shift = V_th(5 V) - V_th(0.05 V); sigma = |shift| / 4.95 V.
  V_OFF (model side): least-squares fit of the paper's charge equation (gate.n_exact, gamma = None) to log n_s at the
  seven snapshots used on 16 Nov (V_GS = -1, -0.9, -0.8, -0.7, -0.4, 0, +0.4 V); a fit to all snapshots is printed beside it.
"""
import glob
import json
import os
import re
import sys

import numpy as np

try:
    import h5py
except ImportError:
    h5py = None

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
P = lambda name: os.path.join(FOLDER, name)
W = lambda name: os.path.join(os.getcwd(), name)

X_TOP, X_STOP = -0.955, -0.85                 # um [TCAD, sde_dvs.cmd]
Y_GATE, Y_ACC = 1.125, (0.80, 1.45)           # um [TCAD, sde_dvs.cmd; P, Fig. 5(b)]
SEMI = {"channel", "graded", "barrier", "buffer"}
VDS_LIN, VDS_SAT = 0.05, 5.0                  # V [TCAD, n8 / n7 decks]
FIT_SET = (-1.0, -0.9, -0.8, -0.7, -0.4, 0.0, 0.4)   # V, the snapshots behind the recorded V_OFF (16 Nov)

# recorded values (device2.py, tcad_scripts/device2/README.md, Step 6b) and what the compact model uses them for
RECORDED = {
    "ns_gate_eq":   (2.35e12, 0.01, "rel", "n5: n_s under the gate (README)"),
    "vth_lin":      (-0.84, 0.01, "abs", "n6: V_th (ELR) at 0.05 V"),
    "v1mA_lin":     (-0.86, 0.01, "abs", "n6: 1 mA/mm"),
    "vth_sat":      (-1.22, 0.01, "abs", "n7: V_th (ELR) at 5 V (-0.84 - 0.38)"),
    "v1mA_sat":     (-1.464, 0.005, "abs", "n7: 1 mA/mm (measured -1.457 V [P, Fig. 6(b)])"),
    "dibl_shift":   (-0.38, 0.01, "abs", "DIBL_5V in device2.py"),
    "voff_fit":     (-0.63, 0.01, "abs", "V_OFF_N8 in device2.py"),
    "u_fit":        (3.32e12, 0.01, "rel", "C_g''/q fitted with V_OFF (make_figures.py)"),
    "mu_gate0":     (1380.0, 0.01, "rel", "MU_LF in device2.py (cm^2/Vs)"),
    "nacc_src":     (3.63e12, 0.01, "rel", "N_ACC in device2.py (3.6e12, mean of the two cuts)"),
    "nacc_drn":     (3.58e12, 0.01, "rel", "N_ACC in device2.py"),
    "mu_acc_src":   (1380.0, 0.01, "rel", "U0_ACC in device2.py (start value)"),
}

out = {}


def put(key, value, unit, run, src, definition):
    out[key] = dict(value=value, unit=unit, run=run, file=src, definition=definition)


def integ(y, x):
    return np.trapezoid(y, x) if hasattr(np, "trapezoid") else np.trapz(y, x)


# ------------------------------------------------------------------ readers
def read_plt(path):
    """DF-ISE xyplot -> dict of dataset name -> array (a file cut off mid-run is read up to its last full row)."""
    t = open(path).read()
    names = re.findall(r'"([^"]+)"', t[t.index("datasets"):t.index("functions")])
    body = t[t.index("Data {") + 6:]
    body = body[:body.rindex("}")] if "}" in body else body
    vals = np.array(body.split(), float)
    vals = vals[: len(vals) // len(names) * len(names)].reshape(-1, len(names))
    return {n: vals[:, i] for i, n in enumerate(names)}


def sweep(path, vds):
    """Gate sweep at the given V_DS: sorted V_GS, drain current (A/mm); the drain ramp before it is dropped."""
    d = read_plt(path)
    v, i, vd = d["gate OuterVoltage"], d["drain TotalCurrent"], d["drain OuterVoltage"]
    m = np.isclose(vd, vds, rtol=0, atol=1e-6)
    v, i = v[m], i[m]
    k = np.argsort(v)
    v, i = v[k], i[k]
    keep = np.r_[True, np.diff(v) > 1e-6]
    return v[keep], i[keep]


NV = {1: 2, 2: 3, 3: 4}


def load_tdr(path):
    """Sentaurus TDR (HDF5): vertex coordinates, semiconductor regions, vertex fields, contact voltages."""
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
        RV = {r: rverts(g[f"region_{r}"]) for r in names if names[r] in SEMI}
        fields, bias = {}, {}
        st = g["state_0"]
        for k in st:
            ds = st[k]
            if not isinstance(ds, h5py.Group) or "quantity" not in ds.attrs:
                continue
            q = ds.attrs["quantity"].decode()
            r = int(ds.attrs["region"])
            if q in ("eDensity", "eMobility") and r in RV and ds.attrs["location type"] == 0:
                fields.setdefault(q, {})[r] = ds["values"][:]
            elif q == "ContactExternalVoltage":
                bias[g[f"region_{r}"].attrs["name"].decode()] = float(ds["values"][0])
    return dict(X=X, Y=Y, RV=RV, fields=fields, bias=bias)


def cut(T, q, y):
    """Values of field q on the vertical mesh line nearest to y (semiconductor only), sorted by depth."""
    Yall = np.unique(np.round(T["Y"], 7))
    yc = float(Yall[np.argmin(abs(Yall - y))])
    rows = {}
    for r, vals in T["fields"][q].items():
        s = abs(T["Y"][T["RV"][r]] - yc) < 1e-6
        for x, v in zip(T["X"][T["RV"][r]][s], vals[s]):
            rows.setdefault(round(float(x), 7), float(v))
    xs = np.array(sorted(rows))
    return yc, xs, np.array([rows[x] for x in xs])


def column(T, y):
    """n_s (cm^-2), centroid (nm below the barrier top) and n-weighted mobility (cm^2/Vs) on the cut nearest y."""
    yc, xs, n = cut(T, "eDensity", y)
    m = xs < X_STOP
    xs, n = xs[m], n[m]
    ns = integ(n, xs * 1e-4)
    cen = integ(n * (xs - X_TOP), xs) / integ(n, xs) * 1e3
    _, xm, mu = cut(T, "eMobility", y)
    mu_w = integ(n * np.interp(xs, xm, mu), xs) / integ(n, xs)
    return dict(y=yc, ns=float(ns), centroid=float(cen), mu=float(mu_w))


# ------------------------------------------------------------------ 1. equilibrium, run n5
f = P("n5_Equi_des.tdr")
if h5py is None:
    print("h5py not installed: equilibrium and snapshot numbers skipped (TDR files need it)")
elif os.path.exists(f):
    T = load_tdr(f)
    c, a1, a2 = column(T, Y_GATE), column(T, Y_ACC[0]), column(T, Y_ACC[1])
    put("ns_gate_eq", c["ns"], "cm^-2", "n5", "n5_Equi_des.tdr", f"n_s at the gate centre (y = {c['y']:.4f} um)")
    put("ns_acc_eq", [a1["ns"], a2["ns"]], "cm^-2", "n5", "n5_Equi_des.tdr", "n_s at the access cuts y = 0.80 / 1.45 um")
else:
    print("n5_Equi_des.tdr: not found, equilibrium skipped")

# ------------------------------------------------------------------ 2. gate sweeps, runs n8 (0.05 V) and n7 (5 V)


def elr(v, i):
    g = np.gradient(i, v)
    k = int(np.argmax(g))
    return v[k] - i[k] / g[k], v[k], g[k]


def v_at(v, i, level=1e-3):
    j = np.where((i[:-1] < level) & (i[1:] >= level))[0]
    if not len(j):
        return float("nan")
    a, b = j[0], j[0] + 1
    return float(v[a] + (np.log10(level) - np.log10(i[a])) * (v[b] - v[a]) / (np.log10(i[b]) - np.log10(i[a])))


def ss_min(v, i):
    m = (i > 1e-7) & (i < 1e-3)
    s = np.diff(v[m]) / np.diff(np.log10(i[m]))
    return float(np.min(s[s > 0]) * 1e3) if (s > 0).any() else float("nan")


lin = next((n for n in ("IdVg_n8_des.plt", "IdVg_n6_des.plt") if os.path.exists(P(n))), None)
sat = "IdVg_n7_des.plt" if os.path.exists(P("IdVg_n7_des.plt")) else None
if lin:
    run = "n8" if "n8" in lin else "n6 (in place of n8)"
    v, i = sweep(P(lin), VDS_LIN)
    vt, vk, gk = elr(v, i)
    put("vth_lin", vt - VDS_LIN / 2, "V", run, lin, "ELR minus V_DS/2, V_DS = 0.05 V")
    put("v1mA_lin", v_at(v, i), "V", run, lin, "V_GS at I_D = 1 mA/mm, V_DS = 0.05 V")
    put("gm_lin", [gk * 1e3, vk], "mS/mm, V", run, lin, "g_m peak and its V_GS, V_DS = 0.05 V")
    put("ss_lin", ss_min(v, i), "mV/dec", run, lin, "minimum SS for 1e-7 < I_D < 1e-3 A/mm")
    put("vgs_range_lin", [float(v[0]), float(v[-1])], "V", run, lin, "sweep range read (a full run ends at +1 V)")
else:
    print("IdVg_n8_des.plt (or IdVg_n6_des.plt): not found, 0.05 V sweep skipped")
if sat:
    v, i = sweep(P(sat), VDS_SAT)
    vt, vk, gk = elr(v, i)
    put("vth_sat", vt, "V", "n7", sat, "ELR, V_DS = 5 V (no V_DS/2 term)")
    put("v1mA_sat", v_at(v, i), "V", "n7", sat, "V_GS at I_D = 1 mA/mm, V_DS = 5 V")
    put("gm_sat", [gk * 1e3, vk], "mS/mm, V", "n7", sat, "g_m peak and its V_GS, V_DS = 5 V")
    put("id0_sat", float(np.interp(0.0, v, i)) * 1e3, "mA/mm", "n7", sat, "I_D at V_GS = 0, V_DS = 5 V")
    put("ss_sat", ss_min(v, i), "mV/dec", "n7", sat, "minimum SS for 1e-7 < I_D < 1e-3 A/mm")
    put("vgs_range_sat", [float(v[0]), float(v[-1])], "V", "n7", sat, "sweep range read (a full run ends at +1 V)")
else:
    print("IdVg_n7_des.plt: not found, 5 V sweep skipped")
if "vth_lin" in out and "vth_sat" in out:
    sh = out["vth_sat"]["value"] - out["vth_lin"]["value"]
    put("dibl_shift", sh, "V", "n8 -> n7", f"{lin}, {sat}", "V_th(5 V) - V_th(0.05 V)")
    put("dibl_sigma", abs(sh) / (VDS_SAT - VDS_LIN), "V/V", "n8 -> n7", f"{lin}, {sat}", "|shift| / 4.95 V")

# ------------------------------------------------------------------ 3. snapshots of run n8
snaps = sorted(glob.glob(P("n8_vg_*_des.tdr"))) if h5py is not None else []
rows = []
for fn in snaps:
    T = load_tdr(fn)
    c = column(T, Y_GATE)
    rows.append((round(T["bias"]["gate"], 4), c["ns"], c["centroid"], c["mu"], os.path.basename(fn), T))
rows.sort(key=lambda r: r[0])
if rows:
    with open(W("dev2_n8_ns.csv"), "w") as fo:
        fo.write("# Device 2, our Sentaurus TCAD run n8 (= n6 + TDR snapshots), V_DS = 0.05 V: electron sheet density under the "
                 "gate centre\n# (vertical cut at y = 1.125 um, barrier top to 0.1 um below the channel; d2_extract.py) and "
                 "the depth of its centroid below the barrier top\nVGS_V,ns_cm-2,centroid_nm\n")
        for vg, ns, cen, *_ in rows:
            fo.write(f"{vg:g},{ns:.6g},{cen:.6g}\n")
    put("ns_vs_vgs", [[r[0], r[1], r[2]] for r in rows], "V, cm^-2, nm", "n8", "n8_vg_*_des.tdr",
        "n_s and centroid at the gate centre for every snapshot (also in dev2_n8_ns.csv)")
    V = np.array([r[0] for r in rows])
    N = np.array([r[1] for r in rows])
    if np.isclose(V, -0.4).any() and np.isclose(V, 0.0).any():
        s = (N[np.isclose(V, 0.0)][0] - N[np.isclose(V, -0.4)][0]) / 0.4
        put("dns_dv", s, "cm^-2/V", "n8", "n8_vg_*_des.tdr", "n_s slope from -0.4 to 0 V (C_g''/q)")
        put("d_eff", 9.5 * 8.8541878128e-14 / (1.602176634e-19 * s) * 1e7, "nm", "n8", "n8_vg_*_des.tdr",
            "eps/(q * slope) with eps_r = 9.5 [ASSUME, as the model]")
    k0 = np.where(np.isclose(V, 0.0))[0]
    if len(k0):
        r = rows[k0[0]]
        T = r[5]
        a1, a2 = column(T, Y_ACC[0]), column(T, Y_ACC[1])
        put("mu_gate0", r[3], "cm^2/Vs", "n8", r[4], "n-weighted eMobility at the gate centre, V_GS = 0")
        put("nacc_src", a1["ns"], "cm^-2", "n8", r[4], f"n_s at y = {a1['y']:.4f} um (source access), V_GS = 0")
        put("nacc_drn", a2["ns"], "cm^-2", "n8", r[4], f"n_s at y = {a2['y']:.4f} um (drain access), V_GS = 0")
        put("mu_acc_src", a1["mu"], "cm^2/Vs", "n8", r[4], "n-weighted eMobility, source access, V_GS = 0")
        put("mu_acc_drn", a2["mu"], "cm^2/Vs", "n8", r[4], "n-weighted eMobility, drain access, V_GS = 0")
    else:
        print("no snapshot at V_GS = 0: mobility and access density skipped")

    # V_OFF with the model's charge equation (repo only: needs gate.py and scipy)
    try:
        sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
        import gate as g
        from scipy.optimize import least_squares

        def fit(vv, nn):
            res = least_squares(lambda p: np.log([g.n_exact(x, p[0], p[1])[0] for x in vv]) - np.log(nn),
                                [-0.8, 3e12], x_scale=[0.3, 1e12])
            return res.x

        sel = np.array([np.isclose(V, x).any() for x in FIT_SET])
        if sel.all():
            m = np.array([np.isclose(FIT_SET, x).any() for x in V])
            vo, u = fit(V[m], N[m])
            put("voff_fit", vo, "V", "n8", "dev2_n8_ns.csv", "fit of gate.n_exact to log n_s, the 7 snapshots of 16 Nov")
            put("u_fit", u, "cm^-2/V", "n8", "dev2_n8_ns.csv", "C_g''/q from the same fit")
        if len(V) > len(FIT_SET):
            vo, u = fit(V, N)
            put("voff_fit_all", vo, "V", "n8", "dev2_n8_ns.csv", f"same fit to all {len(V)} snapshots")
            put("u_fit_all", u, "cm^-2/V", "n8", "dev2_n8_ns.csv", f"C_g''/q, all {len(V)} snapshots")
    except ImportError as e:
        print(f"V_OFF fit skipped ({e}): run this script inside the repo to refit V_OFF")
elif h5py is not None:
    print("n8_vg_*_des.tdr: no snapshots found, n_s(V_GS), mobility and access density skipped")

# ------------------------------------------------------------------ report
with open(W("d2_numbers.json"), "w") as fo:
    json.dump(out, fo, indent=1, default=float)


def fmt(v):
    if isinstance(v, list):
        return " / ".join(fmt(x) for x in v) if len(v) <= 3 else f"{len(v)} rows"
    return f"{v:.4g}"


print(f"\nDevice 2 final TCAD deck: numbers for the compact model   (folder: {FOLDER})\n")
print(f"{'key':13s} {'run':20s} {'value':>22s}  {'unit':10s} {'recorded':>10s}  check  used as")
for k, d in out.items():
    rec = RECORDED.get(k)
    chk, rs, use = "", "", ""
    if rec:
        val = d["value"]
        rs, use = f"{rec[0]:.4g}", rec[3]
        ok = abs(val - rec[0]) <= (rec[1] * abs(rec[0]) if rec[2] == "rel" else rec[1])
        chk = "same" if ok else "DIFF"
    if k == "ns_vs_vgs":
        print(f"{k:13s} {d['run']:20s} {fmt(d['value']):>22s}  {'':10s} {'':>10s}         -> dev2_n8_ns.csv")
        continue
    print(f"{k:13s} {d['run']:20s} {fmt(d['value']):>22s}  {d['unit']:10s} {rs:>10s}  {chk:5s}  {use}")
print(f"\nwrote d2_numbers.json" + (" and dev2_n8_ns.csv" if rows else "") + f" in {os.getcwd()}")
