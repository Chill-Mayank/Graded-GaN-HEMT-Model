"""
eq8_corrected.py - Eq. (8) of Nazir et al. re-derived with Gauss's law (8 Dec 2026), against the printed form.
Field zero below the electron sheet (the paper's own assumption); z down from the gate; sheet n_ch at the GaN/grade interface.
  barrier (thickness d):  eps E = -(sigma_below - q n_ch),  sigma_below = all positive bound charge below the barrier
                          = |P(x_bar)| - |P(0)| (the step at the grade top AND the grade's bulk charge)
  grade (thickness t):    drop = V_Total [P, Eqs. (5)-(6)] - q n_ch t / eps
  =>  q n_ch = C_g'' (V_G - V_OFF - E_F/q),  C_g'' = eps/(d + t),  V_OFF = phi_B/q - sigma_below d/eps - dE_C/q - V_Total
Printed (Sec. II-B): V_1 = (sigma_AlGaN - q n_ch) d/eps and V_2 = V_Total - q n_ch (d + t)/eps, which counts d twice
(-> 2d + t, printed item 13); sigma_AlGaN is not defined numerically. Taking it as the step at the grade top only
leaves out the grade's charge acting across the barrier (candidate item, 8 Dec).
Inputs: Eq. (3) in SI [P, item 2]; phi_B = 1.94 eV [P, Fig. 2(b); our Structure A TCAD]; dE_C(Al0.27GaN/GaN) = 0.447 eV
[TCAD n5: electron affinity 3.9586 - 3.5120 eV]; eps_r = 9.5 [ASSUME, as everywhere].
Run: python3 eq8_corrected.py
"""
EPS = 9.5 * 8.8541878128e-12
P = lambda x: -0.0492 * x * x - 0.0593 * x - 0.034          # C/m^2 [P, Eq. (3), SI units]
PHI_B, DEC = 1.94, 0.447


def v_total(xg, t):
    a, b = -0.0984 * (xg / t) ** 2, -0.0593 * (xg / t)       # [P, below Eq. (4)]
    return -(a * t ** 3 / 6 + b * t ** 2 / 2) / EPS          # V [P, Eq. (6)]


for name, d, t, xb, xg in (("Device 2 (grade 0 -> 0.15, barrier 0.27)", 9e-9, 6e-9, 0.27, 0.15),
                           ("Structure A (grade 0 -> 0.27, barrier 0.27)", 9e-9, 6e-9, 0.27, 0.27)):
    vt = v_total(xg, t)
    s_all = abs(P(xb)) - abs(P(0))                           # step + grade bulk charge
    s_step = abs(P(xb)) - abs(P(xg))                         # step at the grade top only
    voff = lambda s: PHI_B - s * d / EPS - DEC - vt
    print(f"{name}: V_Total {vt:.3f} V")
    print(f"   V_OFF with sigma = step only        {voff(s_step):+.3f} V   (sigma {s_step:.4f} C/m^2)")
    print(f"   V_OFF with sigma = step + grade     {voff(s_all):+.3f} V   (sigma {s_all:.4f} C/m^2)")
    print(f"   C_g''/q: printed eps/(2d+t) {EPS / (2 * d + t) / 1.602176634e-19 * 1e-4:.3e}, "
          f"Gauss eps/(d+t) {EPS / (d + t) / 1.602176634e-19 * 1e-4:.3e} cm^-2/V")
