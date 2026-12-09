"""
fit2_cg.py - Device 2 with the gate capacitance corrected to C_g'' = eps/(d + t) [DEVIATION D7, printed item 13, 8 Dec 2026].
The printed eps/(2d + t) gives C_g''/q = 2.19e12 cm^-2/V; Gauss's law and our TCAD n8 give eps/(d + t) = 3.50e12 (free fit 3.32e12).
Step 1: V_OFF,n8 refitted to the TCAD n8 sheet densities (the 7 snapshots of 16 Nov, log n_s) with C_g'' fixed to eps/(d + t).
Step 2: same refit as fit2_dibl.py (data, weights, free parameters, bounds, DIBL from TCAD), with CGFORM = "dt".
Run:  GAN_DEVICE=2 python3 fit2_cg.py   -> params_device2_cg.json
"""
import json, os, time
import numpy as np
from scipy.optimize import least_squares
assert os.environ.get("GAN_DEVICE") == "2", "run as: GAN_DEVICE=2 python3 fit2_cg.py"
import fit2 as F
import fit2_dibl as D
import gate
import device2 as d2
from va_twin import Twin

Q = 1.602176634e-19
U_DT = d2.CG_DT / Q                                     # cm^-2/V, eps/(d + t) [CALC]
t = np.loadtxt("gcon/data/dev2_n8_ns_all19.csv", delimiter=",", skiprows=3)
FIT_SET = (-1.0, -0.9, -0.8, -0.7, -0.4, 0.0, 0.4)
sel = np.array([np.isclose(FIT_SET, v).any() for v in t[:, 0]])
r = least_squares(lambda p: np.log([gate.n_exact(v, p[0], U_DT)[0] for v in t[sel, 0]]) - np.log(t[sel, 1]), [-0.63], x_scale=[0.3])
VOFF_N8 = float(r.x[0])
print(f"step 1: C_g''/q = {U_DT:.4g} cm^-2/V (eps/(d+t)); V_OFF,n8 = {VOFF_N8:.4f} V [CALIBRATE to TCAD n8]; "
      f"rms log10 error {np.sqrt(np.mean(r.fun ** 2)) / np.log(10):.3f} dec")
D.BASE.update({"VOFF": VOFF_N8, "CGFORM": "dt"})        # the residuals of fit2_dibl.py read BASE through D.twin

if __name__ == "__main__":
    p0 = list(json.load(open("params_device2_dibl.json"))["fitted [CALIBRATE]"].values())
    print(f"start (printed-form values, corrected C_g''): rms I_D = {D.rms(p0)[0]:.2f} mA, G_M = {D.rms(p0)[1]:.2f} mS")
    t0 = time.time(); best = None
    sol = least_squares(D.residuals, p0, bounds=([f[2] for f in F.FREE], [f[3] for f in F.FREE]),
                        x_scale=[f[4] for f in F.FREE], max_nfev=200)
    ri, rg = D.rms(sol.x)
    print(f"step 2 fitted: rms I_D = {ri:.3f} mA, G_M = {rg:.3f} mS ({time.time() - t0:.0f} s); printed form 0.18 / 0.86")
    for (name, start, lo, hi, scale, unit, meaning), v, v0 in zip(F.FREE, sol.x, p0):
        flag = " (bound)" if np.isclose(v, lo, rtol=1e-4) or np.isclose(v, hi, rtol=1e-4) else ""
        print(f"  {meaning:36s} printed form {v0:10.4g}   corrected {v:10.4g} {unit}{flag}")
    o1 = D.rms_out(sol.x, 1)
    print(f"Fig. 7(b) check (not fitted, labels from Fig. 6(b)): {o1:.2f} mA (printed form 1.41)")
    json.dump({"source": "fit2_cg.py: Device 2, C_g'' = eps/(d + t) [DEVIATION D7]",
               "fitted [CALIBRATE]": dict(zip(F.NAMES, map(float, sol.x))),
               "dibl [TCAD]": {"v_off_n8": VOFF_N8, "sigma": D.SIGMA, "vds_ref": D.VREF}, "cgform": "dt", "u_cm2_per_V": U_DT,
               "rms": {"fig6b_ID_mA": float(ri), "fig6b_gM_mS": float(rg), "fig7b_ID_mA_labels_from_fig6b": float(o1)}},
              open("params_device2_cg.json", "w"), indent=2)
    print("saved params_device2_cg.json")
