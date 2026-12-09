"""
selfheat.py - optional self-heating for the compact-model twin [DEVIATION D8 when used; off by default], 8 Dec 2026.
The paper's model is isothermal [P]. Here, as in ASM-HEMT (SHMOD = 1, RTH0) [ASM-HEMT 101.0.0 manual]:
  T = T0 + R_th * P_D,  P_D = I_D * V_DS (DC, steady state)
  mu(T)   = mu(T0) * (T/T0)^(-A_MU)      for MULF and the access mobility U0     A_MU = 1.5 [ASSUME: GaN lattice-scattering
                                                                                  exponent, literature range 1.5-2; cite]
  v_sat(T) = v_sat(T0) * (1 - B_VS (T - T0))  for VSAT0 and VSATACC              B_VS = 3e-4 /K [ASSUME; cite]
  phi_t follows T (Twin reads TEMP).
Off by default; no reported result uses it. Both [ASSUME] values need a citation before use (REFERENCES.md).
Solved by fixed-point iteration on T. R_th = 0 returns the isothermal twin exactly.
Small-signal (RF) g_ds is the isothermal one: the thermal time constant (~us) is far below 1 GHz [standard; ASM-HEMT CTH0].
"""
from va_twin import Twin

A_MU, B_VS, T0 = 1.5, 3e-4, 300.0


class TwinSH:
    def __init__(self, c, rth=0.0):
        self.c, self.rth = dict(c), rth
        self.iso = Twin(self.c)

    def at(self, T):
        k = (T / T0) ** (-A_MU); v = max(1 - B_VS * (T - T0), 0.2)
        c = dict(self.c, TEMP=T, MULF=self.c["MULF"] * k, U0=self.c["U0"] * k,
                 VSAT0=self.c["VSAT0"] * v, VSATACC=self.c["VSATACC"] * v)
        return Twin(c)

    def id_ext(self, vg, vd, out=None):
        if self.rth == 0:
            return self.iso.id_ext(vg, vd)
        T, i = T0, self.iso.id_ext(vg, vd)
        for _ in range(30):
            Tn = T0 + self.rth * max(i, 0.0) * vd
            if abs(Tn - T) < 1e-3:
                break
            T = 0.5 * (T + Tn); i = self.at(T).id_ext(vg, vd)
        if out is not None:
            out["T"] = T
        return i
