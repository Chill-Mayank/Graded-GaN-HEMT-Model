"""
extract_fig1a_2b.py - provenance of the CSVs for Figs. 1(a) and 2(b) of Nazir et al., IEEE TED 72(9) 2025 (the TCAD
cuts the paper's model is built on). Reads the plotted curves straight from the PDF's vector drawing with PyMuPDF.
Run:  python3 paper_data/extract_fig1a_2b.py PATH/TO/paper.pdf [OUTDIR]      (needs: pip install pymupdf)

Axis calibration (page 2 of the IEEE PDF, PDF points):
  Fig. 1(a): axes box = clip path [71.00, 58.65, 168.43, 130.08]. The frame, ticks, labels and the layer shading are a
             raster image; the electron-density line is vector. x: frame left = 1.08, right = 1.00 (tick-label centres
             71.11, 95.44, 119.80, 144.16 pt, 24.35 pt per 0.02, agree to 0.1 pt). y: n = 0 at the line's flat level in
             the gate (125.58 pt); 4.4615 pt per 10^18 cm^-3 from the eight tick-label centres (0 ... 14).
             Layer edges from the colour change of the shading along y = 97.5 pt (1200 dpi raster, +-0.06 pt).
  Fig. 2(b): axes box = clip path [451.44, 56.85, 551.93, 129.76], x 1.08 -> 1.00, E -4 -> 2 eV (tick-label centres
             agree to 0.3 pt). Inset: clip [498.01, 85.71, 531.49, 107.97], x 1.045 -> 1.035; E = -0.1 eV at the bottom,
             8.89 pt per 0.1 eV (label spacing), so the top is +0.150 eV.
  The E_F dashed line is not in the vector drawing; E_F = 0 at V_GS = V_DS = 0 [P].
Printed x-axis unit is "mm"; the values are um (barrier 9 nm, grade 6 nm) [printed-unit error].
"""
import sys
import os
import numpy as np
import pymupdf as fitz

pdf = sys.argv[1] if len(sys.argv) > 1 else "paper.pdf"
out = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
page = fitz.open(pdf)[1]
DARKRED, NAVY = (0.63, 0.0, 0.0), (0.13, 0.27, 0.41)


def strokes(col, width=None):
    """Point lists of every stroked path of this colour (optionally this line width), duplicates removed."""
    res = []
    for d in page.get_drawings():
        if d["type"] != "s" or not d["color"]:
            continue
        if max(abs(a - b) for a, b in zip(d["color"], col)) > 0.01:
            continue
        if width is not None and abs((d["width"] or 0) - width) > 0.02:
            continue
        P = []
        for it in d["items"]:
            for q in (it[1], it[-1]):
                if not P or abs(P[-1][0] - q.x) + abs(P[-1][1] - q.y) > 1e-6:
                    P.append((q.x, q.y))
        res.append((d["rect"], np.array(P)))
    return res


def inside(P, box):
    x0, y0, x1, y1 = box
    return P[(P[:, 0] >= x0 - 1e-6) & (P[:, 0] <= x1 + 1e-6) & (P[:, 1] >= y0 - 1e-6) & (P[:, 1] <= y1 + 1e-6)]


def save(name, header, cols, comment):
    a = np.column_stack(cols)
    with open(os.path.join(out, name), "w") as f:
        f.write("# Nazir et al., IEEE TED 72(9) 2025, " + comment + "\n")
        f.write("# read from the PDF's vector drawing (exact plotted positions), extracted 2026-12-01 (extract_fig1a_2b.py)\n")
        f.write(header + "\n")
        for r in a:
            f.write(",".join(f"{v:.6g}" for v in r) + "\n")
    print(f"{name}: {len(a)} points")


# ---- Fig. 1(a): electron density vs vertical position, V_GS = V_DS = 0 [P]
B1 = (71.00, 58.65, 168.43, 130.08)
mx1 = lambda x: 1.08 - (x - B1[0]) / (B1[2] - B1[0]) * 0.08                 # um
my1 = lambda y: (125.58 - y) / 4.4615                                        # 1e18 cm^-3
P = np.vstack([inside(p, B1) for r, p in strokes(DARKRED, 0.9) if r.x1 < 200 and r.height > 5])
P = P[np.argsort(P[:, 0])]
x, n = mx1(P[:, 0]), my1(P[:, 1])
save("fig1a_electron_density.csv", "position_um,n_1e18_cm3", [x, n],
     "Fig. 1(a): TCAD electron density vs vertical position, graded HEMT, V_GS = 0 V, V_DS = 0 V; printed x unit 'mm', values um")
edges = [mx1(v) for v in (101.48, 112.64, 119.72)]
with open(os.path.join(out, "fig1a_layers.csv"), "w") as f:
    f.write("# Nazir et al., IEEE TED 72(9) 2025, Fig. 1(a): layer shading (gate, AlGaN barrier, graded AlGaN, GaN), edges in um\n")
    f.write("# read from the raster shading (colour change along y = 97.5 pt, 1200 dpi), extracted 2026-12-01 (extract_fig1a_2b.py)\n")
    f.write("layer,from_um,to_um,thickness_nm\n")
    rows = [("gate", 1.08, edges[0]), ("AlGaN barrier", edges[0], edges[1]), ("graded AlGaN", edges[1], edges[2]),
            ("GaN", edges[2], 1.00)]
    for nm, a, b in rows:
        f.write(f"{nm},{a:.5f},{b:.5f},{(a - b) * 1e3:.2f}\n")
print("fig1a_layers.csv: barrier %.2f nm, graded %.2f nm" % ((edges[0] - edges[1]) * 1e3, (edges[1] - edges[2]) * 1e3))

# ---- Fig. 2(b): E_C and E_V vs position, V_GS = V_DS = 0 [P]
B2 = (451.44, 56.85, 551.93, 129.76)
mx2 = lambda x: 1.08 - (x - B2[0]) / (B2[2] - B2[0]) * 0.08
my2 = lambda y: -4.0 + (B2[3] - y) / (B2[3] - B2[1]) * 6.0
for col, w, nm in ((DARKRED, 0.91, "EC"), (NAVY, 0.91, "EV")):
    P = np.vstack([inside(p, B2) for r, p in strokes(col, w) if r.x0 > 400])
    P = P[np.argsort(P[:, 0], kind="stable")]
    save(f"fig2b_{nm}_eV.csv", f"position_um,{nm}_eV", [mx2(P[:, 0]), my2(P[:, 1])],
         f"Fig. 2(b): TCAD {'conduction' if nm == 'EC' else 'valence'} band edge vs position, V_GS = 0 V, V_DS = 0 V, E_F = 0; "
         "printed x unit 'mm', values um")
BI = (498.01, 85.71, 531.49, 107.97)
mxi = lambda x: 1.045 - (x - BI[0]) / (BI[2] - BI[0]) * 0.010
myi = lambda y: -0.1 + (BI[3] - y) / 88.9
P = np.vstack([inside(p, BI) for r, p in strokes(DARKRED, 0.73)])
P = P[np.argsort(P[:, 0], kind="stable")]
save("fig2b_inset_EC_eV.csv", "position_um,EC_eV", [mxi(P[:, 0]), myi(P[:, 1])],
     "Fig. 2(b) inset: E_C near the graded/GaN interface (1.045-1.035 um), V_GS = V_DS = 0; printed x unit 'mm', values um")
