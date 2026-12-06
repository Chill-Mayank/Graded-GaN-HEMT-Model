"""ppt_figs.py - presentation figures, paper vs project, one PNG per paper figure, made from the real files.
Run from the repo root:   python3 ppt_figs.py 1a 1b 2b        (or: python3 ppt_figs.py all)   -> results/ppt_figs/*.png
Text style (2026-12-01, requested): every piece of figure text in Times New Roman, 28 pt, bold - axis labels, tick
labels, legends, panel labels and notes, including math ($...$ in bold Times). Canvases are sized so that 28 pt fits:
single-panel figures 7.6 x 6.0 in, close to the size they are shown at on the slides.
Line style for every figure: paper (model or TCAD) = blue dashed, measured = dark open symbols, project = orange solid;
the paper's axes, ranges and units (printed-unit errors corrected and noted in the caption line printed below).
Sources:
  Fig. 1(a)  paper_data/fig1a_electron_density.csv, fig1a_layers.csv [P];  results/tcad_secII/secII_n4_cut.csv [TCAD n4]
  Fig. 1(b)  paper_data/fig1b_*.csv [P];  fermi.py with N_C = 9.5e16 cm^-3 [P, Fig. 1(b)]
  Fig. 2(b)  paper_data/fig2b_EC_eV.csv, fig2b_EV_eV.csv, fig2b_inset_EC_eV.csv [P];  secII_n4_cut.csv [TCAD n4]
  Fig. 4     paper_data/fig4a_*.csv, fig4b_*.csv [P];  results/compare/fig4.npz (compare_dump.py: charge.py, gate.py)
  Figs. 6, 7 paper_data/fig6*_*.csv, fig7*_*.csv [P];  results/compare/dev1, fig6b, fig6c, fig7b, fig7c .npz
             (Device 1: params_device1.json; Device 2: params_device2.json, Fig. 7(b) params_device2_dibl.json)
  The paper's two-y-axis plots (Figs. 6(a), 6(b), 7(c)) are drawn as stacked panels sharing V_GS; same data.
  Figs. 8, 9 paper_data/fig8_*, fig9*_* [P];  results/compare/fig8.npz, fig9.npz (fig8.py / fig9.py, Step 11b)
  Fig. 10    paper_data/fig10a_*, fig10b_* [P];  results/compare/fig10.npz (fig10.py on va/hb_device1.raw,
             va/hb2_device1.raw: the full Spectre hb sweeps, 33 and 17 power points)
  Fig. 11    paper_data/fig11a_*, fig11b_* [P];  results/compare/fig11.npz (fig11.py, Step 10c)
  FOM        fom_results.json (fom.py, Step 13a): GVS80/GVS90 from the Fig. 6 g_m curves [CALC]
  RF figures with four V_GS: colour = V_GS (blue, aqua, yellow, violet; orange stays "project" elsewhere),
  measured = open symbols, paper = dashed, project = solid.
Model curves come from results/compare/<fig>.npz, the same files the Excel workbook uses; a missing file is made by
running compare_dump.py (add --fresh to remake them all).
"""
import os
import subprocess
import sys
import logging
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FixedLocator, LogLocator, NullFormatter

OUT = "results/ppt_figs"
os.makedirs(OUT, exist_ok=True)
PAPER, OURS, MEAS, INK, MUTED = "#2a78d6", "#eb6834", "#2b2b2b", "#0b0b0b", "#5f5e5a"
FS = 28                                                   # pt, every piece of figure text


def _serif():
    """Times New Roman (macOS, Windows); Liberation Serif has the same metrics where Times New Roman is missing."""
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Times New Roman", "Liberation Serif", "Times"):
        if name in have:
            return name
    return "serif"


SERIF = _serif()
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # STIX fallback has no bold for a few symbols
plt.rcParams.update({
    "font.family": "serif", "font.serif": [SERIF, "Times New Roman", "Times", "DejaVu Serif"], "font.weight": "bold",
    "font.size": FS, "axes.labelsize": FS, "axes.labelweight": "bold", "axes.titlesize": FS, "axes.titleweight": "bold",
    "legend.fontsize": FS, "xtick.labelsize": FS, "ytick.labelsize": FS, "figure.titlesize": FS,
    "figure.titleweight": "bold",
    "mathtext.fontset": "custom", "mathtext.rm": f"{SERIF}:bold", "mathtext.it": f"{SERIF}:italic:bold",
    "mathtext.bf": f"{SERIF}:bold", "mathtext.sf": f"{SERIF}:bold", "mathtext.cal": f"{SERIF}:bold",
    "mathtext.tt": f"{SERIF}:bold", "mathtext.fallback": "stix",
    "axes.linewidth": 2.0, "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.major.size": 9, "ytick.major.size": 9, "xtick.minor.size": 5, "ytick.minor.size": 5,
    "xtick.major.width": 2.0, "ytick.major.width": 2.0, "xtick.minor.width": 1.4, "ytick.minor.width": 1.4,
    "xtick.major.pad": 9, "ytick.major.pad": 9, "axes.labelpad": 8,
    "lines.linewidth": 3.0, "legend.frameon": False, "legend.handlelength": 1.6, "legend.handletextpad": 0.4,
    "legend.columnspacing": 1.0, "legend.labelspacing": 0.25, "legend.borderaxespad": 0.3, "legend.borderpad": 0.2,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
    "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "text.color": INK})
L = lambda f: np.loadtxt(f, delimiter=",", skiprows=3, ndmin=2)
SIZE = (7.6, 6.0)                                         # in, one panel
LP, LO, MS, MEW = 3.4, 2.8, 10, 2.0                       # paper dashed, project solid, marker size, marker edge


DEV = {"fig1b": 1, "fig4": 1, "dev1": 1, "fig10": 1, "fig11": 1,
       "fig6b": 2, "fig6c": 2, "fig7b": 2, "fig7c": 2, "fig8": 2, "fig9": 2}


def ours(key):
    """Our curves for one figure: results/compare/<key>.npz, made by compare_dump.py when missing (or with --fresh)."""
    path = f"results/compare/{key}.npz"
    if "--fresh" in sys.argv or not os.path.exists(path):
        subprocess.run([sys.executable, "compare_dump.py", key], check=True,
                       env={**os.environ, "GAN_DEVICE": str(DEV[key])}, stdout=subprocess.DEVNULL)
    return dict(np.load(path))


def at(xq, x, y):
    """y(x) at xq, linear, NaN outside the curve's x range [CALC]."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    o = np.argsort(x)
    x, y = x[o], y[o]
    r = np.interp(xq, x, y)
    r[(xq < x[0]) | (xq > x[-1])] = np.nan
    return r


def rms2(m, paper, ox, oy, keep=None):
    """rms of ours and of the paper's model against measured points m (x, y), on the same points (both defined)."""
    po, pp = at(m[:, 0], ox, oy), at(m[:, 0], paper[:, 0], paper[:, 1])
    w = np.isfinite(po) & np.isfinite(pp) & (np.ones(len(m), bool) if keep is None else keep)
    return np.sqrt(np.mean((po[w] - m[w, 1]) ** 2)), np.sqrt(np.mean((pp[w] - m[w, 1]) ** 2)), int(w.sum())


def h_meas(mk="o", c=MEAS):
    return plt.Line2D([], [], ls="none", marker=mk, mfc="none", mec=c, ms=MS, mew=MEW)


def h_paper(c=PAPER):
    return plt.Line2D([], [], ls="--", color=c, lw=LP)


def h_ours(c=OURS, ls="-"):
    return plt.Line2D([], [], ls=ls, color=c, lw=LO)


def key3(ax, loc, meas="Measured", paper="Paper", ours="Project", **kw):
    """Legend for the three sources (measured symbols, paper dashed, ours solid)."""
    ax.legend([h_meas(), h_paper(), h_ours()], [meas, paper, ours], loc=loc, **kw)


def note(ax, x, y, s, **kw):
    """In-figure note, same font as everything else, muted colour."""
    kw.setdefault("transform", ax.transAxes)
    kw.setdefault("color", MUTED)
    return ax.text(x, y, s, **kw)


def transfer(name, z_v, z_i, z_g, mi, pi, mg, pg, xlim, ilim, glim, glabel, cond, win_i, win_g, gunit, xticks):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.6, 8.6), sharex=True, gridspec_kw={"hspace": 0.08})
    for ax, m, p, zv, zy in ((a1, mi, pi, z_v, z_i), (a2, mg, pg, z_v, z_g)):
        ax.plot(p[:, 0], p[:, 1], ls="--", color=PAPER, lw=LP)
        ax.plot(zv, zy, color=OURS, lw=LO)
        ax.plot(m[:, 0], m[:, 1], "o", mfc="none", mec=MEAS, ms=MS - 1, mew=MEW)
    a1.set_ylim(*ilim); a2.set_ylim(*glim); a2.set_xlim(*xlim)
    a2.set_xticks(xticks)
    for ax, lim in ((a1, ilim), (a2, glim)):
        ax.set_yticks(np.linspace(lim[0], lim[1], 3))
    a1.set_ylabel(r"$I_{DS}$ (mA)"); a2.set_ylabel(glabel); a2.set_xlabel(r"$V_{GS}$ (V)")
    key3(a1, "upper left")
    note(a1, 0.97, 0.05, cond, ha="right", va="bottom")
    fig.align_ylabels([a1, a2])
    ri = rms2(mi, pi, z_v, z_i, win_i(mi[:, 0]))
    rg = rms2(mg, pg, z_v, z_g, win_g(mg[:, 0]))
    save(fig, name, "rms project / paper vs measured: I_D %.3f / %.3f mA (%d pts), g_m %.3f / %.3f %s (%d pts)"
         % (ri[0], ri[1], ri[2], rg[0], rg[1], gunit, rg[2]))


def output(name, curves, xlim, ylim, cond, win, xticks, yticks):
    """curves: list of (measured (x, y), paper (x, y), ours (x, y))."""
    fig, ax = plt.subplots(figsize=(7.6, 6.4))
    eo, ep = [], []
    for m, p, o in curves:
        ax.plot(p[:, 0], p[:, 1], ls="--", color=PAPER, lw=LP - 0.4)
        ax.plot(o[:, 0], o[:, 1], color=OURS, lw=LO - 0.4)
        ax.plot(m[:, 0], m[:, 1], "o", mfc="none", mec=MEAS, ms=MS - 2, mew=MEW - 0.4)
        po, pp = at(m[:, 0], *o.T), at(m[:, 0], *p.T)
        w = np.isfinite(po) & np.isfinite(pp) & win(m[:, 0])
        eo += list(po[w] - m[w, 1]); ep += list(pp[w] - m[w, 1])
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_xticks(xticks); ax.set_yticks(yticks)
    ax.set_xlabel(r"$V_{DS}$ (V)"); ax.set_ylabel(r"$I_{DS}$ (mA)")
    key3(ax, "lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1.4, columnspacing=0.8)
    note(ax, 0.03, 0.97, cond, ha="left", va="top")
    return fig, np.sqrt(np.mean(np.square(eo))), np.sqrt(np.mean(np.square(ep))), len(eo)


def save(fig, name, note_):
    path = f"{OUT}/{name}.png"
    fig.savefig(path)
    plt.close(fig)
    print(f"{path}\n    {note_}")


def layers(ax, ytext, labels=True, ymid=None):
    """Layer bands of the Sec. II structure from the paper's own shading (fig1a_layers.csv) [P].
    Wide bands are labelled at the top; the two thin bands (barrier, grade) get vertical labels."""
    rows = np.genfromtxt("paper_data/fig1a_layers.csv", delimiter=",", skip_header=3, dtype=None, encoding=None)
    tint = ["#e9e8e4", "#f4f3f0", "#e9e8e4", "#ffffff"]
    names = ["Gate", "AlGaN", "Graded", "GaN"]
    for (nm, a, b, _t), c, lab in zip(rows, tint, names):
        ax.axvspan(float(b), float(a), color=c, zorder=0, lw=0)
        if labels:
            narrow = float(a) - float(b) < 0.012
            y, va = (ymid, "center") if (narrow and ymid is not None) else (ytext, "top")
            ax.text((float(a) + float(b)) / 2, y, lab, ha="center", va=va, color=MUTED,
                    rotation=90 if narrow else 0, transform=ax.get_xaxis_transform())


def fig1a():
    pa = L("paper_data/fig1a_electron_density.csv")
    t = L("results/tcad_secII/secII_n4_cut.csv")
    fig, ax = plt.subplots(figsize=SIZE)
    layers(ax, 0.975)
    ax.plot(pa[:, 0], pa[:, 1], ls="--", color=PAPER, lw=LP, label="Paper (TCAD)")
    ax.plot(t[:, 0], t[:, 1] / 1e18, color=OURS, lw=LO, label="Project (Sentaurus TCAD)")
    ax.set_xlim(1.08, 1.00)
    ax.set_ylim(-0.5, 16)
    ax.set_xticks([1.08, 1.06, 1.04, 1.02, 1.00]); ax.set_yticks([0, 4, 8, 12, 16])
    ax.set_xlabel("Vertical position (µm)")
    ax.set_ylabel("Electron density\n" + r"($\times10^{18}$ cm$^{-3}$)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1)
    note(ax, 0.97, 0.55, "$V_{GS}$ = 0 V\n$V_{DS}$ = 0 V", ha="right", va="center")
    k, j = np.argmax(pa[:, 1]), np.argmax(t[:, 1])
    save(fig, "fig1a", f"peak n: paper {pa[k, 1]:.2f}e18 at {pa[k, 0]:.4f} um, project {t[j, 1] / 1e18:.2f}e18 at {t[j, 0]:.4f} um "
         "(paper's axis printed 'mm'; values are um)")


def fig1b():
    import fermi
    NC = 9.5e16                                                     # cm^-3 [P, Fig. 1(b)]
    e = np.arange(-11, 11.0001, 0.02)          # 1 unit beyond the plot so the end-point derivatives are central
    F = np.array([fermi.fermi_half_paper(x) for x in e])
    Fx = np.array([fermi.fermi_half_numerical(x) for x in e])
    d1 = np.gradient(F, e)
    d2 = np.gradient(d1, e)
    ours_ = {"n": NC * F, "d1": NC * d1, "d2": NC * d2}
    pm = L("paper_data/fig1b_numerical_markers.csv")
    pl = {"n": L("paper_data/fig1b_analytical_line.csv"), "d1": L("paper_data/fig1b_first_derivative_line.csv"),
          "d2": L("paper_data/fig1b_second_derivative_line.csv")}
    lab = {"n": r"$n$", "d1": r"$\partial n/\partial\eta_F$", "d2": r"$\partial^2 n/\partial\eta_F^2$"}
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(7.6, 8.4), sharex=True,
                                 gridspec_kw={"height_ratios": [3, 1.2], "hspace": 0.07})
    for k in ("n", "d1", "d2"):
        ax.plot(pl[k][:, 0], pl[k][:, 1], ls="--", color=PAPER, lw=LP)
        ax.plot(e, ours_[k], color=OURS, lw=LO - 0.4)
    ax.plot(pm[:, 0], pm[:, 1], "o", mfc="none", mec=MEAS, ms=MS, mew=MEW)
    for k, x, f, va in (("n", 5.0, 3.0, "bottom"), ("d1", 7.5, 0.6, "top"), ("d2", 5.0, 0.55, "top")):
        ax.text(x, np.interp(x, e, ours_[k]) * f, lab[k], ha="center", va=va)
    ax.set_yscale("log")
    ax.set_ylabel(r"$n$, derivatives (cm$^{-3}$)")
    ax.legend([h_meas(), h_paper(), h_ours()], ["Paper: numerical", "Paper: Eq. (2)", "Project: Eq. (2)"],
              loc="upper left")
    ax.set_ylim(1e12, 1e21)
    ax.yaxis.set_major_locator(FixedLocator([1e12, 1e15, 1e18, 1e21]))
    ax.yaxis.set_minor_locator(LogLocator(base=10, subs="all", numticks=20)); ax.yaxis.set_minor_formatter(NullFormatter())
    # relative difference panel [CALC]: ours at the paper's points / paper - 1
    mk = {"n": "o", "d1": "^", "d2": "s"}
    worst = {}
    for k in ("n", "d1", "d2"):
        x, y = pl[k][:, 0], pl[k][:, 1]
        r = 100 * (np.exp(np.interp(x, e, np.log(ours_[k]))) / y - 1)
        worst[k] = np.abs(r).max()
        bx.plot(x[::12], r[::12], mk[k], color=OURS, ms=6, alpha=0.85)      # every 12th digitized point
    rx = 100 * (np.exp(np.interp(pm[:, 0], e, np.log(NC * Fx))) / pm[:, 1] - 1)
    bx.plot(pm[:, 0], rx, "o", mfc="none", mec=MEAS, ms=MS - 2, mew=MEW - 0.4)
    bx.axhline(0, color=MUTED, lw=1.2)
    bx.set_ylim(-2, 2); bx.set_yticks([-2, 0, 2])
    bx.set_ylabel("Diff. (%)")
    bx.set_xlabel(r"Normalized Fermi level $\eta_F$")
    bx.set_xlim(-10, 10)
    bx.set_xticks([-10, -5, 0, 5, 10])
    fig.align_ylabels([ax, bx])
    save(fig, "fig1b", "max |project/paper - 1|: n %.2f %%, first derivative %.2f %%, second %.2f %%; markers %.2f %%"
         % (worst["n"], worst["d1"], worst["d2"], np.abs(rx).max()))


def fig2b():
    ec, ev, ins = L("paper_data/fig2b_EC_eV.csv"), L("paper_data/fig2b_EV_eV.csv"), L("paper_data/fig2b_inset_EC_eV.csv")
    t = L("results/tcad_secII/secII_n4_cut.csv")
    fig, ax = plt.subplots(figsize=(7.6, 6.6))
    layers(ax, 0.985, ymid=0.41)
    ax.axhline(0, color=MUTED, lw=1.4, ls=":")
    for p, k in ((ec, 2), (ev, 3)):
        ax.plot(p[:, 0], p[:, 1], ls="--", color=PAPER, lw=LP)
        ax.plot(t[:, 0], t[:, k], color=OURS, lw=LO - 0.4)
    ax.text(1.008, 1.45, r"$E_C$", ha="left", va="bottom")
    ax.text(1.008, -2.6, r"$E_V$", ha="left", va="top")
    ax.text(1.008, 0.08, r"$E_F$", ha="left", va="bottom", color=MUTED)
    ax.set_xlim(1.08, 1.00); ax.set_ylim(-4, 2.6)
    ax.set_xticks([1.08, 1.06, 1.04, 1.02, 1.00]); ax.set_yticks([-4, -2, 0, 2])
    ax.set_xlabel("Vertical position (µm)"); ax.set_ylabel("Energy (eV)")
    ax.legend([h_paper(), h_ours()], ["Paper (TCAD)", "Project (Sentaurus TCAD)"], loc="lower center",
              bbox_to_anchor=(0.5, 1.0), ncol=1)
    ia = ax.inset_axes([0.58, 0.38, 0.27, 0.19])
    ia.axhline(0, color=MUTED, lw=1.2, ls=":")
    ia.plot(ins[:, 0], ins[:, 1], ls="--", color=PAPER, lw=LP - 0.6)
    ia.plot(t[:, 0], t[:, 2], color=OURS, lw=LO - 0.6)
    ia.set_xlim(1.045, 1.035); ia.set_ylim(-0.12, 0.15)
    ia.set_xticks([1.045, 1.035]); ia.set_yticks([-0.1, 0.1])
    ia.tick_params(length=5, width=1.4, pad=4, top=False, right=False, labelleft=False, labelright=True)
    ia.yaxis.set_ticks_position("right")
    ia.set_facecolor("white")
    for s in ia.spines.values():
        s.set_linewidth(1.6)
    ax.indicate_inset_zoom(ia, edgecolor=MUTED, alpha=0.8, lw=1.2)
    w = t[:, 0] < 1.05
    save(fig, "fig2b", "E_C max: paper %.3f, project %.3f eV; channel E_C min: paper %.4f, project %.4f eV; E_F = 0 (equilibrium)"
         % (ec[:, 1].max(), t[:, 2].max(), ins[:, 1].min(), t[w, 2].min()))


def fig4a():
    z = ours("fig4")
    e = z["eta"]
    P = {k: L(f"paper_data/fig4a_{k}.csv") for k in ("numerical", "analytical", "off", "middle", "deep_on")}
    fig, ax = plt.subplots(figsize=SIZE)
    for k in ("analytical", "off", "middle", "deep_on"):
        ax.plot(P[k][:, 0], P[k][:, 1], ls="--", color=PAPER, lw=LP)
    for k in ("exact", "sub", "mid", "on"):
        ax.plot(e, z[k], color=OURS, lw=LO - 0.4)
    ax.plot(P["numerical"][:, 0], P["numerical"][:, 1], "o", mfc="none", mec=MEAS, ms=MS, mew=MEW)
    ax.set_yscale("log")
    ax.set_xlim(-4, 10); ax.set_ylim(1e10, 1e16)
    ax.set_xticks([-4, 0, 4, 8])
    ax.yaxis.set_major_locator(FixedLocator([1e10, 1e12, 1e14, 1e16]))
    ax.yaxis.set_minor_locator(LogLocator(base=10, subs="all", numticks=20)); ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel(r"Normalized Fermi level $\eta_F$"); ax.set_ylabel(r"Sheet density $n$ (cm$^{-2}$)")
    box = dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9)
    arrow = dict(arrowstyle="-|>", color=MUTED, lw=1.6, shrinkA=2, shrinkB=3, mutation_scale=18)
    ax.annotate("OFF (9)", xy=(7.0, np.interp(7.0, e, z["sub"])), xytext=(4.6, 1.2e15), ha="center", va="center",
                bbox=box, arrowprops=arrow)
    ax.annotate("Middle (13)", xy=(-3.0, np.interp(-3.0, e, z["mid"])), xytext=(-1.0, 2.2e14), ha="center",
                va="center", bbox=box, arrowprops=arrow)
    ax.annotate("Deep ON (10)", xy=(1.0, np.interp(1.0, e, z["on"])), xytext=(4.2, 2.0e11), ha="center",
                va="center", bbox=box, arrowprops=arrow)
    ax.annotate("Numerical", xy=(-2.0, np.interp(-2.0, e, z["exact"])), xytext=(-1.6, 2.2e10), ha="center",
                va="center", bbox=box, arrowprops=arrow)
    ax.legend([h_meas(), h_paper(), h_ours()], ["Paper: numerical", "Paper: analytical", "Project"],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1)
    r = lambda k, q: 100 * np.sqrt(np.mean((np.exp(np.interp(P[k][:, 0], e, np.log(z[q]))) / P[k][:, 1] - 1) ** 2))
    save(fig, "fig4a", "rms project/paper - 1: numerical %.2f %%, analytical %.2f %%, OFF %.2f %%, middle %.2f %%, deep ON %.2f %%"
         % (r("numerical", "exact"), r("analytical", "exact"), r("off", "sub"), r("middle", "mid"), r("deep_on", "on")))


def fig4b():
    z = ours("fig4")
    bm, bl = L("paper_data/fig4b_markers.csv"), L("paper_data/fig4b_line.csv")
    fig, ax = plt.subplots(figsize=SIZE)
    ax.plot(bl[:, 0], bl[:, 1], ls="--", color=PAPER, lw=LP, label="Paper: Eq. (15)")
    ax.plot(bm[:, 0], bm[:, 1], "o", mfc="none", mec=MEAS, ms=MS, mew=MEW, label="Paper: numerical")
    ax.plot(z["V"], z["n_total"], color=OURS, lw=LO, label="Project: Eq. (15)")
    ax.plot(z["V"], z["n_exact"], color=OURS, lw=LO - 0.4, ls=":", label="Project: numerical")
    ax.set_yscale("log")
    ax.set_xlim(-6, 0); ax.set_ylim(1e-2, 1e14)
    ax.set_xticks([-6, -4, -2, 0])
    ax.yaxis.set_major_locator(FixedLocator([1e-2, 1e2, 1e6, 1e10, 1e14]))
    ax.yaxis.set_minor_locator(FixedLocator([10.0 ** k for k in range(-2, 15)])); ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel(r"$V_{GS}$ (V)"); ax.set_ylabel(r"$n_{total}$ (cm$^{-2}$)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=1.4, columnspacing=0.8)
    note(ax, 0.03, 0.96, r"$V_{OFF}$ = −3 V", ha="left", va="top")
    w = (bm[:, 0] >= -2.5) & (bm[:, 0] <= 0)
    rm = 100 * np.sqrt(np.mean((np.exp(np.interp(bm[w, 0], z["V"], np.log(z["n_exact"]))) / bm[w, 1] - 1) ** 2))
    pos = z["n_total"] > 0                        # our closed form dips to -0.075 cm^-2 below V_GS = -4.46 V: not drawable on log
    v0 = z["V"][pos].min()
    q = bl[:, 0] >= v0
    rl = 100 * np.sqrt(np.mean((np.exp(np.interp(bl[q, 0], z["V"][pos], np.log(z["n_total"][pos]))) / bl[q, 1] - 1) ** 2))
    qq = q & (bl[:, 0] >= -2.5)
    r2 = 100 * np.sqrt(np.mean((np.exp(np.interp(bl[qq, 0], z["V"][pos], np.log(z["n_total"][pos]))) / bl[qq, 1] - 1) ** 2))
    save(fig, "fig4b", "rms project/paper - 1: numerical vs markers (V_GS -2.5...0 V) %.2f %%; closed form vs line %.1f %% "
         "(V_GS > %.2f V), %.2f %% (V_GS -2.5...0 V); project <= 0 below %.2f V (not drawn on log axis)" % (rm, rl, v0, r2, v0))


def fig6a():
    z = ours("dev1")
    p = lambda n: L(f"paper_data/fig6a_{n}.csv")
    transfer("fig6a", z["Vg"], z["I"], z["gm"], p("measured_ID"), p("paper_model_ID"), p("measured_gm"), p("paper_model_gm"),
             (-3, 3), (0, 160), (0, 50), r"$g_m$ (mS)", "$V_{DS}$ = 10 V", lambda v: v > -1.4,
             lambda v: (v > -1.4) & (v < 2.95), "mS", [-3, -2, -1, 0, 1, 2, 3])


def fig6b():
    z = ours("fig6b")
    p = lambda n: L(f"paper_data/fig6b_{n}.csv")
    transfer("fig6b", z["V"], z["I"], z["G"] / 0.075, p("measured_ID"), p("paper_model_ID"), p("measured_gm"),
             p("paper_model_gm"), (-3, 1), (0, 80), (0, 500), r"$G_M$ (mS/mm)", "$V_{DS}$ = 5 V",
             lambda v: v > -1.5, lambda v: v > -1.5, "mS/mm", [-3, -2, -1, 0, 1])


def fig6c():
    z = ours("fig6c")
    fig, axs = plt.subplots(3, 1, figsize=(7.6, 11.0), sharex=True, gridspec_kw={"hspace": 0.08})
    lab = {"GM": (r"$G_M$" + "\n(S/mm)", (-0.05, 0.75), [0, 0.3, 0.6]),
           "GM2": (r"$G_{M2}$" + "\n(S/mm/V)", (-0.4, 1.3), [0, 0.5, 1.0]),
           "GM3": (r"$G_{M3}$" + "\n" + r"(S/mm/V$^2$)", (-2.6, 2.8), [-2, 0, 2])}
    note_ = []
    for ax, k in zip(axs, ("GM", "GM2", "GM3")):
        m, p = L(f"paper_data/fig6c_measured_{k}.csv"), L(f"paper_data/fig6c_paper_model_{k}.csv")
        ax.axhline(0, color=MUTED, lw=1.2)
        ax.plot(p[:, 0], p[:, 1], ls="--", color=PAPER, lw=LP)
        ax.plot(z["V"], z[k], color=OURS, lw=LO)
        ax.plot(m[:, 0], m[:, 1], "o", mfc="none", mec=MEAS, ms=MS - 2, mew=MEW - 0.4)
        ax.set_ylabel(lab[k][0]); ax.set_ylim(*lab[k][1]); ax.set_yticks(lab[k][2])
        r = rms2(m, p, z["V"], z[k], (m[:, 0] >= -1.8) & (m[:, 0] <= 1.0))
        note_.append("%s %.4f / %.4f" % (k, r[0], r[1]))
    axs[-1].set_xlim(-3, 1); axs[-1].set_xticks([-3, -2, -1, 0, 1]); axs[-1].set_xlabel(r"$V_{GS}$ (V)")
    key3(axs[0], "lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1.4, columnspacing=0.8)
    note(axs[0], 0.03, 0.92, "$V_{DS}$ = 5 V", ha="left", va="top")
    fig.align_ylabels(axs)
    save(fig, "fig6c", "rms project / paper vs measured (-1.8 <= V_GS <= 1 V, per mm): " + ", ".join(note_))


def fig7a():
    z = ours("dev1")
    om, op = L("paper_data/fig7a_measured.csv"), L("paper_data/fig7a_paper_model.csv")
    curves = []
    for k, vg in enumerate(z["fam"]):
        mm, pp = om[np.isclose(om[:, 0], vg)][:, 1:], op[np.isclose(op[:, 0], vg)][:, 1:]
        curves.append((mm, pp, np.c_[z["VD"], z["Iout"][k]]))
    fig, ro, rp, n = output("fig7a", curves, (0, 10), (0, 200), "$V_{GS}$ = −1 to 3 V, step 0.5 V", lambda v: v > 0,
                            [0, 2, 4, 6, 8, 10], [0, 50, 100, 150, 200])
    save(fig, "fig7a", "rms project / paper vs measured, all 9 curves (V_DS > 0): %.3f / %.3f mA (%d pts)" % (ro, rp, n))


def fig7b():
    z = ours("fig7b")
    om, op = L("paper_data/fig7b_measured.csv"), L("paper_data/fig7b_paper_model.csv")
    curves = []
    for k, vg in enumerate(z["vgs"]):
        mm = om[np.isclose(om[:, 1], vg, atol=6e-4)][:, 2:]
        pp = op[np.isclose(op[:, 1], vg, atol=6e-4)][:, 2:]
        curves.append((mm, pp, np.c_[z["VD"], z["I"][k]]))
    fig, ro, rp, n = output("fig7b", curves, (0, 7), (0, 75),
                            ("$V_{GS}$ = %.2f to %.2f V" % (z["vgs"].min(), z["vgs"].max())).replace("-", "−"), lambda v: v > 0.05,
                            [0, 1, 2, 3, 4, 5, 6, 7], [0, 25, 50, 75])
    save(fig, "fig7b", "rms project / paper vs measured, all 14 curves (V_DS > 0.05 V): %.3f / %.3f mA (%d pts); "
         "V_GS per curve from the paper's Fig. 6(b) line [ASSUME]" % (ro, rp, n))


def fig7c():
    z = ours("fig7c")
    TH = (0.1, 0.2, 0.3, 0.4, 0.5)
    seq = ["#9cc3ee", "#5f9fe3", "#2a78d6", "#1d58a3", "#103a6e"]       # one hue, light -> dark = theta_SAT2 0.1 -> 0.5
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.6, 8.8), sharex=True, gridspec_kw={"hspace": 0.08})
    note_ = []
    for th, c in zip(TH, seq):
        g, v = L(f"paper_data/fig7c_paper_model_GM_th2_{th:.1f}.csv"), L(f"paper_data/fig7c_paper_model_VSAT_th2_{th:.1f}.csv")
        a1.plot(g[:, 0], g[:, 1], ls="--", color=c, lw=LP - 0.6)
        a1.plot(z["V"], z[f"gm_{th:.1f}"], color=c, lw=LO - 0.6)
        a2.plot(v[:, 0], v[:, 1], ls="--", color=c, lw=LP - 0.6)
        a2.plot(z["V"], z[f"vs_{th:.1f}"], color=c, lw=LO - 0.6)
        eg = at(g[:, 0], z["V"], z[f"gm_{th:.1f}"]) - g[:, 1]
        ev = at(v[:, 0], z["V"], z[f"vs_{th:.1f}"]) - v[:, 1]
        note_.append("%.1f: %.1f mS/mm, %.1f km/s" % (th, np.sqrt(np.nanmean(eg ** 2)), np.sqrt(np.nanmean(ev ** 2))))
    a1.set_ylabel(r"$G_M$ (mS/mm)"); a2.set_ylabel(r"$V_{SAT}$ (km/s)"); a2.set_xlabel(r"$V_{GS}$ (V)")
    a1.set_ylim(0, 700); a2.set_ylim(0, 600); a2.set_xlim(-3, 1)
    a1.set_yticks([0, 300, 600]); a2.set_yticks([0, 250, 500]); a2.set_xticks([-3, -2, -1, 0, 1])
    h = [plt.Line2D([], [], color=c, lw=4) for c in seq]
    a1.legend(h, [rf"$\theta_{{SAT2}}$ = {t:.1f}" for t in TH], loc="upper left", ncol=2, handlelength=1.0,
              columnspacing=0.8)
    a2.legend([h_paper(MUTED), h_ours(MUTED)], ["Paper", "Project"], loc="upper right")
    fig.align_ylabels([a1, a2])
    save(fig, "fig7c", "rms project vs paper by theta_SAT2: " + "; ".join(note_))


VGS_C = {-3: "#2a78d6", -2: "#1baf7a", -1: "#eda100", 0: "#6250d6"}    # validated set (CVD, adjacent pairs)


def vgs_key(fig, y=1.0, extra=True):
    """Shared legend: V_GS colours on the first row, then the source styles."""
    h = [plt.Line2D([], [], color=c, lw=5) for c in VGS_C.values()]
    lab = [f"$V_{{GS}}$ = {v} V".replace("-", "−") for v in VGS_C]
    if extra:
        h += [h_meas(c=MUTED), h_paper(MUTED), h_ours(MUTED)]
        lab += ["Measured", "Paper", "Project"]
        fig.legend(h[:4], lab[:4], loc="lower center", bbox_to_anchor=(0.5, y + 0.045), ncol=4, handlelength=1.2,
                   columnspacing=1.2)
        fig.legend(h[4:], lab[4:], loc="lower center", bbox_to_anchor=(0.5, y), ncol=3, handlelength=1.6,
                   columnspacing=1.2)
    else:
        fig.legend(h, lab, loc="lower center", bbox_to_anchor=(0.5, y), ncol=4)


def smith(ax):
    """Smith-chart grid: constant-r circles and constant-x arcs, clipped to |G| <= 1."""
    t = np.linspace(0, 2 * np.pi, 400)
    clip = plt.Circle((0, 0), 1, transform=ax.transData)
    ax.plot(np.cos(t), np.sin(t), color=INK, lw=1.6)
    ax.plot([-1, 1], [0, 0], color="#bdbcb7", lw=0.9)
    for r in (0.2, 0.5, 1, 2, 5):
        ax.plot(r / (1 + r) + np.cos(t) / (1 + r), np.sin(t) / (1 + r), color="#d3d2cd", lw=0.9)
    for x in (0.2, 0.5, 1, 2, 5):
        for sgn in (1, -1):
            ln, = ax.plot(1 + np.cos(t) / x, sgn / x + np.sin(t) / x, color="#d3d2cd", lw=0.9)
            ln.set_clip_path(clip)
    for x, lab in ((0.5, "0.5j"), (1, "1.0j"), (2, "2.0j")):
        g = (1j * x - 1) / (1j * x + 1)
        for sg in (1, -1):
            ax.text(1.2 * g.real, 1.2 * sg * g.imag, lab if sg > 0 else "−" + lab, color=MUTED,
                    ha="center", va="center")
    ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.3, 1.3)


def polar(ax, rings):
    """Polar grid (as the paper's S12, S21 panels): rings and 20-degree spokes."""
    R = rings[-1]
    t = np.linspace(0, 2 * np.pi, 400)
    for r in rings:
        ax.plot(r * np.cos(t), r * np.sin(t), color=INK if r == R else "#d3d2cd", lw=1.6 if r == R else 0.9)
        ax.text(r * np.cos(np.radians(-60)), r * np.sin(np.radians(-60)), f"{r:g}", color=MUTED,
                ha="center", va="center", bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.8))
    for a in range(0, 360, 20):
        c, s_ = np.cos(np.radians(a)), np.sin(np.radians(a))
        ax.plot([0, R * c], [0, R * s_], color="#e3e2de", lw=0.8)
        if a % 90 == 0:
            ax.text(1.2 * R * c, 1.2 * R * s_, f"{a}°", color=MUTED, ha="center", va="center")
    ax.set_xlim(-1.32 * R, 1.32 * R); ax.set_ylim(-1.32 * R, 1.32 * R)


def fig8():
    z = ours("fig8")
    IDX = {"S11": ((0, 0), smith, None), "S12": ((0, 1), polar, (0.2, 0.4, 0.6)),
           "S21": ((1, 0), polar, (1, 2, 3)), "S22": ((1, 1), smith, None)}
    fig, axs = plt.subplots(2, 2, figsize=(14, 14.4), gridspec_kw={"hspace": 0.1, "wspace": 0.06})
    note_ = []
    for ax, (q, ((i, j), grid, rings)) in zip(axs.ravel(), IDX.items()):
        grid(ax) if rings is None else grid(ax, rings)
        do, dp = [], []
        for v, c in VGS_C.items():
            m, p = L(f"paper_data/fig8_measured_{q}_VGS{v}.csv"), L(f"paper_data/fig8_paper_model_{q}_VGS{v}.csv")
            so = z[f"S_{v}"][:, i, j]
            ax.plot(p[:, 0], p[:, 1], ls="--", color=c, lw=LP - 0.6)
            ax.plot(so.real, so.imag, color=c, lw=LO - 0.6)
            ax.plot(m[:, 0], m[:, 1], "o", mfc="none", mec=c, ms=MS - 3, mew=MEW - 0.4)
            cp = p[:, 0] + 1j * p[:, 1]
            for pt in m[:, 0] + 1j * m[:, 1]:
                do.append(abs(so - pt).min()); dp.append(abs(cp - pt).min())
        ax.set_aspect("equal"); ax.axis("off")
        ax.text(0.0, 1.0, q.replace("S", "$S_{") + "}$", transform=ax.transAxes, va="top")
        note_.append(f"{q} {np.mean(do):.3f} / {np.mean(dp):.3f}")
    fig.subplots_adjust(top=0.88, bottom=0.06)
    vgs_key(fig, y=0.885)
    fig.text(0.5, 0.03, "Device 2, $V_{DS}$ = 3 V, 1–110 GHz", ha="center", color=MUTED)
    save(fig, "fig8", "mean distance to nearest curve point, project / paper: " + ", ".join(note_))


def fig9():
    z = ours("fig9")
    fz = z["f"] / 1e9
    PN = [("a", "S21_dB", r"$|S_{21}|$ (dB)", (-48, 16), [-40, -20, 0]),
          ("b", "gm_mS", r"$g_m$ (mS)", (-3, 34), [0, 10, 20, 30]),
          ("c", "gds_mS", r"$g_{ds}$ (mS)", (-1, 12), [0, 5, 10]),
          ("d", "H21_dB", r"$H_{21}$ (dB)", (-18, 45), [-15, 0, 15, 30, 45])]
    fig, axs = plt.subplots(2, 2, figsize=(14, 10.8), sharex=True, gridspec_kw={"hspace": 0.1, "wspace": 0.3})
    note_ = []
    for ax, (p_, q, lab, yl, yt) in zip(axs.ravel(), PN):
        eo, ep = [], []
        for v, c in VGS_C.items():
            m, p = L(f"paper_data/fig9{p_}_measured_{q}_VGS{v}.csv"), L(f"paper_data/fig9{p_}_paper_model_{q}_VGS{v}.csv")
            ok = not (p_ == "d" and v == -3)
            ax.plot(p[:, 0], p[:, 1], ls="--", color=c, lw=LP - 0.8)
            if ok:
                ax.plot(fz, z[f"{p_}_{v}"], color=c, lw=LO - 0.6)
                lo = np.interp(np.log(m[:, 0]), np.log(fz), z[f"{p_}_{v}"])
                lp = np.interp(np.log(m[:, 0]), np.log(p[:, 0]), p[:, 1], left=np.nan, right=np.nan)
                w = np.isfinite(lp) & (m[:, 0] >= fz.min()) & (m[:, 0] <= fz.max())
                eo += list(lo[w] - m[w, 1]); ep += list(lp[w] - m[w, 1])
            ax.plot(m[:, 0], m[:, 1], "o", mfc="none", mec=c, ms=MS - 4, mew=MEW - 0.6)
        ax.set_xscale("log"); ax.set_xlim(1, 110); ax.set_ylim(*yl); ax.set_yticks(yt)
        ax.set_ylabel(lab)
        ax.text(0.03, 0.96, f"({p_})", transform=ax.transAxes, va="top")
        note_.append(f"({p_}) {np.sqrt(np.mean(np.square(eo))):.2f} / {np.sqrt(np.mean(np.square(ep))):.2f}")
    for ax in axs[1]:
        ax.set_xlabel("Frequency (GHz)")
        ax.set_xticks([1, 10, 100]); ax.set_xticklabels(["1", "10", "100"])
    note(axs[1, 1], 0.97, 0.96, "Project at −3 V\nnot shown", ha="right", va="top")
    fig.align_ylabels(axs[:, 0]); fig.align_ylabels(axs[:, 1])
    vgs_key(fig, y=0.9)
    fig.text(0.5, 0.0, "Device 2, $V_{DS}$ = 3 V", ha="center", color=MUTED)
    save(fig, "fig9", "rms project / paper vs measured, all V_GS pooled ((d) without -3 V): " + ", ".join(note_)
         + "  [dB, mS, mS, dB]")


def fig11a():
    """Current gain |H21| only (kept simple for the slides); U is still compared and printed, not drawn."""
    z = ours("fig11")
    fz = z["f"] / 1e9
    fig, ax = plt.subplots(figsize=SIZE)
    note_ = []
    for q, oy, draw in (("H21_dB", 20 * np.log10(z["H"]), True), ("U_dB", 10 * np.log10(z["U"]), False)):
        m, p = L(f"paper_data/fig11a_measured_{q}.csv"), L(f"paper_data/fig11a_paper_model_{q}.csv")
        if draw:
            ax.plot(p[:, 0], p[:, 1], ls="--", color=PAPER, lw=LP)
            ax.plot(fz, oy, color=OURS, lw=LO)
            ax.plot(m[:, 0], m[:, 1], "o", mfc="none", mec=MEAS, ms=MS, mew=MEW)
        r = rms2(np.c_[np.log(m[:, 0]), m[:, 1]], np.c_[np.log(p[:, 0]), p[:, 1]], np.log(fz), oy)
        note_.append(f"{q} {r[0]:.2f} / {r[1]:.2f} dB")
    ax.set_xscale("log"); ax.set_xlim(1, 40); ax.set_ylim(0, 32)
    ax.set_xticks([1, 10, 40]); ax.set_xticklabels(["1", "10", "40"]); ax.set_yticks([0, 10, 20, 30])
    ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel(r"Current gain $|H_{21}|$ (dB)")
    key3(ax, "upper right")
    note(ax, 0.04, 0.05, "$V_{GS}$ = 0 V\n$V_{DS}$ = 10 V", ha="left", va="bottom")
    save(fig, "fig11a", "rms project / paper vs measured: " + ", ".join(note_) + " (U compared, not drawn)")


def fig11b():
    z = ours("fig11")
    rw = z["rows"]
    fig, ax = plt.subplots(figsize=SIZE)
    note_ = []
    for q, k, mk in (("fT_GHz", 1, "o"), ("fMAX_GHz", 2, "s")):
        m, p = L(f"paper_data/fig11b_measured_{q}.csv"), L(f"paper_data/fig11b_paper_model_{q}.csv")
        ax.plot(p[:, 0], p[:, 1], ls="--", color=PAPER, lw=LP)
        ax.plot(rw[:, 0], rw[:, k], color=OURS, lw=LO)
        ax.plot(m[:, 0], m[:, 1], mk, mfc="none", mec=MEAS, ms=MS, mew=MEW)
        r = rms2(m, p, rw[:, 0], rw[:, k])
        note_.append(f"{q} {r[0]:.2f} / {r[1]:.2f} GHz (max project {rw[:, k].max():.1f}, measured {m[:, 1].max():.1f})")
    ax.set_xlim(0, 620); ax.set_ylim(0, 80)
    ax.set_xticks([0, 200, 400, 600]); ax.set_yticks([0, 20, 40, 60, 80])
    ax.set_xlabel(r"$I_{DS}$ (mA/mm)"); ax.set_ylabel(r"$f_T$, $f_{MAX}$ (GHz)")
    ax.text(600, 52, r"$f_{MAX}$", ha="right", va="bottom"); ax.text(600, 24, r"$f_T$", ha="right", va="bottom")
    ax.legend([h_meas("o"), h_meas("s"), h_paper(), h_ours()], [r"Meas. $f_T$", r"Meas. $f_{MAX}$", "Paper", "Project"],
              loc="upper left", ncol=2, handlelength=1.2, columnspacing=0.8)
    note(ax, 0.97, 0.04, "$V_{DS}$ = 10 V", ha="right", va="bottom")
    save(fig, "fig11b", "rms project / paper vs measured: " + "; ".join(note_))


def large_signal(name, A, spec, xlim, panels, cond):
    """spec: list of (paper file stem, column in A, label, marker, panel index); two stacked panels sharing P_DEL."""
    fig, axs = plt.subplots(2, 1, figsize=(7.6, 9.0), sharex=True, gridspec_kw={"hspace": 0.08, "height_ratios": [1.5, 1]})
    note_ = []
    for stem, k, lab, mk, pi, pos in spec:
        ax = axs[pi]
        m, p = L(f"paper_data/{stem}_measured_{lab}.csv"), L(f"paper_data/{stem}_paper_model_{lab}.csv")
        ax.plot(p[:, 0], p[:, 1], ls="--", color=PAPER, lw=LP)
        ax.plot(A[:, 0], A[:, k], color=OURS, lw=LO)
        ax.plot(m[:, 0], m[:, 1], mk, mfc="none", mec=MEAS, ms=MS, mew=MEW)
        ax.text(*pos, panels[lab], transform=ax.transAxes)
        r = rms2(m, p, A[:, 0], A[:, k])
        note_.append(f"{lab} {r[0]:.2f} / {r[1]:.2f} ({r[2]} pts)")
    return fig, axs, note_


def fig10a():
    A = ours("fig10")["A"]                     # P_DEL (dBm), P_OUT (dBm), gain (dB), PAE (%)
    lab = {"Pout_dBm": "$P_{OUT}$", "Gain_dB": "Gain", "PAE_pct": "PAE"}
    spec = [("fig10a", 1, "Pout_dBm", "o", 0, (0.72, 0.86)), ("fig10a", 2, "Gain_dB", "s", 0, (0.04, 0.42)),
            ("fig10a", 3, "PAE_pct", "^", 1, (0.04, 0.6))]
    fig, axs, note_ = large_signal("fig10a", A, spec, None, lab, "")
    a1, a2 = axs
    a1.set_ylim(0, 30); a2.set_ylim(0, 50); a2.set_xlim(-6, 17.5)
    a1.set_yticks([0, 10, 20, 30]); a2.set_yticks([0, 25, 50]); a2.set_xticks([-5, 0, 5, 10, 15])
    a1.set_ylabel(r"$P_{OUT}$ (dBm)," + "\nGain (dB)"); a2.set_ylabel("PAE (%)"); a2.set_xlabel(r"$P_{DEL}$ (dBm)")
    h = [h_meas(mk) for mk in "os^"] + [h_paper(), h_ours()]
    a1.legend(h, [r"Meas. $P_{OUT}$", "Meas. gain", "Meas. PAE", "Paper", "Project"],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=1.2, columnspacing=0.8)
    fig.align_ylabels(axs)
    save(fig, "fig10a", "rms project / paper vs measured: " + ", ".join(note_) + "  [dBm, dB, %]")


def fig10b():
    B = ours("fig10")["B"]                     # P_DEL (dBm), P_FUND (dBm), IM3 (dBm), OIP3/P_DC (dB), per tone
    lab = {"Pfund_dBm": "$P_{FUND}$", "IM3_dBm": "IM3", "OIP3_over_PDC_dB": "OIP3/$P_{DC}$"}
    spec = [("fig10b", 1, "Pfund_dBm", "o", 0, (0.03, 0.6)), ("fig10b", 2, "IM3_dBm", "s", 0, (0.40, 0.25)),
            ("fig10b", 3, "OIP3_over_PDC_dB", "^", 1, (0.04, 0.12))]
    fig, axs, note_ = large_signal("fig10b", B, spec, None, lab, "")
    a1, a2 = axs
    a1.set_ylim(-65, 25); a2.set_ylim(-10, 25); a2.set_xlim(-2.5, 7.5)
    a1.set_yticks([-60, -30, 0, 20]); a2.set_yticks([-10, 0, 10, 20]); a2.set_xticks([-2, 0, 2, 4, 6])
    a1.set_ylabel(r"$P_{FUND}$, IM3" + "\n(dBm)"); a2.set_ylabel(r"OIP3/$P_{DC}$" + "\n(dB)")
    a2.set_xlabel(r"$P_{DEL}$ per tone (dBm)")
    h = [h_meas(mk) for mk in "os^"] + [h_paper(), h_ours()]
    a1.legend(h, [r"Meas. $P_{FUND}$", "Meas. IM3", r"Meas. OIP3/$P_{DC}$", "Paper", "Project"],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=1.2, columnspacing=0.8)
    fig.align_ylabels(axs)
    i0 = np.argmin(abs(B[:, 0]))
    m = L("paper_data/fig10b_measured_IM3_dBm.csv")
    save(fig, "fig10b", "rms project / paper vs measured: " + ", ".join(note_) + "  [dBm, dBm, dB]; "
         "IM3 at P_DEL = %.1f dBm: project %.1f dBm, measured %.1f dBm" % (B[i0, 0], B[i0, 2], np.interp(B[i0, 0], *m.T)))


def fom():
    import json
    d = json.load(open("fom_results.json"))
    src = [("measured", "Measured", "#8a8984"), ("paper's model", "Paper", PAPER), ("this work", "Project", OURS)]
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.6), sharey=False, gridspec_kw={"wspace": 0.3})
    note_ = []
    for ax, dev, title, ymax in ((axs[0], "device1", "Device 1, $V_{DS}$ = 10 V", 4.0),
                                 (axs[1], "device2", "Device 2, $V_{DS}$ = 5 V", 2.0)):
        for g, q in enumerate(("GVS80_V", "GVS90_V")):
            for k, (key, lab, c) in enumerate(src):
                v = d[dev][key][q]
                x = g + (k - 1) * 0.28
                ax.bar(x, v, width=0.25, color=c, label=lab if g == 0 else None, zorder=2)
                ax.text(x, v + 0.02 * ymax, f"{v:.2f}", ha="center", va="bottom", rotation=90)
            note_.append(f"{dev} {q[:5]}: " + " / ".join(f"{d[dev][key][q]:.2f}" for key, _l, _c in src))
        ax.set_xticks([0, 1]); ax.set_xticklabels(["GVS80", "GVS90"])
        ax.set_xlim(-0.55, 1.55)
        ax.set_ylim(0, ymax); ax.set_ylabel("Gate voltage swing (V)")
        ax.set_yticks(np.linspace(0, ymax, 5))
        ax.set_title(title, color=MUTED, pad=12)
        ax.tick_params(axis="x", length=0)
        ax.yaxis.grid(True, color="#e3e2de", lw=1.0, zorder=0)
        ax.xaxis.set_tick_params(top=False)
    axs[0].legend(loc="lower center", bbox_to_anchor=(1.15, 1.13), ncol=3)
    fig.text(0.5, -0.1, "GVS80 / GVS90 = width of the $V_{GS}$ range\nwhere $g_m \\geq$ 80 % / 90 % of its peak",
             ha="center", va="top", color=MUTED)
    save(fig, "fom", "measured / paper / project (V): " + "; ".join(note_))


FIGS = {"1a": fig1a, "1b": fig1b, "2b": fig2b, "4a": fig4a, "4b": fig4b,
        "6a": fig6a, "6b": fig6b, "6c": fig6c, "7a": fig7a, "7b": fig7b, "7c": fig7c,
        "8": fig8, "9": fig9, "10a": fig10a, "10b": fig10b, "11a": fig11a, "11b": fig11b,
        "fom": fom}
if __name__ == "__main__":
    print(f"font: {SERIF}, {FS} pt, bold")
    want = sys.argv[1:] or ["all"]
    for k in (FIGS if "all" in want else want):
        FIGS[k]()
