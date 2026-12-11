"""
gm3proc.py - g_m3 processed the way the published data were processed.

Finding (10 Dec 2026, Device 2, Fig. 6(c) of Nazir et al., IEEE TED 72(9), 2025 [P]):
  the measured G_M3 curve is a central difference of the measured G_M2 curve over +-H, not an exact derivative.
  Best H = 0.22 V: rms 0.054 S/mm/V^2 against the digitized G_M3 (exact derivative, H -> 0.02 V: rms 0.370).
  The paper's model G_M3 is processed the same way (H = 0.23 V, rms 0.009), printed-paper item 14.
  So a model's g_m3 is compared with the data only after the same processing:
      g_m3,proc(V) = [g_m2(V + H) - g_m2(V - H)] / (2 H),   H = 0.22 V [CALC, fitted to the measured curves]
  Sensitivity (DC-fit models): H 0.18 / 0.22 / 0.26 V -> graded 33.8 / 24.4 / 18.7 %, ASM 25.1 / 19.3 / 17.1 %.

Functions take I_D in A/mm on a uniform V_GS grid (V); outputs in S/mm, S/mm/V, S/mm/V^2.
"""
import numpy as np

H_PROC = 0.22          # V [CALC]: half-width that maps measured G_M2 onto measured G_M3 (rms 0.054 S/mm/V^2)


def derivs_grid(vg, i_mm, h=H_PROC):
    """g_m, g_m2, exact g_m3 and processed g_m3 on the grid vg (np.gradient, as in gcon_curves.py)."""
    g1 = np.gradient(i_mm, vg); g2 = np.gradient(g1, vg); g3 = np.gradient(g2, vg)
    g3p = (np.interp(vg + h, vg, g2, left=np.nan, right=np.nan) - np.interp(vg - h, vg, g2, left=np.nan, right=np.nan)) / (2 * h)
    return g1, g2, g3, g3p


def gm2_point(f, v, step=0.01):
    """g_m2 at V_GS = v from a callable f(v) -> I_D [A/mm], three-point second difference."""
    return (f(v + step) - 2 * f(v) + f(v - step)) / step ** 2


def gm3p_point(f, v, h=H_PROC, step=0.01):
    """Processed g_m3 at V_GS = v (central difference of g_m2 over +-h)."""
    return (gm2_point(f, v + h, step) - gm2_point(f, v - h, step)) / (2 * h)


def load_measured(L):
    """Measured g_m2, g_m3 of Fig. 6(c) [P] in the fitted window -1.5 ... +1.0 V, and their peaks."""
    G2, G3 = [L(f"fig6c_measured_{n}") for n in ("GM2", "GM3")]
    G2, G3 = [g[(g[:, 0] >= -1.5) & (g[:, 0] <= 1.0)] for g in (G2, G3)]
    return G2, G3, np.abs(G2[:, 1]).max(), np.abs(G3[:, 1]).max()


def score_grid(f_A, L, w_mm=0.075, h=H_PROC):
    """Errors (% of measured peak) of g_m2, processed g_m3 and exact g_m3 for f_A(v) -> I_D [A] at the fitted bias."""
    G2, G3, S2, S3 = load_measured(L)
    vg = np.arange(-1.5 - h - 0.05, 1.0 + h + 0.05, 0.005)
    _, g2, g3, g3p = derivs_grid(vg, np.array([f_A(v) for v in vg]) / w_mm, h)
    e = lambda g, G, S: 100 * np.sqrt(np.mean((np.interp(G[:, 0], vg, g) - G[:, 1]) ** 2)) / S
    return e(g2, G2, S2), e(g3p, G3, S3), e(g3, G3, S3)
