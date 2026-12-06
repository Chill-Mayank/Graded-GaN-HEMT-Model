"""secII_cut.py - our Sec. II TCAD (paper Figs. 1(a), 2(b): graded HEMT at V_GS = V_DS = 0) as a vertical cut at the gate
centre, for the paper-vs-ours workbook. Reads existing results only (no simulation).
Run (where h5py is installed, in the GaN_SecII folder):   python3 secII_cut.py n2 n3 n4      -> secII_<run>_cut.csv
Runs [TCAD, GaN_SecII/*_full.cmd]: n2 = Sec. II deck (gate WF 5.15 eV), n3 = n2 + gate WF 5.45 eV,
  n4 = n3 + density gradient (eQuantumPotential).
Geometry [TCAD, sde_dvs.cmd]: x vertical, GaN top at x = -0.940 um, graded 6 nm, barrier 9 nm, gate on the barrier at
  x = -0.955 um; gate centre y = 0.5 + 0.275 + 0.025 = 0.800 um.
Position on the paper's axis = 0.100 - x (um) [CALC]: it puts our barrier top at 1.055 and the GaN interface at 1.040,
  where the shading of Fig. 1(a) puts them (1.0550, 1.0458, 1.0400; extract_fig1a_2b.py).
E_F: at equilibrium eQuasiFermiPotential = 0, so E_C and E_V are already referred to E_F = 0 (checked: max |phi_n| printed).
"""
import sys
import numpy as np
import h5py

NV = {1: 2, 2: 3, 3: 4}
LAYERS = ("barrier", "graded", "channel", "buffer")
YC = 0.800


def load(path):
    f = h5py.File(path, "r")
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
    RV = {r: rverts(g[f"region_{r}"]) for r in names}
    fields = {}
    st = g["state_0"]
    for k in st:
        ds = st[k]
        if isinstance(ds, h5py.Group) and "quantity" in ds.attrs:
            r = int(ds.attrs["region"])
            if r in names and ds.attrs["location type"] == 0:
                fields.setdefault(ds.attrs["quantity"].decode(), {})[r] = ds["values"][:]
    return X, Y, names, RV, fields


def cut(D, q, yc):
    X, Y, names, RV, fields = D
    rows = {}
    for r, vals in fields[q].items():
        if names[r] not in LAYERS:
            continue
        s = abs(Y[RV[r]] - yc) < 1e-6
        for x, v in zip(X[RV[r]][s], vals[s]):
            rows.setdefault(round(float(x), 7), float(v))
    xs = np.array(sorted(rows))
    return xs, np.array([rows[x] for x in xs])


if __name__ == "__main__":
    for run in sys.argv[1:] or ["n4"]:
        D = load(f"{run}_des.tdr")
        Yall = np.unique(np.round(D[1], 7))
        yc = Yall[np.argmin(abs(Yall - YC))]
        x, n = cut(D, "eDensity", yc)
        _, ec = cut(D, "ConductionBandEnergy", yc)
        _, ev = cut(D, "ValenceBandEnergy", yc)
        _, phi = cut(D, "eQuasiFermiPotential", yc)
        _, xm = cut(D, "xMoleFraction", yc)
        pos = 0.100 - x
        keep = pos >= 0.99                                     # the paper's window is 1.00-1.08 um
        with open(f"secII_{run}_cut.csv", "w") as f:
            f.write(f"# our Sentaurus TCAD, Sec. II structure (paper Figs. 1(a), 2(b)), run {run}, V_GS = V_DS = 0, vertical cut at y = {yc:.4f} um\n")
            f.write("# position on the paper's axis = 0.100 - x (um); E_C, E_V referred to E_F = 0 (equilibrium); from secII_cut.py\n")
            f.write("position_um,eDensity_cm3,EC_eV,EV_eV,xMoleFraction\n")
            for r in zip(pos[keep], n[keep], ec[keep], ev[keep], xm[keep]):
                f.write("%.6f,%.6e,%.6f,%.6f,%.5f\n" % r)
        k = np.argmax(n)
        ns = np.trapezoid(n, x * 1e-4)
        print(f"{run}: y = {yc:.4f} um, {keep.sum()} points; n peak {n[k]:.3e} cm^-3 at {pos[k]:.5f} um; n_s {ns:.3e} cm^-2; "
              f"E_C max {ec.max():.3f} eV at {pos[np.argmax(ec)]:.5f}; E_C min {ec[pos < 1.05].min():.4f} eV; "
              f"max |phi_n| {abs(phi).max():.1e} V")
