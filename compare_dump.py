"""compare_dump.py - our curves for every data figure of Nazir et al. 2025, saved as results/compare/<fig>.npz for the
paper-vs-ours workbook (export_compare_xlsx.py runs this once per figure, each in its own process, because device.py
fixes the device at import).
Run:  GAN_DEVICE=<1|2> python3 compare_dump.py <fig>      fig in: fig1b fig4 dev1 fig6b fig6c fig7b fig7c fig8 fig9 fig10 fig11
Nothing is fitted here except what the figure scripts themselves do (fig9.py refits the Step 11b RF extrinsics and gives
the same rf_device2.json; the file is restored afterwards). Figure scripts are run with plt.savefig disabled, so no PNG
in the repository is touched. Each figure uses exactly the model and calibration of its own figure script:
  fig1b  fermi.py, N_C = 9.5e16 cm^-3 [P, Fig. 1(b)]          fig4   charge.py, gate.py (V_OFF = -3 V) [Step 2]
  dev1   Device 1, params_device1.json (Figs. 6(a), 7(a))       fig6b  Device 2, params_device2.json (Step 8c)
  fig7b  params_device2_dibl.json (Step 11a), V_DS 0-7 V    fig6c  fig6c.py (Step 9)    fig7c  fig7c.py (Step 12a)    fig8  fig8.py (Step 12b)    fig9  fig9.py (Step 11b)
  fig10  fig10.py (Spectre hb, va/*.raw)                      fig11  fig11.py (Step 10c)
"""
import json
import os
import runpy
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.savefig = lambda *a, **k: None                    # never overwrite the repository's figures
OUT = "results/compare"
os.makedirs(OUT, exist_ok=True)
fig = sys.argv[1]
save = lambda **k: np.savez(f"{OUT}/{fig}.npz", **k)

if fig == "fig1b":
    import fermi
    NC = 9.5e16                                                     # cm^-3 [P, Fig. 1(b)]
    e = np.arange(-10, 10.0001, 0.01)
    F2 = np.array([fermi.fermi_half_paper(x) for x in e])
    d1 = np.gradient(F2, e)
    save(eta=e, n_num=NC * np.array([fermi.fermi_half_numerical(x) for x in e]), n_eq2=NC * F2,
         d1=NC * d1, d2=NC * np.gradient(d1, e))

elif fig == "fig4":
    from charge import sheet_exact, n_sub, n_mid, n_on, n_on_printed, NC
    import fermi
    import gate as g
    e = np.arange(-4, 10.0001, 0.02)
    V = np.arange(-6, 0.0001, 0.01)
    save(eta=e, exact=np.array([sheet_exact(x) for x in e]), sub=n_sub(e), mid=n_mid(e), on=n_on(e),
         on_printed=n_on_printed(e), eq2=np.array([(NC * fermi.fermi_half_paper(x)) ** (2 / 3) for x in e]),
         V=V, n_exact=np.array([g.n_exact(v)[0] for v in V]), n_total=g.n_total(V))

elif fig == "dev1":
    from access import id_ext
    params = json.load(open("params_device1.json"))
    P1 = {**params["fixed"], **params["fitted [CALIBRATE]"]}
    for k in ("n_acc_cm2", "l_sg", "l_gd"):
        P1.pop(k, None)
    m1 = lambda vg, vd: id_ext(vg, vd, **P1) * 1e3                  # mA, W = 150 um
    Vg = np.arange(-3, 3.0001, 0.01)
    I = np.array([m1(v, 10.0) for v in Vg])
    VD = np.arange(0, 10.0001, 0.1)
    fam = np.arange(-1.0, 3.0001, 0.5)
    save(Vg=Vg, I=I, gm=np.gradient(I, Vg), VD=VD, fam=fam, Iout=np.array([[m1(vg, vd) for vd in VD] for vg in fam]))

elif fig == "fig6b":
    import fit2 as f2
    p = list(json.load(open("params_device2.json"))["fitted [CALIBRATE]"].values())
    V = np.arange(-1.8, 1.0001, 0.01)
    save(V=V, I=np.array([f2.model_id(p, v, 5.0) for v in V]), G=np.array([f2.model_gm(p, v) for v in V]))

elif fig == "fig7b":
    from fit2_dibl import BASE, KEY                                 # as export_ppt_csv.py (Step 11a, DIBL from TCAD)
    from va_twin import Twin
    p = json.load(open("params_device2_dibl.json"))["fitted [CALIBRATE]"]
    t = Twin({**BASE, **{KEY[n]: v for n, v in p.items()}})
    m = np.loadtxt("paper_data/fig7b_measured.csv", delimiter=",", skiprows=3)
    vgs = np.array(sorted(set(np.round(m[:, 1], 3))))
    VD = np.arange(0, 7.0001, 0.05)                                 # the measured curves reach 7 V
    save(vgs=vgs, VD=VD, I=np.array([[t.id_ext(vg, vd) * 1e3 for vd in VD] for vg in vgs]))

elif fig == "fig6c":
    g = runpy.run_path("fig6c.py")
    save(V=g["V"], GM=g["GM"], GM2=g["GM2"], GM3=g["GM3p"], GM3x=g["GM3x"], H=g["H"])

elif fig == "fig7c":
    import fig7c as f7
    out = {"V": f7.V}
    for th in f7.TH2:
        out[f"gm_{th:.1f}"], out[f"vs_{th:.1f}"] = f7.study(th)
    save(**out)

elif fig in ("fig8", "fig9"):
    keep = open("rf_device2.json").read()
    try:
        g = runpy.run_path(f"{fig}.py")
    finally:
        open("rf_device2.json", "w").write(keep)
    if fig == "fig8":
        save(f=g["FS"], **{f"S_{v}": g["ours"][v] for v in g["VG"]})
    else:
        save(f=g["FS"], **{f"{p}_{v}": g["c"][v][p] for v in g["VG"] for p in "abcd"})

elif fig == "fig10":
    import fig10 as f10
    save(A=f10.one_tone(), B=f10.two_tone())

elif fig == "fig11":
    g = runpy.run_path("fig11.py")
    save(f=g["f"], H=g["H"], U=g["U"], rows=g["rows"])

else:
    sys.exit(f"unknown figure {fig}")
print(f"{OUT}/{fig}.npz")
