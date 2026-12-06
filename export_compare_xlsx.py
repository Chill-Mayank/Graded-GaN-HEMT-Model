"""export_compare_xlsx.py - one Excel workbook with every data figure of Nazir et al., IEEE TED 72(9) 2025 next to our
results: measured points [P], the paper's model [P], this work (compact model, Verilog-A / Spectre, our TCAD), the errors
and the rms, as live Excel formulas.
Run from the repo root:   python3 export_compare_xlsx.py            -> results/nazir_paper_vs_ours.xlsx
                          python3 export_compare_xlsx.py --no-dump  (reuse results/compare/*.npz)
Needs: numpy, scipy, matplotlib (the model), openpyxl. Our curves come from compare_dump.py (one process per figure).
Paper data: paper_data/*.csv (read from the PDF's vector drawing; Figs. 1(a), 2(b): extract_fig1a_2b.py).
Our TCAD for Figs. 1(a), 2(b): results/tcad_secII/secII_n*_cut.csv (tcad_scripts/secII_cut.py on GaN_SecII n2-n4).
Comparison rule [CALC]: every reference point (measured, or the paper's curve where nothing is measured) is compared with
the other curves linearly interpolated at its x (log-x for frequency axes; log-y for the log-scale Figs. 1(b), 4);
"use" = 1 where the point is inside the stated window and every curve exists at that x; rms = sqrt(mean(err^2)) over use = 1.
Fig. 8 has no frequency on the points: distance in the complex plane to the nearest point of each curve (as fig8.py).
"""
import json
import os
import subprocess
import sys
from pathlib import Path
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
OUTFILE = "results/nazir_paper_vs_ours.xlsx"
DEV = {"fig1b": 1, "fig4": 1, "dev1": 1, "fig10": 1, "fig11": 1,
       "fig6b": 2, "fig6c": 2, "fig7b": 2, "fig7c": 2, "fig8": 2, "fig9": 2}
if "--no-dump" not in sys.argv:
    for k, d in DEV.items():
        subprocess.run([sys.executable, "compare_dump.py", k], check=True, env={**os.environ, "GAN_DEVICE": str(d)},
                       stdout=subprocess.DEVNULL)
Z = {k: dict(np.load(f"results/compare/{k}.npz")) for k in DEV}
P = lambda n: np.loadtxt(f"paper_data/{n}.csv", delimiter=",", skiprows=3, ndmin=2)
C = lambda f: np.loadtxt(f, delimiter=",", skiprows=3, ndmin=2)

# ------------------------------------------------------------------ interpolation helpers [CALC]
def clean(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    o = np.argsort(x, kind="stable")
    xu, i = np.unique(x[o], return_index=True)
    return xu, y[o][i]


def at(xq, x, y, mode="lin"):
    """Curve (x, y) at xq; NaN outside its x range. mode: lin, logx, logy."""
    x, y = clean(x, y)
    xq = np.asarray(xq, float)
    if len(x) < 2:
        return np.full(xq.shape, np.nan)
    if mode == "logx":
        r = np.interp(np.log(xq), np.log(x), y)
    elif mode == "logy":
        k = y > 0
        r = np.exp(np.interp(xq, x[k], np.log(y[k])))
        x = x[k]
    else:
        r = np.interp(xq, x, y)
    r[(xq < x.min() - 1e-12) | (xq > x.max() + 1e-12)] = np.nan
    return r


# ------------------------------------------------------------------ styles
FONT = Font(name="Arial", size=10)
BOLD = Font(name="Arial", size=10, bold=True)
TITLE = Font(name="Arial", size=13, bold=True)
NOTE = Font(name="Arial", size=9, italic=True, color="595959")
FILL = {"meas": PatternFill("solid", fgColor="E7E6E6"), "paper": PatternFill("solid", fgColor="DDEBF7"),
        "ours": PatternFill("solid", fgColor="FCE4D6"), "calc": PatternFill("solid", fgColor="FFF2CC"),
        "head": PatternFill("solid", fgColor="D9D9D9")}
WRAP = Alignment(wrap_text=True, vertical="top")


def put(ws, r, c, v, font=FONT, fill=None, fmt=None, align=None):
    cell = ws.cell(row=r, column=c)
    if isinstance(v, (float, np.floating)):
        v = None if not np.isfinite(v) else float(v)
    elif isinstance(v, np.integer):
        v = int(v)
    cell.value = v
    cell.font = font
    if fill is not None:
        cell.fill = fill
    if fmt:
        cell.number_format = fmt
    if align is not None:
        cell.alignment = align
    return cell


def numfmt(vals):
    a = np.abs(np.asarray([v for v in vals if v is not None and np.isfinite(v)], float))
    a = a[a > 0]
    if len(a) and (a.max() >= 1e5 or a.max() < 1e-2):
        return "0.000E+00"
    return "0.0000"


SUMMARY = []          # (sheet, figure, series, unit, N cell, rms-ours cell, rms-paper cell or None, metric, note)


def header(ws, title, cond, notes):
    put(ws, 1, 1, title, TITLE)
    put(ws, 2, 1, cond, BOLD)
    for k, t in enumerate(notes):
        put(ws, 3 + k, 1, t, NOTE)
    return 3 + len(notes) + 1


# ------------------------------------------------------------------ comparison tables
def table_M(ws, r0, rows, unit_of, figname, window_note, rel=False, paper_label="paper's model [P]",
            ours_label="this work", groups=()):
    """rows: list of (series, x, measured, paper_at_x, ours_at_x, in_window). Writes stats + long table; returns next row.
    err = ours - measured (or ours/measured - 1 when rel)."""
    series = list(dict.fromkeys(r[0] for r in rows))
    # stats block
    put(ws, r0, 1, "Statistics (formulas over the table below; use = 1 rows only)", BOLD)
    hd = ["series", "unit", "N used", f"rms {ours_label} - measured", f"rms {paper_label} - measured", "window / rule"]
    for j, h in enumerate(hd):
        put(ws, r0 + 1, 1 + j, h, BOLD, FILL["head"], align=WRAP)
    t0 = r0 + 3 + len(series) + len(groups) + 2         # table header row
    first, last = t0 + 1, t0 + len(rows)
    rng = lambda col: f"${col}${first}:${col}${last}"
    stat_rows = {}
    for i, (glab, crit, gunit) in enumerate(groups):    # pooled rows: every series whose name matches crit (Excel wildcard)
        r = r0 + 2 + len(series) + i
        put(ws, r, 1, glab, BOLD); put(ws, r, 2, gunit); put(ws, r, 7, crit, NOTE)
        put(ws, r, 3, f'=COUNTIFS({rng("A")},G{r},{rng("J")},1)', fmt="0")
        f = "0.00%" if rel else "0.0000"
        put(ws, r, 4, f'=IFERROR(SQRT(SUMIFS({rng("H")},{rng("A")},G{r},{rng("J")},1)/C{r}),"")', fill=FILL["ours"], fmt=f, font=BOLD)
        put(ws, r, 5, f'=IFERROR(SQRT(SUMIFS({rng("I")},{rng("A")},G{r},{rng("J")},1)/C{r}),"")', fill=FILL["paper"], fmt=f, font=BOLD)
        put(ws, r, 6, "pooled over the matching series (criterion in column G)", NOTE)
        SUMMARY.append((ws.title, figname, glab, gunit, f"C{r}", f"D{r}", f"E{r}", "rms, pooled", ""))
    for i, s in enumerate(series):
        r = r0 + 2 + i
        put(ws, r, 1, s)
        put(ws, r, 2, unit_of(s))
        put(ws, r, 3, f'=COUNTIFS({rng("A")},A{r},{rng("J")},1)', fmt="0")
        f = "0.00%" if rel else "0.0000"
        put(ws, r, 4, f'=IFERROR(SQRT(SUMIFS({rng("H")},{rng("A")},A{r},{rng("J")},1)/C{r}),"")', fill=FILL["ours"], fmt=f)
        put(ws, r, 5, f'=IFERROR(SQRT(SUMIFS({rng("I")},{rng("A")},A{r},{rng("J")},1)/C{r}),"")', fill=FILL["paper"], fmt=f)
        put(ws, r, 6, window_note(s) if callable(window_note) else window_note, NOTE)
        stat_rows[s] = r
        SUMMARY.append((ws.title, figname, s, unit_of(s), f"C{r}", f"D{r}", f"E{r}", "rms" + (" (relative)" if rel else ""), ""))
    # long table
    hd = ["series", "x", "measured [P]", f"{paper_label} at x", f"{ours_label} at x",
          "ours / meas - 1" if rel else "ours - measured", "paper / meas - 1" if rel else "paper - measured",
          "(ours err)^2", "(paper err)^2", "use (1/0)"]
    fills = [None, None, FILL["meas"], FILL["paper"], FILL["ours"], FILL["calc"], FILL["calc"], FILL["calc"], FILL["calc"], None]
    for j, h in enumerate(hd):
        put(ws, t0, 1 + j, h, BOLD, fills[j] or FILL["head"], align=WRAP)
    fx = numfmt([r[1] for r in rows]); fy = numfmt([v for r in rows for v in r[2:5]])
    fe = "0.00%" if rel else numfmt([r[4] - r[2] for r in rows if np.isfinite(r[4]) and np.isfinite(r[2])])
    for i, (s, x, m, p, o, w) in enumerate(rows):
        r = t0 + 1 + i
        put(ws, r, 1, s); put(ws, r, 2, x, fmt=fx)
        put(ws, r, 3, m, fmt=fy); put(ws, r, 4, p, fmt=fy); put(ws, r, 5, o, fmt=fy)
        if rel:
            put(ws, r, 6, f'=IF(OR(E{r}="",C{r}=""),"",E{r}/C{r}-1)', fmt=fe)
            put(ws, r, 7, f'=IF(OR(D{r}="",C{r}=""),"",D{r}/C{r}-1)', fmt=fe)
        else:
            put(ws, r, 6, f'=IF(OR(E{r}="",C{r}=""),"",E{r}-C{r})', fmt=fe)
            put(ws, r, 7, f'=IF(OR(D{r}="",C{r}=""),"",D{r}-C{r})', fmt=fe)
        put(ws, r, 8, f'=IF(F{r}="","",F{r}^2)', fmt="0.000E+00")
        put(ws, r, 9, f'=IF(G{r}="","",G{r}^2)', fmt="0.000E+00")
        ok = int(bool(w) and np.isfinite(m) and np.isfinite(p) and np.isfinite(o))
        put(ws, r, 10, ok, fmt="0")
    return last + 2, 12


def table_P(ws, r0, rows, unit_of, figname, window_note, rel=False, ref_label="paper [P]", ours_label="this work"):
    """rows: (series, x, paper, ours_at_x, in_window). err = ours - paper (or ours/paper - 1)."""
    series = list(dict.fromkeys(r[0] for r in rows))
    put(ws, r0, 1, "Statistics (formulas over the table below; use = 1 rows only)", BOLD)
    hd = ["series", "unit", "N used", f"rms {ours_label} - {ref_label}", "max |error|", "window / rule"]
    for j, h in enumerate(hd):
        put(ws, r0 + 1, 1 + j, h, BOLD, FILL["head"], align=WRAP)
    t0 = r0 + 3 + len(series) + 2
    first, last = t0 + 1, t0 + len(rows)
    rng = lambda col: f"${col}${first}:${col}${last}"
    for i, s in enumerate(series):
        r = r0 + 2 + i
        put(ws, r, 1, s); put(ws, r, 2, unit_of(s))
        put(ws, r, 3, f'=COUNTIFS({rng("A")},A{r},{rng("G")},1)', fmt="0")
        f = "0.00%" if rel else "0.0000"
        put(ws, r, 4, f'=IFERROR(SQRT(SUMIFS({rng("F")},{rng("A")},A{r},{rng("G")},1)/C{r}),"")', fill=FILL["ours"], fmt=f)
        put(ws, r, 5, f'=IFERROR(SQRT(_xlfn.MAXIFS({rng("F")},{rng("A")},A{r},{rng("G")},1)),"")', fmt=f)
        put(ws, r, 6, window_note(s) if callable(window_note) else window_note, NOTE)
        SUMMARY.append((ws.title, figname, s, unit_of(s), f"C{r}", f"D{r}", None,
                        "rms" + (" (relative)" if rel else "") + f" vs {ref_label}", ""))
    hd = [ "series", "x", ref_label, f"{ours_label} at x", "ours / ref - 1" if rel else "ours - ref", "(err)^2", "use (1/0)"]
    fills = [None, None, FILL["paper"], FILL["ours"], FILL["calc"], FILL["calc"], None]
    for j, h in enumerate(hd):
        put(ws, t0, 1 + j, h, BOLD, fills[j] or FILL["head"], align=WRAP)
    fx = numfmt([r[1] for r in rows]); fy = numfmt([v for r in rows for v in r[2:4]])
    fe = "0.00%" if rel else numfmt([r[3] - r[2] for r in rows if np.isfinite(r[3]) and np.isfinite(r[2])])
    for i, (s, x, p, o, w) in enumerate(rows):
        r = t0 + 1 + i
        put(ws, r, 1, s); put(ws, r, 2, x, fmt=fx); put(ws, r, 3, p, fmt=fy); put(ws, r, 4, o, fmt=fy)
        put(ws, r, 5, f'=IF(OR(D{r}="",C{r}=""),"",D{r}/C{r}-1)' if rel else f'=IF(OR(D{r}="",C{r}=""),"",D{r}-C{r})', fmt=fe)
        put(ws, r, 6, f'=IF(E{r}="","",E{r}^2)', fmt="0.000E+00")
        put(ws, r, 7, int(bool(w) and np.isfinite(p) and np.isfinite(o)), fmt="0")
    return last + 2, 9


def raw(ws, c0, curves, r0=1):
    """Plot-ready curves, one (x, y) column pair each: (source, series, xlabel, ylabel, x, y). Returns columns used."""
    put(ws, r0, c0, "Curves for plotting (Origin / Excel): one x-y column pair per curve", BOLD)
    for k, (src, s, xl, yl, x, y) in enumerate(curves):
        c = c0 + 2 * k
        fill = FILL["meas"] if src.startswith("measured") else FILL["paper"] if src.startswith("paper") else FILL["ours"]
        put(ws, r0 + 1, c, src, BOLD, fill, align=WRAP)
        put(ws, r0 + 2, c, s, FONT, fill, align=WRAP)
        put(ws, r0 + 3, c, xl, BOLD, fill); put(ws, r0 + 3, c + 1, yl, BOLD, fill)
        fx, fy = numfmt(list(x)), numfmt(list(y))
        for i, (a, b) in enumerate(zip(x, y)):
            put(ws, r0 + 4 + i, c, a, fmt=fx); put(ws, r0 + 4 + i, c + 1, b, fmt=fy)
        ws.column_dimensions[CL(c)].width = 12; ws.column_dimensions[CL(c + 1)].width = 12
    return 2 * len(curves)


def widths(ws, w=(26, 12, 14, 16, 16, 15, 15, 12, 12, 9)):
    for j, v in enumerate(w):
        ws.column_dimensions[CL(1 + j)].width = v


wb = Workbook()
wb.remove(wb.active)
ws_index = wb.create_sheet("Index")
ws_sum = wb.create_sheet("Summary")

# ================================================================== Fig. 1(a): electron density, our TCAD (Sec. II runs)
ws = wb.create_sheet("F1a")
r = header(ws, "Fig. 1(a): electron density vs vertical position, graded HEMT", "V_GS = V_DS = 0 V; gate-centre vertical cut",
           ["paper [P]: paper_data/fig1a_electron_density.csv (vector line); printed x unit 'mm' = um (barrier 9 nm, grade 6 nm)",
            "this work [TCAD]: results/tcad_secII/secII_n4_cut.csv (n4 = Sec. II deck + gate WF 5.45 eV + density gradient); "
            "n3 (classical) and n2 (WF 5.15 eV) as extra series",
            "our position on the paper's axis = 0.100 - x_TCAD (um) [CALC]: puts our barrier top at 1.055 and the GaN interface at 1.040"])
pa = P("fig1a_electron_density")
T = {k: C(f"results/tcad_secII/secII_{k}_cut.csv") for k in ("n2", "n3", "n4")}
rows = []
for k in ("n4", "n3", "n2"):
    o = at(pa[:, 0], T[k][:, 0], T[k][:, 1] / 1e18)
    rows += [(f"n, TCAD {k}", x, y, v, True) for x, y, v in zip(pa[:, 0], pa[:, 1], o)]
rnext, ncol = table_P(ws, r, rows, lambda s: "1e18 cm^-3", "Fig. 1(a)",
                      "all paper points where our cut exists (semiconductor, x <= 1.055 um); gate region has no TCAD n")
c0 = 13
curves = [("paper [P]", "n, Fig. 1(a)", "position (um)", "n (1e18 cm^-3)", pa[:, 0], pa[:, 1])]
curves += [(f"this work [TCAD {k}]", f"n, run {k}", "position (um)", "n (1e18 cm^-3)", T[k][:, 0], T[k][:, 1] / 1e18)
           for k in ("n4", "n3", "n2")]
raw(ws, c0, curves)
# features: peak value and position (formulas on the curve columns)
fr, fc = r, 9
put(ws, fr, fc, "Features (formulas on the plotting columns)", BOLD)
for j, h in enumerate(["curve", "peak n (1e18 cm^-3)", "at position (um)"]):
    put(ws, fr + 1, fc + j, h, BOLD, FILL["head"])
for k, (src, s, *_rest) in enumerate(curves):
    cx, cy = CL(c0 + 2 * k), CL(c0 + 2 * k + 1)
    n = len(curves[k][4])
    yr, xr = f"{cy}5:{cy}{4 + n}", f"{cx}5:{cx}{4 + n}"
    put(ws, fr + 2 + k, fc, f"{src}: {s}")
    put(ws, fr + 2 + k, fc + 1, f"=MAX({yr})", fmt="0.000")
    put(ws, fr + 2 + k, fc + 2, f"=INDEX({xr},MATCH(MAX({yr}),{yr},0))", fmt="0.00000")
lr = fr + 3 + len(curves)
put(ws, lr, fc, "Layer edges (um): paper = shading of Fig. 1(a) [P, fig1a_layers.csv]; ours = sde_dvs.cmd [TCAD]", BOLD)
for j, h in enumerate(["edge", "paper [P]", "ours [TCAD]", "ours - paper (nm)"]):
    put(ws, lr + 1, fc + j, h, BOLD, FILL["head"])
lay = np.genfromtxt("paper_data/fig1a_layers.csv", delimiter=",", skip_header=3, dtype=None, encoding=None)
edges = [("gate / barrier", float(lay[0][2]), 1.055), ("barrier / graded", float(lay[1][2]), 1.046),
         ("graded / GaN", float(lay[2][2]), 1.040)]
for i, (nm, pv, ov) in enumerate(edges):
    rr = lr + 2 + i
    put(ws, rr, fc, nm); put(ws, rr, fc + 1, pv, fmt="0.00000", fill=FILL["paper"]); put(ws, rr, fc + 2, ov, fmt="0.00000", fill=FILL["ours"])
    put(ws, rr, fc + 3, f"=({CL(fc + 2)}{rr}-{CL(fc + 1)}{rr})*1000", fmt="0.00")
widths(ws)

# ================================================================== Fig. 2(b): band diagram, our TCAD
ws = wb.create_sheet("F2b")
r = header(ws, "Fig. 2(b): extracted band energies vs position (E_C, E_V; E_F = 0)", "V_GS = V_DS = 0 V; gate-centre vertical cut",
           ["paper [P]: paper_data/fig2b_EC_eV.csv, fig2b_EV_eV.csv, fig2b_inset_EC_eV.csv (vector lines; inset agrees with the main E_C to 1.4 meV)",
            "this work [TCAD]: results/tcad_secII/secII_n4_cut.csv (run n4); E_F = 0 at equilibrium. Our cut covers the semiconductor only (x <= 1.055 um)",
            "check: E_C - E_V in GaN = 3.435 eV (paper) vs 3.437 eV (ours); in the barrier 3.970 vs 3.971 eV"])
ec, ev, ins = P("fig2b_EC_eV"), P("fig2b_EV_eV"), P("fig2b_inset_EC_eV")
t4 = T["n4"]
rows = [("E_C", x, y, v, True) for x, y, v in zip(ec[:, 0], ec[:, 1], at(ec[:, 0], t4[:, 0], t4[:, 2]))]
rows += [("E_V", x, y, v, True) for x, y, v in zip(ev[:, 0], ev[:, 1], at(ev[:, 0], t4[:, 0], t4[:, 3]))]
rows += [("E_C inset (1.035-1.045 um)", x, y, v, True) for x, y, v in zip(ins[:, 0], ins[:, 1], at(ins[:, 0], t4[:, 0], t4[:, 2]))]
rnext, _ = table_P(ws, r, rows, lambda s: "eV", "Fig. 2(b)", "all paper points inside our cut (x <= 1.055 um); TCAD run n4")
curves = [("paper [P]", "E_C", "position (um)", "E (eV)", ec[:, 0], ec[:, 1]), ("paper [P]", "E_V", "position (um)", "E (eV)", ev[:, 0], ev[:, 1]),
          ("paper [P]", "E_C inset", "position (um)", "E (eV)", ins[:, 0], ins[:, 1])]
for k in ("n4", "n3", "n2"):
    curves += [(f"this work [TCAD {k}]", "E_C", "position (um)", "E (eV)", T[k][:, 0], T[k][:, 2]),
               (f"this work [TCAD {k}]", "E_V", "position (um)", "E (eV)", T[k][:, 0], T[k][:, 3])]
raw(ws, 13, curves)
fr, fc = r, 9
put(ws, fr, fc, "Features (formulas on the plotting columns)", BOLD)
for j, h in enumerate(["curve", "max (eV)", "at (um)", "min for x < 1.05 um (eV)"]):
    put(ws, fr + 1, fc + j, h, BOLD, FILL["head"])
for k, cv in enumerate(curves):
    cx, cy = CL(13 + 2 * k), CL(14 + 2 * k)
    n = len(cv[4]); yr, xr = f"{cy}5:{cy}{4 + n}", f"{cx}5:{cx}{4 + n}"
    rr = fr + 2 + k
    put(ws, rr, fc, f"{cv[0]}: {cv[1]}")
    put(ws, rr, fc + 1, f"=MAX({yr})", fmt="0.000"); put(ws, rr, fc + 2, f"=INDEX({xr},MATCH(MAX({yr}),{yr},0))", fmt="0.00000")
    put(ws, rr, fc + 3, f'=_xlfn.MINIFS({yr},{xr},"<1.05")', fmt="0.0000")
widths(ws)

# ================================================================== Fig. 1(b): Fermi integral
ws = wb.create_sheet("F1b")
z = Z["fig1b"]
r = header(ws, "Fig. 1(b): Fermi half integral, Eq. (2) and its derivatives", "N_C = 9.5e16 cm^-3 read from Fig. 1(b) [P]; n = N_C F_1/2(eta_F)",
           ["paper [P]: fig1b_numerical_markers, fig1b_analytical_line, fig1b_first/second_derivative_line (vector)",
            "this work: fermi.py; exact integral of Eq. (1) and Eq. (2) as printed (a = 9.6, b = 2.13); derivatives = N_C d^k F(Eq. 2)/d eta^k [CALC]",
            "log-scale figure: errors are relative (ours / paper - 1)"])
m = P("fig1b_numerical_markers"); an = P("fig1b_analytical_line"); d1 = P("fig1b_first_derivative_line"); d2 = P("fig1b_second_derivative_line")
rows = [("numerical markers vs our exact integral", x, y, v, True) for x, y, v in zip(*m.T, at(m[:, 0], z["eta"], z["n_num"], "logy"))]
rows += [("analytical line vs our Eq. (2)", x, y, v, True) for x, y, v in zip(*an.T, at(an[:, 0], z["eta"], z["n_eq2"], "logy"))]
rows += [("first derivative line vs ours", x, y, v, True) for x, y, v in zip(*d1.T, at(d1[:, 0], z["eta"], z["d1"], "logy"))]
rows += [("second derivative line vs ours", x, y, v, True) for x, y, v in zip(*d2.T, at(d2[:, 0], z["eta"], z["d2"], "logy"))]
table_P(ws, r, rows, lambda s: "cm^-3 (relative)", "Fig. 1(b)", "eta_F -10 ... 10, all points", rel=True)
sel = slice(None, None, 10)
raw(ws, 11, [("paper [P]", "numerical markers", "eta_F", "n (cm^-3)", *m.T), ("paper [P]", "analytical line", "eta_F", "n (cm^-3)", *an.T),
             ("paper [P]", "first derivative", "eta_F", "cm^-3", *d1.T), ("paper [P]", "second derivative", "eta_F", "cm^-3", *d2.T),
             ("this work", "exact integral", "eta_F", "n (cm^-3)", z["eta"][sel], z["n_num"][sel]),
             ("this work", "Eq. (2)", "eta_F", "n (cm^-3)", z["eta"][sel], z["n_eq2"][sel]),
             ("this work", "first derivative of Eq. (2)", "eta_F", "cm^-3", z["eta"][sel], z["d1"][sel]),
             ("this work", "second derivative of Eq. (2)", "eta_F", "cm^-3", z["eta"][sel], z["d2"][sel])])
widths(ws)

# ================================================================== Fig. 4: regional charge
ws = wb.create_sheet("F4")
z = Z["fig4"]
r = header(ws, "Fig. 4: (a) regional solutions vs eta_F, (b) total charge vs V_GS", "(b): V_OFF = -3 V, d_AlGaN = 9 nm, t = 6 nm [P]",
           ["paper [P]: fig4a_numerical, fig4a_analytical, fig4a_off, fig4a_middle, fig4a_deep_on, fig4b_markers, fig4b_line",
            "this work: charge.py (m* = 0.217 m0, theta1 = 0.269, theta2 = 0.431 [CALIBRATE to Fig. 4(a)]; gamma = 2/3 in (a)); gate.py (eps_r = 9.5, gamma = 0.55)",
            "Eq. (10) DEVIATION: our 'deep ON' raises the prefactor to the 2/3 power; the printed form is a separate series. Errors relative."])
ser = [("(a) numerical vs our exact (N_C F_1/2)^(2/3)", "fig4a_numerical", "exact"), ("(a) analytical line vs our exact (N_C F_1/2)^(2/3)", "fig4a_analytical", "exact"),
       ("(a) analytical line vs our (N_C F_Eq.2)^(2/3)", "fig4a_analytical", "eq2"),
       ("(a) OFF line vs our Eq. (9)", "fig4a_off", "sub"), ("(a) middle line vs our Eq. (13)", "fig4a_middle", "mid"),
       ("(a) deep ON line vs our Eq. (10) corrected", "fig4a_deep_on", "on"), ("(a) deep ON line vs Eq. (10) as printed", "fig4a_deep_on", "on_printed")]
rows = []
for s, f, k in ser:
    a = P(f)
    rows += [(s, x, y, v, True) for x, y, v in zip(*a.T, at(a[:, 0], z["eta"], z[k], "logy"))]
bm, bl = P("fig4b_markers"), P("fig4b_line")
rows += [("(b) markers vs our numerical solution", x, y, v, -2.5 <= x <= 0) for x, y, v in zip(*bm.T, at(bm[:, 0], z["V"], z["n_exact"], "logy"))]
rows += [("(b) line vs our closed form n_total", x, y, v, True) for x, y, v in zip(*bl.T, at(bl[:, 0], z["V"], z["n_total"], "logy"))]
table_P(ws, r, rows, lambda s: "cm^-2 (relative)", "Fig. 4",
        lambda s: "V_GS -2.5 ... 0 V (as Step 2)" if s.startswith("(b) markers") else "all points", rel=True)
sel = slice(None, None, 5)
raw(ws, 11, [("paper [P]", s.split(" vs ")[0], "eta_F" if s.startswith("(a)") else "V_GS (V)", "n (cm^-2)", *P(f).T)
             for s, f, k in [ser[0], ser[1], ser[3], ser[4], ser[5]]] + [("paper [P]", "(b) markers", "V_GS (V)", "n (cm^-2)", *bm.T), ("paper [P]", "(b) line", "V_GS (V)", "n (cm^-2)", *bl.T)]
    + [("this work", nm, "eta_F", "n (cm^-2)", z["eta"][sel], z[k][sel]) for nm, k in
       (("exact", "exact"), ("(N_C F_Eq.2)^(2/3)", "eq2"), ("Eq. (9)", "sub"), ("Eq. (13)", "mid"), ("Eq. (10) corrected", "on"), ("Eq. (10) printed", "on_printed"))]
    + [("this work", "(b) numerical", "V_GS (V)", "n (cm^-2)", z["V"][::5], z["n_exact"][::5]),
       ("this work", "(b) closed form", "V_GS (V)", "n (cm^-2)", z["V"][::5], z["n_total"][::5])])
widths(ws)

# ================================================================== Device 1 DC: Figs. 6(a), 7(a)
z = Z["dev1"]
ws = wb.create_sheet("F6a")
r = header(ws, "Fig. 6(a): Device 1 transfer and g_m", "Device 1 (long-channel PolFET [11]), V_DS = 10 V, W = 150 um",
           ["measured and paper's model [P]: fig6a_measured_ID / _gm, fig6a_paper_model_ID / _gm",
            "this work: params_device1.json (Step 5), I_D on a 10 mV grid, g_m = dI_D/dV_GS [CALC]",
            "window as docs/make_figures.py: I_D for V_GS > -1.4 V (points on the zero line carry no information), g_m for -1.4 < V_GS < 2.95 V"])
im, ip, gm_, gp = P("fig6a_measured_ID"), P("fig6a_paper_model_ID"), P("fig6a_measured_gm"), P("fig6a_paper_model_gm")
rows = [("I_D", x, y, p, o, x > -1.4) for x, y, p, o in zip(*im.T, at(im[:, 0], *ip.T), at(im[:, 0], z["Vg"], z["I"]))]
rows += [("g_m", x, y, p, o, -1.4 < x < 2.95) for x, y, p, o in zip(*gm_.T, at(gm_[:, 0], *gp.T), at(gm_[:, 0], z["Vg"], z["gm"]))]
table_M(ws, r, rows, lambda s: "mA" if s == "I_D" else "mS", "Fig. 6(a)",
        lambda s: "V_GS > -1.4 V" if s == "I_D" else "-1.4 < V_GS < 2.95 V")
raw(ws, 13, [("measured [P]", "I_D", "V_GS (V)", "I_D (mA)", *im.T), ("paper's model [P]", "I_D", "V_GS (V)", "I_D (mA)", *ip.T),
             ("this work", "I_D", "V_GS (V)", "I_D (mA)", z["Vg"][::5], z["I"][::5]),
             ("measured [P]", "g_m", "V_GS (V)", "g_m (mS)", *gm_.T), ("paper's model [P]", "g_m", "V_GS (V)", "g_m (mS)", *gp.T),
             ("this work", "g_m", "V_GS (V)", "g_m (mS)", z["Vg"][::5], z["gm"][::5])])
widths(ws)

ws = wb.create_sheet("F7a")
r = header(ws, "Fig. 7(a): Device 1 output characteristics", "Device 1, V_GS = -1 ... 3 V in 0.5 V steps, W = 150 um",
           ["measured and paper's model [P]: fig7a_measured, fig7a_paper_model (V_GS, V_DS, I_D)",
            "this work: params_device1.json, I_D at V_DS 0-10 V (0.1 V grid) [CALC]; window V_DS > 0 (as make_figures.py)"])
om, op = P("fig7a_measured"), P("fig7a_paper_model")
rows, curves = [], []
for k, vg in enumerate(z["fam"]):
    s = f"V_GS = {vg:+.1f} V"
    mm, pp = om[np.isclose(om[:, 0], vg)], op[np.isclose(op[:, 0], vg)]
    rows += [(s, x, y, p, o, x > 0) for x, y, p, o in zip(mm[:, 1], mm[:, 2], at(mm[:, 1], pp[:, 1], pp[:, 2]), at(mm[:, 1], z["VD"], z["Iout"][k]))]
    curves += [("measured [P]", s, "V_DS (V)", "I_D (mA)", mm[:, 1], mm[:, 2]), ("paper's model [P]", s, "V_DS (V)", "I_D (mA)", pp[:, 1], pp[:, 2]),
               ("this work", s, "V_DS (V)", "I_D (mA)", z["VD"], z["Iout"][k])]
table_M(ws, r, rows, lambda s: "mA", "Fig. 7(a)", "V_DS > 0", groups=[("all V_GS curves", "V_GS*", "mA")])
raw(ws, 13, curves)
widths(ws)

# ================================================================== Device 2 DC: Figs. 6(b), 6(c), 7(b), 7(c)
ws = wb.create_sheet("F6b")
z = Z["fig6b"]
t7 = C("docs/data/dev2_n7_IdVg.csv")
r = header(ws, "Fig. 6(b): Device 2 transfer and G_M", "Device 2 (short-channel PolFET, L_G = 50 nm), V_DS = 5 V, W = 75 um",
           ["measured and paper's model [P]: fig6b_measured_ID / _gm, fig6b_paper_model_ID / _gm. The printed G_M axis reads 'mS' but the values are mS/mm (printed item 11)",
            "this work: params_device2.json (Step 8c), G_M = central difference +-10 mV, per mm = mS / 0.075 [CALC]; our TCAD: run n7 (docs/data/dev2_n7_IdVg.csv), A/mm x 75 = mA",
            "window as fit2.py: V_GS > -1.5 V. G_M rms in mS for the whole device = rms (mS/mm) x 0.075"])
im, ip, gm_, gp = P("fig6b_measured_ID"), P("fig6b_paper_model_ID"), P("fig6b_measured_gm"), P("fig6b_paper_model_gm")
tI = t7[:, 2] * 1e3 * 0.075
rows = [("I_D, model", x, y, p, o, x > -1.5) for x, y, p, o in zip(*im.T, at(im[:, 0], *ip.T), at(im[:, 0], z["V"], z["I"]))]
rows += [("G_M, model", x, y, p, o, x > -1.5) for x, y, p, o in zip(*gm_.T, at(gm_[:, 0], *gp.T), at(gm_[:, 0], z["V"], z["G"] / 0.075))]
rows += [("I_D, our TCAD n7", x, y, p, o, x > -1.5) for x, y, p, o in zip(*im.T, at(im[:, 0], *ip.T), at(im[:, 0], t7[:, 0], tI))]
table_M(ws, r, rows, lambda s: "mS/mm" if s.startswith("G_M") else "mA", "Fig. 6(b)", "V_GS > -1.5 V")
raw(ws, 13, [("measured [P]", "I_D", "V_GS (V)", "I_D (mA)", *im.T), ("paper's model [P]", "I_D", "V_GS (V)", "I_D (mA)", *ip.T),
             ("this work", "I_D, model", "V_GS (V)", "I_D (mA)", z["V"][::2], z["I"][::2]),
             ("this work [TCAD n7]", "I_D", "V_GS (V)", "I_D (mA)", t7[:, 0], tI),
             ("measured [P]", "G_M", "V_GS (V)", "G_M (mS/mm)", *gm_.T), ("paper's model [P]", "G_M", "V_GS (V)", "G_M (mS/mm)", *gp.T),
             ("this work", "G_M, model", "V_GS (V)", "G_M (mS/mm)", z["V"][::2], z["G"][::2] / 0.075)])
widths(ws)

ws = wb.create_sheet("F6c")
z = Z["fig6c"]
r = header(ws, "Fig. 6(c): Device 2 G_M and its derivatives", "Device 2, V_DS = 5 V; per mm of gate width",
           ["measured and paper's model [P]: fig6c_measured_GM / GM2 / GM3, fig6c_paper_model_*",
            f"this work: fig6c.py (Step 8c model, not refitted); G_M2 = dG_M/dV_GS; G_M3 = central difference of G_M2 over +-{float(z['H']):.3f} V, as the paper's own lines imply [CALC]",
            "window as fig6c.py: -1.8 <= V_GS <= 1.0 V. Units: G_M S/mm, G_M2 S/(mm V), G_M3 S/(mm V^2)"])
rows, curves = [], []
for q, u, k in (("G_M", "S/mm", "GM"), ("G_M2", "S/(mm V)", "GM2"), ("G_M3", "S/(mm V^2)", "GM3")):
    mm, pp = P(f"fig6c_measured_{k}"), P(f"fig6c_paper_model_{k}")
    rows += [(q, x, y, p, o, -1.8 <= x <= 1.0) for x, y, p, o in zip(*mm.T, at(mm[:, 0], *pp.T), at(mm[:, 0], z["V"], z[k]))]
    curves += [("measured [P]", q, "V_GS (V)", u, *mm.T), ("paper's model [P]", q, "V_GS (V)", u, *pp.T),
               ("this work", q, "V_GS (V)", u, z["V"][::4], z[k][::4])]
curves += [("this work", "G_M3 exact (reference)", "V_GS (V)", "S/(mm V^2)", z["V"][::4], z["GM3x"][::4])]
units6c = {"G_M": "S/mm", "G_M2": "S/(mm V)", "G_M3": "S/(mm V^2)"}
table_M(ws, r, rows, lambda s: units6c[s], "Fig. 6(c)", "-1.8 <= V_GS <= 1.0 V")
raw(ws, 13, curves)
widths(ws)

ws = wb.create_sheet("F7b")
r = header(ws, "Fig. 7(b): Device 2 output characteristics", "Device 2, W = 75 um",
           ["measured and paper's model [P]: fig7b_measured, fig7b_paper_model; V_GS step not printed: curves labelled by col 2 = V_GS at which the paper's Fig. 6(b) line gives the same current at 5 V [ASSUME, Step 6a]",
            "this work: params_device2_dibl.json (Step 11a: DIBL from our TCAD), V_DS 0-7 V; window V_DS > 0.05 V (as export_ppt_csv.py)"])
om, op = P("fig7b_measured"), P("fig7b_paper_model")
z = Z["fig7b"]
ow = np.array([[vg, vd, i] for k, vg in enumerate(z["vgs"]) for vd, i in zip(z["VD"], z["I"][k])])
rows, curves = [], []
for vg in sorted(set(np.round(om[:, 1], 3))):
    s = f"V_GS = {vg:+.3f} V"
    mm, pp, oo = om[np.isclose(om[:, 1], vg, atol=6e-4)], op[np.isclose(op[:, 1], vg, atol=6e-4)], ow[np.isclose(ow[:, 0], vg, atol=6e-4)]
    rows += [(s, x, y, p, o, x > 0.05) for x, y, p, o in zip(mm[:, 2], mm[:, 3], at(mm[:, 2], pp[:, 2], pp[:, 3]), at(mm[:, 2], oo[:, 1], oo[:, 2]))]
    curves += [("measured [P]", s, "V_DS (V)", "I_D (mA)", mm[:, 2], mm[:, 3]), ("paper's model [P]", s, "V_DS (V)", "I_D (mA)", pp[:, 2], pp[:, 3]),
               ("this work", s, "V_DS (V)", "I_D (mA)", oo[:, 1], oo[:, 2])]
table_M(ws, r, rows, lambda s: "mA", "Fig. 7(b)", "V_DS > 0.05 V", groups=[("all V_GS curves", "V_GS*", "mA")])
raw(ws, 13, curves)
widths(ws)

ws = wb.create_sheet("F7c")
z = Z["fig7c"]
r = header(ws, "Fig. 7(c): simulation study of theta_SAT2 on G_M and V_SAT (paper's model only, nothing measured)",
           "theta_SAT1 = 0.3, V_SAT0 = 1e5 m/s, n_max = 5e16 m^-2 [P]; V_DS = 5 V [ASSUME]; V_OFF = -0.63 V [TCAD n8, ASSUME]",
           ["paper [P]: fig7c_paper_model_GM_th2_*.csv, fig7c_paper_model_VSAT_th2_*.csv",
            "this work: fig7c.py (Verilog-A twin, DIBL off), V_GS 20 mV grid; G_M in mS/mm, V_SAT in km/s"])
rows, curves = [], []
for th in (0.1, 0.2, 0.3, 0.4, 0.5):
    g_, v_ = P(f"fig7c_paper_model_GM_th2_{th:.1f}"), P(f"fig7c_paper_model_VSAT_th2_{th:.1f}")
    rows += [(f"G_M, theta_SAT2 = {th}", x, y, o, True) for x, y, o in zip(*g_.T, at(g_[:, 0], z["V"], z[f"gm_{th:.1f}"]))]
    rows += [(f"V_SAT, theta_SAT2 = {th}", x, y, o, True) for x, y, o in zip(*v_.T, at(v_[:, 0], z["V"], z[f"vs_{th:.1f}"]))]
    curves += [("paper [P]", f"G_M, th2 = {th}", "V_GS (V)", "G_M (mS/mm)", *g_.T), ("this work", f"G_M, th2 = {th}", "V_GS (V)", "G_M (mS/mm)", z["V"], z[f"gm_{th:.1f}"]),
               ("paper [P]", f"V_SAT, th2 = {th}", "V_GS (V)", "V_SAT (km/s)", *v_.T), ("this work", f"V_SAT, th2 = {th}", "V_GS (V)", "V_SAT (km/s)", z["V"], z[f"vs_{th:.1f}"])]
table_P(ws, r, rows, lambda s: "mS/mm" if s.startswith("G_M") else "km/s", "Fig. 7(c)", "all paper points (-3 ... 1 V)")
raw(ws, 11, curves)
widths(ws)

# ================================================================== Fig. 8: S-parameters (complex plane)
ws = wb.create_sheet("F8")
z = Z["fig8"]
r = header(ws, "Fig. 8: Device 2 S-parameters, 1-110 GHz", "V_DS = 3 V, V_GS = -3, -2, -1, 0 V",
           ["measured and paper's model [P]: fig8_measured_<S>_VGS<v>.csv, fig8_paper_model_<S>_VGS<v>.csv (Re, Im; S11/S22 Smith rim 1, S12 polar rim 0.6, S21 rim 3)",
            "this work: fig8.py (Step 11b calibration, not refitted), 300 log-spaced frequencies 1-110 GHz",
            "the extracted points carry no frequency: metric = distance in the complex plane from each measured point to the nearest point of each curve (as fig8.py); nearest points found in Python, distances are formulas"])
IDX = {"S11": (0, 0), "S12": (0, 1), "S21": (1, 0), "S22": (1, 1)}
rows, curves = [], []
for q, (i, j) in IDX.items():
    for v in (-3, -2, -1, 0):
        tag = f"VGS{v}" if v else "VGS0"
        m = P(f"fig8_measured_{q}_{tag}"); pm = P(f"fig8_paper_model_{q}_{tag}")
        so = z[f"S_{v}"][:, i, j]; cp = pm[:, 0] + 1j * pm[:, 1]
        for re_, im_ in m:
            pt = re_ + 1j * im_
            a, b = cp[np.argmin(abs(cp - pt))], so[np.argmin(abs(so - pt))]
            rows.append((q, v, re_, im_, a.real, a.imag, b.real, b.imag))
        curves += [("measured [P]", f"{q}, V_GS = {v} V", "Re", "Im", *m.T), ("paper's model [P]", f"{q}, V_GS = {v} V", "Re", "Im", *pm.T),
                   ("this work", f"{q}, V_GS = {v} V", "Re", "Im", so.real, so.imag)]
put(ws, r, 1, "Statistics: mean distance to the nearest curve point, all four V_GS (|S| units)", BOLD)
for jj, h in enumerate(["S-parameter", "rim", "N points", "this work: mean distance", "paper's model: mean distance", "this work / rim"]):
    put(ws, r + 1, 1 + jj, h, BOLD, FILL["head"], align=WRAP)
t0 = r + 2 + 4 + 2
first, last = t0 + 1, t0 + len(rows)
rg = lambda c: f"${c}${first}:${c}${last}"
RIM = {"S11": 1.0, "S12": 0.6, "S21": 3.0, "S22": 1.0}
for k, q in enumerate(IDX):
    rr = r + 2 + k
    put(ws, rr, 1, q); put(ws, rr, 2, RIM[q], fmt="0.0")
    put(ws, rr, 3, f'=COUNTIFS({rg("A")},A{rr})', fmt="0")
    put(ws, rr, 4, f'=AVERAGEIFS({rg("J")},{rg("A")},A{rr})', fmt="0.0000", fill=FILL["ours"])
    put(ws, rr, 5, f'=AVERAGEIFS({rg("I")},{rg("A")},A{rr})', fmt="0.0000", fill=FILL["paper"])
    put(ws, rr, 6, f"=D{rr}/B{rr}", fmt="0.00%")
    SUMMARY.append(("F8", "Fig. 8", q, "|S|", f"C{rr}", f"D{rr}", f"E{rr}", "mean distance to nearest curve point", ""))
hd = ["S-parameter", "V_GS (V)", "measured Re", "measured Im", "paper nearest Re", "paper nearest Im", "ours nearest Re", "ours nearest Im",
      "distance to paper's curve", "distance to our curve"]
fl = [None, None, FILL["meas"], FILL["meas"], FILL["paper"], FILL["paper"], FILL["ours"], FILL["ours"], FILL["calc"], FILL["calc"]]
for jj, h in enumerate(hd):
    put(ws, t0, 1 + jj, h, BOLD, fl[jj] or FILL["head"], align=WRAP)
for k, row in enumerate(rows):
    rr = t0 + 1 + k
    for jj, v in enumerate(row):
        put(ws, rr, 1 + jj, v, fmt=None if jj == 0 else ("0" if jj == 1 else "0.0000"))
    put(ws, rr, 9, f"=SQRT((E{rr}-C{rr})^2+(F{rr}-D{rr})^2)", fmt="0.0000")
    put(ws, rr, 10, f"=SQRT((G{rr}-C{rr})^2+(H{rr}-D{rr})^2)", fmt="0.0000")
raw(ws, 13, curves)
widths(ws)

# ================================================================== Fig. 9: small-signal vs frequency
ws = wb.create_sheet("F9")
z = Z["fig9"]
r = header(ws, "Fig. 9: Device 2 small-signal parameters vs frequency", "V_DS = 3 V, V_GS = -3, -2, -1, 0 V",
           ["measured and paper's model [P]: fig9a_*_S21_dB, fig9b_*_gm_mS, fig9c_*_gds_mS, fig9d_*_H21_dB",
            "this work: fig9.py (Step 11b: RF-device V_OFF shift and U0 from low-f g_m, R_G and fringing C fitted to all four panels) [CALIBRATE]",
            "interpolation in log f; (d) excludes V_GS = -3 V (as fig9.py); all frequencies used"])
PN = {"a": ("S21_dB", "|S21| (dB)", "dB"), "b": ("gm_mS", "g_m = Re(Y21)", "mS"), "c": ("gds_mS", "g_ds = Re(Y22)", "mS"), "d": ("H21_dB", "H21 (dB)", "dB")}
rows, curves = [], []
fz = z["f"] / 1e9
for p_, (q, lab, u) in PN.items():
    for v in (-3, -2, -1, 0):
        s = f"({p_}) {lab}, V_GS = {v} V"
        mm, pp = P(f"fig9{p_}_measured_{q}_VGS{v}"), P(f"fig9{p_}_paper_model_{q}_VGS{v}")
        oy = z[f"{p_}_{v}"]
        ok = not (p_ == "d" and v == -3)
        rows += [(s, x, y, pv, o, ok) for x, y, pv, o in zip(*mm.T, at(mm[:, 0], *pp.T, "logx"), at(mm[:, 0], fz, oy, "logx"))]
        curves += [("measured [P]", s, "f (GHz)", u, *mm.T), ("paper's model [P]", s, "f (GHz)", u, *pp.T)]
        if ok:
            curves.append(("this work", s, "f (GHz)", u, fz, oy))
table_M(ws, r, rows, lambda s: "dB" if ("dB" in s) else "mS", "Fig. 9", lambda s: "excluded (as fig9.py)" if s.startswith("(d)") and "-3 V" in s else "all frequencies",
        groups=[("(a) |S21|, all V_GS", "(a)*", "dB"), ("(b) g_m, all V_GS", "(b)*", "mS"), ("(c) g_ds, all V_GS", "(c)*", "mS"), ("(d) H21, all V_GS", "(d)*", "dB")])
raw(ws, 13, curves)
widths(ws)

# ================================================================== Fig. 10: large signal (Spectre hb)
ws = wb.create_sheet("F10")
z = Z["fig10"]
nA, nB = len(z["A"]), len(z["B"])
r = header(ws, "Fig. 10: Device 1 large signal at 10 GHz, (a) one tone, (b) two tones", "V_DS = 15 V, I_DS = 25 mA [P]; terminations as printed",
           ["measured and paper's model [P]: fig10a_*_Pout_dBm / Gain_dB / PAE_pct, fig10b_*_Pfund_dBm / IM3_dBm / OIP3_over_PDC_dB",
            f"this work: Spectre hb of graded_hemt.va (va/hb_device1.raw: {nA} power points, va/hb2_device1.raw: {nB}), fig10.py definitions",
            "interpolation in P_DEL; points outside our power range are not used"
            + ("" if min(nA, nB) >= 3 else "  |  NOTE: the raw files here hold too few power points; run this script on the Mac (full Spectre sweep) to fill 'this work'")])
cols = {"Pout_dBm": ("a", 1, "dBm"), "Gain_dB": ("a", 2, "dB"), "PAE_pct": ("a", 3, "%"),
        "Pfund_dBm": ("b", 1, "dBm"), "IM3_dBm": ("b", 2, "dBm"), "OIP3_over_PDC_dB": ("b", 3, "dB")}
rows, curves = [], []
for q, (p_, k, u) in cols.items():
    mm, pp = P(f"fig10{p_}_measured_{q}"), P(f"fig10{p_}_paper_model_{q}")
    A = z["A"] if p_ == "a" else z["B"]
    o = at(mm[:, 0], A[:, 0], A[:, k]) if len(A) >= 2 else np.full(len(mm), np.nan)
    s = f"({p_}) {q}"
    rows += [(s, x, y, pv, ov, True) for x, y, pv, ov in zip(*mm.T, at(mm[:, 0], *pp.T), o)]
    curves += [("measured [P]", s, "P_DEL (dBm)", u, *mm.T), ("paper's model [P]", s, "P_DEL (dBm)", u, *pp.T),
               ("this work", s, "P_DEL (dBm)", u, A[:, 0], A[:, k])]
U10 = {f"({v[0]}) {q}": v[2] for q, v in cols.items()}
table_M(ws, r, rows, lambda s: U10[s], "Fig. 10", "inside our P_DEL range")
raw(ws, 13, curves)
widths(ws)

# ================================================================== Fig. 11: gains, f_T / f_MAX
ws = wb.create_sheet("F11")
z = Z["fig11"]
r = header(ws, "Fig. 11: Device 1 (a) H21 and U vs frequency, (b) f_T and f_MAX vs I_DS", "(a) V_GS = 0 V, V_DS = 10 V; (b) V_DS = 10 V",
           ["measured and paper's model [P]: fig11a_*_H21_dB / U_dB, fig11b_*_fT_GHz / fMAX_GHz",
            "this work: fig11.py (R_G = 17.5 ohm, C_GD,Fr = 16.7 fF fitted to Fig. 11(a) only [CALIBRATE]; Fig. 11(b) predicted, -20 dB/dec from 2 GHz)",
            "(a) interpolation in log f; (b) in I_DS (mA/mm)"])
fz = z["f"] / 1e9; rw = z["rows"]
ser = [("(a) H21", "fig11a", "H21_dB", "dB", fz, 20 * np.log10(z["H"]), "logx", "f (GHz)"),
       ("(a) U", "fig11a", "U_dB", "dB", fz, 10 * np.log10(z["U"]), "logx", "f (GHz)"),
       ("(b) f_T", "fig11b", "fT_GHz", "GHz", rw[:, 0], rw[:, 1], "lin", "I_DS (mA/mm)"),
       ("(b) f_MAX", "fig11b", "fMAX_GHz", "GHz", rw[:, 0], rw[:, 2], "lin", "I_DS (mA/mm)")]
rows, curves = [], []
for s, f, q, u, ox, oy, md, xl in ser:
    mm, pp = P(f"{f}_measured_{q}"), P(f"{f}_paper_model_{q}")
    rows += [(s, x, y, pv, o, True) for x, y, pv, o in zip(*mm.T, at(mm[:, 0], *pp.T, md), at(mm[:, 0], ox, oy, md))]
    curves += [("measured [P]", s, xl, u, *mm.T), ("paper's model [P]", s, xl, u, *pp.T), ("this work", s, xl, u, ox, oy)]
table_M(ws, r, rows, lambda s: "dB" if s.startswith("(a)") else "GHz", "Fig. 11", "all points inside our range")
raw(ws, 13, curves)
widths(ws)

# ================================================================== Linearity figures of merit (beyond the paper's figures)
ws = wb.create_sheet("FOM")
fo = json.load(open("fom_results.json"))
r = header(ws, "Linearity figures of merit from the g_m curves (fom.py, Step 13a)", "Device 1 at V_DS = 10 V (Fig. 6(a)); Device 2 at V_DS = 5 V (Fig. 6(b))",
           ["GVS80 / GVS90 = V_GS width where g_m >= 0.8 / 0.9 g_m,max; measured and paper's model computed from the digitized Fig. 6 curves [CALC]",
            "this work: Verilog-A twin with DIBL off (the paper's model has none); values from fom_results.json"])
for jj, h in enumerate(["device", "quantity", "unit", "measured [P, CALC]", "paper's model [P, CALC]", "this work", "ours - measured", "paper - measured"]):
    put(ws, r, 1 + jj, h, BOLD, [None, None, None, FILL["meas"], FILL["paper"], FILL["ours"], FILL["calc"], FILL["calc"]][jj] or FILL["head"], align=WRAP)
rr = r + 1
for dev in ("device1", "device2"):
    d = fo[dev]
    items = [("GVS80", "V", lambda x: x["GVS80_V"]), ("GVS90", "V", lambda x: x["GVS90_V"]),
             ("80 % range, low edge", "V", lambda x: x["range80_V"][0]), ("80 % range, high edge", "V", lambda x: x["range80_V"][1]),
             ("g_m peak at", "V", lambda x: x["gm_peak_V"])]
    for nm, u, fn in items:
        put(ws, rr, 1, "Device 1" if dev == "device1" else "Device 2"); put(ws, rr, 2, nm); put(ws, rr, 3, u)
        for jj, src in enumerate(("measured", "paper's model", "this work")):
            put(ws, rr, 4 + jj, fn(d[src]), fmt="0.000")
        put(ws, rr, 7, f"=F{rr}-D{rr}", fmt="0.000"); put(ws, rr, 8, f"=E{rr}-D{rr}", fmt="0.000")
        if nm.startswith("GVS"):
            SUMMARY.append(("FOM", "Linearity", f"{'Device 1' if dev == 'device1' else 'Device 2'} {nm}", "V", None, f"G{rr}", f"H{rr}",
                            "difference from measured (signed)", ""))
        rr += 1
widths(ws, (12, 24, 8, 16, 16, 14, 14, 14))

# ================================================================== Summary sheet
ws = ws_sum
put(ws, 1, 1, "Summary: this work vs the paper's model, against the same reference points", TITLE)
put(ws, 2, 1, "Every number is a formula linking to the statistics block of its sheet. 'rms paper' is the paper's own model on the same points; "
              "where nothing is measured (Figs. 1, 2, 4, 7(c)) the reference is the paper's curve itself.", NOTE)
hd = ["sheet", "figure", "series", "unit", "N used", "this work", "paper's model", "metric"]
sfill = [FILL["head"]] * 5 + [FILL["ours"], FILL["paper"], FILL["head"]]
for jj, h in enumerate(hd):
    put(ws, 4, 1 + jj, h, BOLD, sfill[jj], align=WRAP)
for k, (sh, fig_, s, u, cn, co, cp, metric, _n) in enumerate(SUMMARY):
    rr = 5 + k
    put(ws, rr, 1, sh); put(ws, rr, 2, fig_); put(ws, rr, 3, s); put(ws, rr, 4, u)
    if cn:
        put(ws, rr, 5, f"='{sh}'!{cn}", fmt="0")
    rel = "relative" in metric
    put(ws, rr, 6, f"='{sh}'!{co}", fmt="0.00%" if rel else "0.0000", fill=FILL["ours"])
    if cp:
        put(ws, rr, 7, f"='{sh}'!{cp}", fmt="0.00%" if rel else "0.0000", fill=FILL["paper"])
    else:
        put(ws, rr, 7, "-")
    put(ws, rr, 8, metric, NOTE)
ws.freeze_panes = "A5"
widths(ws, (8, 12, 44, 16, 9, 13, 13, 40))

# ================================================================== Index sheet
ws = ws_index
lines = [
    ("Nazir et al. 2025: paper vs this work, every data figure", TITLE),
    ("M. S. Nazir et al., 'A Compact Model for Polarization-Graded HEMTs Demonstrating Enhanced Linearity', IEEE TED 72(9), 4795-4801, 2025", FONT),
    ("Built by export_compare_xlsx.py (repo Graded-GaN-HEMT-Model). Nothing here is typed by hand: paper data from paper_data/*.csv, ours from the model, Spectre and our TCAD files.", NOTE),
    ("", FONT),
    ("Labels", BOLD),
    ("[P] paper: measured symbols and the paper's model lines, read from the PDF's vector drawing (exact plotted positions)", FONT),
    ("this work: our compact model in Python (Verilog-A twin), Spectre hb for Fig. 10, our Sentaurus TCAD for Figs. 1(a), 2(b) and the TCAD series in Fig. 6(b)", FONT),
    ("[CALC] linear interpolation of a curve at the reference x (log f for frequency axes, log y for the log-scale Figs. 1(b), 4); err = ours - reference", FONT),
    ("Colours: grey = measured, blue = paper's model, orange = this work, yellow = formulas (errors)", FONT),
    ("", FONT),
    ("How each data sheet is laid out", BOLD),
    ("Rows 1-4: title, bias, sources, rule. Then the statistics block (formulas), then the long comparison table (series, x, reference, curves at x, errors, use flag).", FONT),
    ("To the right (from column K or M): plot-ready x-y column pairs for every curve (measured, paper's model, this work), ready for Origin.", FONT),
    ("'use' = 1 where the point is inside the stated window and every curve exists at that x; rms uses those rows only, so ours and the paper's model are judged on the same points.", FONT),
    ("", FONT),
    ("Sheets", BOLD),
]
sheets = [("Summary", "all rms / distance numbers in one table"),
          ("F1a", "Fig. 1(a) electron density vs depth, paper vs our TCAD (Sec. II runs n2-n4); layer edges"),
          ("F2b", "Fig. 2(b) E_C, E_V vs depth (and inset), paper vs our TCAD n4"),
          ("F1b", "Fig. 1(b) Fermi integral: numerical markers, Eq. (2), first and second derivatives"),
          ("F4", "Fig. 4(a) regional solutions Eqs. (9), (10), (13); Fig. 4(b) total charge vs V_GS"),
          ("F6a", "Fig. 6(a) Device 1 transfer and g_m"), ("F7a", "Fig. 7(a) Device 1 output"),
          ("F6b", "Fig. 6(b) Device 2 transfer and G_M (model and our TCAD n7)"), ("F6c", "Fig. 6(c) Device 2 G_M, G_M2, G_M3"),
          ("F7b", "Fig. 7(b) Device 2 output"), ("F7c", "Fig. 7(c) theta_SAT2 study (paper's model only)"),
          ("F8", "Fig. 8 S-parameters (complex plane)"), ("F9", "Fig. 9 S21, g_m, g_ds, H21 vs frequency"),
          ("F10", "Fig. 10 large signal: P_out, gain, PAE, two-tone"), ("F11", "Fig. 11 H21, U vs f; f_T, f_MAX vs I_DS"),
          ("FOM", "linearity figures of merit (GVS80, GVS90) from Fig. 6")]
not_data = ("Not data figures (nothing to digitize): Fig. 2(a) (linear mole-fraction sketch, x = 0 -> 0.27 over the 6 nm grade [P, text]), "
            "Fig. 3 (band and charge sketch), Fig. 5 (device schematics).")
r_ = 1
for t, f in lines:
    put(ws, r_, 1, t, f); r_ += 1
for nm, d in sheets:
    c = put(ws, r_, 1, nm, BOLD)
    c.hyperlink = f"#'{nm}'!A1"
    put(ws, r_, 2, d); r_ += 1
r_ += 1
put(ws, r_, 1, not_data, NOTE); r_ += 1
put(ws, r_, 1, "Printed-figure notes: Figs. 1(a), 2(b) x axis printed 'mm', values um; Fig. 6(b), 6(c) G_M axis printed 'mS' / 'S', values per mm.", NOTE)
ws.column_dimensions["A"].width = 12
ws.column_dimensions["B"].width = 100

os.makedirs("results", exist_ok=True)
wb.calculation.fullCalcOnLoad = True          # Excel computes every formula when the file opens
wb.save(OUTFILE)
print(f"saved {OUTFILE}: {len(wb.sheetnames)} sheets, {len(SUMMARY)} summary rows")
