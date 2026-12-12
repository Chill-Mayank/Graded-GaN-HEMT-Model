"""
freeze_check.py - recompute the numbers of GCON v8 (Tables I, III, IV and the charge section) from committed inputs and
compare them with the values printed in the paper.  12 Dec 2026 freeze.

Every value is recomputed from the fitted cards and the digitized data [P], on the same points and rms definitions as the
fits (fit.py, fit2.py / fit2_dibl.py, asm/fit_asm_d1.py, asm/fit_asm_d2.py). "paper" is the value as printed in v9 (v8 had ASM GVS80 1.37, ASM 1-step charge 24 % at 0 V and TCAD 94 mV/dec: corrected);
"tol" is half of its last printed digit. Table III's derivative rows come from gm3_table.py (rerun separately).
Run from the repo root:  python3 gcon/freeze_check.py   (sets GAN_DEVICE / GAN_CG itself)  -> gcon/data/freeze_check.json
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "asm")]; os.chdir(ROOT)
if (sys.argv[1] if len(sys.argv) > 1 else "d2") == "d2":
    os.environ["GAN_DEVICE"], os.environ["GAN_CG"] = "2", "dt"
if os.environ.get("GAN_DEVICE") == "2":
    import fit2 as F
    import fit2_dibl as D
import fom
from asm_dc import ids, DEFAULTS

L = lambda n: np.loadtxt(f"paper_data/{n}.csv", delimiter=",", skiprows=3)
ROWS = []


def chk(label, value, paper, digits):
    tol = 0.5 * 10 ** (-digits)
    ok = abs(round(value, digits) - paper) <= tol + 1e-12
    ROWS.append(dict(item=label, recomputed=round(float(value), digits + 2), paper=paper, ok=bool(ok)))


def gvs80(v, g):
    return float(fom.gvs(np.asarray(v), np.asarray(g), 0.8)[0])


# ---------------- Device 2 (V_DS = 5 V; Fig. 6(b), 7(b) [P]); rms from the fits' own functions
MODE = sys.argv[1] if len(sys.argv) > 1 else "d2"
if MODE == "d2":
    import fit_asm_d2 as A
    pg = list(json.load(open(D.PARAMS))["fitted [CALIBRATE]"].values()); tw = D.twin(pg)
    pa = list(json.load(open("asm/asm_device2.json"))["fitted [CALIBRATE]"].values())
    c2 = json.load(open("asm/asm_device2_2step.json"))
    card2 = dict(DEFAULTS, **c2["fixed"], **c2["step1 [CALIBRATE to TCAD]"], **c2["step2 [CALIBRATE to P]"])
    card2.setdefault("mexpaccd", card2["mexpaccs"]); card2.setdefault("rdc", card2["rsc"])
    vg = np.arange(-1.8, 1.3, 0.005)                              # GVS80 grid and derivative as d7_check.py
    g80 = lambda f: gvs80(vg, np.gradient([f(x) for x in vg], vg))
    ri, rg = D.rms(pg); chk("D2 Table III graded: rms I_D mA", ri, 0.18, 2); chk("D2 Table III graded: rms G_M mS", rg, 0.94, 2)
    chk("D2 Table III graded: Fig 7(b) mA", D.rms_out(pg, 1), 1.40, 2)
    chk("D2 Table III graded: GVS80 V", g80(lambda x: tw.id_ext(x, 5.0)), 1.49, 2)
    ri, rg = A.rms(pa); chk("D2 Table III ASM 1-step: rms I_D mA", ri, 0.25, 2); chk("D2 Table III ASM 1-step: rms G_M mS", rg, 0.88, 2)
    chk("D2 Table III ASM 1-step: Fig 7(b) mA", A.rms_out(pa, 1), 1.16, 2)
    chk("D2 Table III ASM 1-step: GVS80 V", g80(lambda x: ids(x, 5.0, A.card(pa))), 1.38, 2)
    r2 = c2["rms"]
    chk("D2 Table III ASM 2-step: rms I_D mA (stored)", r2["fig6b_ID_mA"], 0.25, 2)
    chk("D2 Table III ASM 2-step: rms G_M mS (stored)", r2["fig6b_gM_mS"], 0.94, 2)
    chk("D2 Table III ASM 2-step: Fig 7(b) mA (stored)", r2["fig7b_ID_mA_labels_from_fig6b"], 1.21, 2)
    chk("D2 Table III ASM 2-step: GVS80 V", g80(lambda x: ids(x, 5.0, card2)), 1.45, 2)
    pri, prg = F.paper_rms()
    chk("D2 Table III [1]: rms I_D mA", pri, 0.25, 2); chk("D2 Table III [1]: rms G_M mS", prg, 0.76, 2)
    idm = L("fig6b_measured_ID"); o = np.argsort(idm[:, 0])
    chk("D2 GVS80 measured V (dI_D/dV_GS)", gvs80(idm[o, 0], np.gradient(idm[o, 1], idm[o, 0])), 1.33, 2)
    gm_pub = L("fig6b_paper_model_gm"); o = np.argsort(gm_pub[:, 0])
    chk("D2 GVS80 [1] V", gvs80(gm_pub[o, 0], gm_pub[o, 1]), 1.21, 2)

# ---------------- Device 2 charge at V_DS = 0.05 V (charge_curves.py output vs TCAD n8)
if MODE == "d2":
  ch = np.loadtxt("gcon/data/charge_models.csv", delimiter=",", skiprows=2)
  tc = np.loadtxt("gcon/data/dev2_n8_ns_all19.csv", delimiter=",", skiprows=3)
  tcad = lambda v: 10 ** np.interp(v, tc[:, 0], np.log10(tc[:, 1]))
  mod = lambda col, v: 10 ** np.interp(v, ch[:, 0], np.log10(ch[:, col]))
  chk("D2 charge graded vs TCAD at 0 V (%)", 100 * (1 - mod(1, 0.0) / tcad(0.0)), 5, 0)
  chk("D2 charge graded vs TCAD at 0.4 V (%)", 100 * (1 - mod(1, 0.4) / tcad(0.4)), 12, 0)
  chk("D2 charge ASM 1-step vs TCAD at 0 V (%)", 100 * (1 - mod(2, 0.0) / tcad(0.0)), 26, 0)
  chk("D2 charge ASM 2-step vs TCAD at 0 V (%)", 100 * (1 - mod(3, 0.0) / tcad(0.0)), 24, 0)
  chk("D2 charge ASM 1-step vs TCAD at 0.4 V (%)", 100 * (1 - mod(2, 0.4) / tcad(0.4)), 30, 0)
  chk("D2 charge ASM 2-step vs TCAD at 0.4 V (%)", 100 * (1 - mod(3, 0.4) / tcad(0.4)), 28, 0)
  chk("D2 charge ASM 1-step / TCAD at -1 V (x)", mod(2, -1.0) / tcad(-1.0), 24, 0)
  ssi = lambda f, a, b: 1e3 * (b - a) / (np.log10(f(b)) - np.log10(f(a)))        # same interval for both
  chk("D2 subthreshold slope ASM 1-step, -1.3..-1.1 V (mV/dec)", ssi(lambda v: mod(2, v), -1.3, -1.1), 135, 0)
  chk("D2 subthreshold slope TCAD, -1.3..-1.1 V (mV/dec)", ssi(tcad, -1.3, -1.1), 88, 0)

# ---------------- Device 1 (V_DS = 10 V; Fig. 6(a), 7(a) [P]); same points as fit.py, in its own process
if MODE == "d2":
    import subprocess
    env = dict(os.environ, GAN_DEVICE="1"); env.pop("GAN_CG", None)
    out = subprocess.run([sys.executable, __file__, "d1"], env=env, capture_output=True, text=True)
    ROWS += json.loads(out.stdout.strip().splitlines()[-1]) if out.returncode == 0 else [dict(item="D1 subprocess failed: " + out.stderr[-300:], recomputed=0, paper=0, ok=False)]
    bad = [r for r in ROWS if not r["ok"]]
    for r in ROWS:
        print(f"{'ok ' if r['ok'] else 'XX '} {r['item']:56s} recomputed {r['recomputed']:<10g} paper {r['paper']}")
    print(f"\n{len(ROWS) - len(bad)} of {len(ROWS)} match the printed value")
    json.dump(ROWS, open("gcon/data/freeze_check.json", "w"), indent=1)
    sys.exit(0)
import fit as G
import fit_asm_d1 as A1
pg1 = list(json.load(open("params_device1.json"))["fitted [CALIBRATE]"].values())
a1 = json.load(open("asm/asm_device1.json")); card_a = dict(DEFAULTS, **a1["fixed"], **a1["fitted [CALIBRATE]"])
af = json.load(open("asm/asm_device1_free.json")); card_f = dict(card_a, **af["fitted"])
for c in (card_a, card_f):
    c["mexpaccd"], c["rdc"], c["u0accd"] = c["mexpaccs"], c["rsc"], c["u0accs"]       # as gcon/d1_curves.py


def d1_scores(f_mA):
    gm = lambda v: (f_mA(v + 0.01, 10.0) - f_mA(v - 0.01, 10.0)) / 0.02
    ri = np.sqrt(np.mean([(f_mA(v, 10.0) - i) ** 2 for v, i in G.id6]))
    rg = np.sqrt(np.mean([(gm(v) - g) ** 2 for v, g in G.gm6]))
    ro = np.sqrt(np.mean([(f_mA(v, vd) - i) ** 2 for v, vd, i in G.out7]))
    vg = np.round(np.arange(-2.0, 3.0001, 0.02), 3); g = np.array([gm(v) for v in vg])
    return ri, rg, ro, float(vg[np.argmax(g)]), gvs80(vg, g)


models1 = {"graded": lambda v, vd: G.model_id(pg1, v, vd), "ASM U0 Hall": lambda v, vd: ids(v, vd, card_a) * 1e3,
           "ASM free": lambda v, vd: ids(v, vd, card_f) * 1e3}
paper1 = {"graded": (0.48, 0.90, 1.04, 0.24, 2.70), "ASM U0 Hall": (1.87, 3.48, 2.89, 1.18, 3.06),
          "ASM free": (1.32, 2.48, 2.06, 0.96, 3.32)}
for k, f in models1.items():
    s = d1_scores(f)
    for lab, val, pv in zip(("rms I_D 10 V mA", "rms g_m mS", "rms I_D output mA", "g_m peak V", "GVS80 V"), s, paper1[k]):
        chk(f"D1 Table IV {k}: {lab}", val, pv, 2)
pi, pgm, po7 = L("fig6a_paper_model_ID"), L("fig6a_paper_model_gm"), L("fig7a_paper_model")
chk("D1 Table IV [1]: rms I_D 10 V mA", np.sqrt(np.mean((np.interp(G.id6[:, 0], pi[:, 0], pi[:, 1]) - G.id6[:, 1]) ** 2)), 0.51, 2)
chk("D1 Table IV [1]: rms g_m mS", np.sqrt(np.mean((np.interp(G.gm6[:, 0], pgm[:, 0], pgm[:, 1]) - G.gm6[:, 1]) ** 2)), 0.96, 2)
r7 = []
for v, vd, i in G.out7:                                   # only points inside the published curve's V_DS range (171 of 180)
    c = po7[np.isclose(po7[:, 0], v)]; c = c[np.argsort(c[:, 1])]
    if len(c) and c[0, 1] <= vd <= c[-1, 1]:
        r7.append(np.interp(vd, c[:, 1], c[:, 2]) - i)
print("published output points:", len(r7), file=sys.stderr)
chk("D1 Table IV [1]: rms I_D output mA", np.sqrt(np.mean(np.square(r7))), 1.28, 2)
m = L("fig6a_measured_gm")
chk("D1 measured g_m peak V", m[np.argmax(m[:, 1]), 0], 0.30, 2); chk("D1 measured GVS80 V", gvs80(m[:, 0], m[:, 1]), 2.89, 2)
chk("Table I ASM TBAR Device 1 (nm)", card_a["tbar"] * 1e9, 13.9, 1)

print(json.dumps(ROWS))
