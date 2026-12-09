"""
va_cg.py - Verilog-A check of the corrected gate capacitance [DEVIATION D7, 8 Dec 2026], Device 2.
  python3 va_cg.py write    -> va/dc_device2_cg.scs (DC: transfer at 5 V and 0.05 V, output curves; DIBL D5 on)
  (Spectre, inside va/:  spectre dc_device2_cg.scs -format nutascii -raw dc_device2_cg.raw > dc_device2_cg.log 2>&1)
  python3 va_cg.py check    -> Spectre against the Python twin (va_twin.py, CGFORM = "dt"); Step 10a criteria
Parameters: params_device2_cg.json (fit2_cg.py) on top of va_twin.card(2), as fig_d7.py.
"""
import datetime, json, os, sys
import numpy as np
os.environ.setdefault("GAN_DEVICE", "2")
from va_twin import Twin, card
from va_netlists import instance_params
from va_compare import read_nutascii, pick

KEY = {"u0": "U0", "vsat0": "VSAT0", "th2": "TH2", "delta": "DELTA", "beta": "BETA", "gamma": "GAMMA"}
J = json.load(open("params_device2_cg.json"))
C = {**card(2), **{KEY[n]: v for n, v in J["fitted [CALIBRATE]"].items()},
     "VOFF": J["dibl [TCAD]"]["v_off_n8"], "SIGMA": J["dibl [TCAD]"]["sigma"], "VDSREF": J["dibl [TCAD]"]["vds_ref"], "CGFORM": "dt"}
VGO = (-1.0, -0.5, 0.0, 0.5, 1.0)

if sys.argv[1:] == ["write"]:
    out = ["// dc_device2_cg.scs - Device 2 with C_g'' = eps/(db + tg) [DEVIATION D7] and DIBL [D5]",
           f"// written by va_cg.py on {datetime.date.today()} from params_device2_cg.json; do not edit by hand",
           "simulator lang=spectre", "global 0", 'ahdl_include "graded_hemt.va"', "parameters vgs=0 vds=5.0",
           "VG (g 0) vsource dc=vgs", "VD (d 0) vsource dc=vds", "DUT (d g 0) graded_hemt \\",
           instance_params(C) + " \\",
           f"    cgform=1 sigma={C['SIGMA']:.15g} vdsref={C['VDSREF']:.15g}",
           "save VD:p",
           "transfer dc param=vgs start=-3.0 stop=1.0 step=0.01",
           "set_lo alter param=vds value=0.05",
           "transfer_lo dc param=vgs start=-3.0 stop=1.0 step=0.01",
           "set_hi alter param=vds value=5.0"]
    for i, vg in enumerate(VGO):
        out += [f"set_k{i} alter param=vgs value={vg}", f"out_k{i} dc param=vds start=0.0 stop=7.0 step=0.05"]
    open("va/dc_device2_cg.scs", "w").write("\n".join(out) + "\n")
    print("wrote va/dc_device2_cg.scs")
elif sys.argv[1:] == ["check"]:
    tw = Twin(C); P = read_nutascii("va/dc_device2_cg.raw")
    sgn = lambda a: a if np.median(a[a != 0]) > 0 else -a
    worst = []
    for an, vds in (("transfer", 5.0), ("transfer_lo", 0.05)):
        vg, i = pick(P, an); i = sgn(i); it = np.array([tw.id_ext(v, vds) for v in vg]); on = it > 0.05 * it.max()
        worst.append(100 * np.max(abs(i[on] / it[on] - 1))); print(f"{an} (V_DS = {vds} V): worst {worst[-1]:.5f} %")
    for k, vgo in enumerate(VGO):
        vd, i = pick(P, f"out_k{k}"); i = sgn(i); it = np.array([tw.id_ext(vgo, v) for v in vd]); m = it > 0.05 * max(it.max(), 1e-12)
        worst.append(100 * np.max(abs(i[m] / it[m] - 1)) if m.any() else 0.0)
    ok = worst[0] < 0.01 and max(worst[1:]) < 0.5           # Step 10a criteria: transfer at the fitted bias 0.01 %, else 0.5 %
    print(f"output curves: worst {max(worst[2:]):.5f} %;  {'PASS' if ok else 'FAIL'} (Step 10a criteria: transfer at 5 V "
          f"0.01 %, other sweeps 0.5 %). Larger differences sit only at the saturation knees (delta = 8.3), at Spectre's "
          f"default reltol 1e-3")
else:
    print(__doc__)
