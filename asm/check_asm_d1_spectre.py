"""
check_asm_d1_spectre.py - the fitted ASM-HEMT Device 1 card (asm_device1.json) in Spectre asm_gan against asm_dc.py.

    python3 asm/check_asm_d1_spectre.py write          -> asm/asm_d1_fit.scs (netlist, full precision card)
    python3 asm/check_asm_d1_spectre.py <raw file>     -> compare; writes asm/spectre_asm_d1_fit.csv
On the Spectre machine: spectre asm_d1_fit.scs -format nutascii -raw asm_d1_fit.raw
Sweeps: transfer at V_DS = 10 V, V_GS -2 ... +3 V (0.1 V); output curves V_GS = -1 ... +3 V (0.5 V), V_DS 0 ... 10 V (0.5 V),
as Figs. 6(a) and 7(a) of Nazir et al., IEEE TED 72(9), 2025 [P]. I_D = -I(Vd:p).
Criterion (Step 10a, as for the graded Verilog-A): relative difference |I_py - I_sp| / max(|I_sp|, 1e-3 x I_max) below 1e-4 on
the transfer curve at the fitted bias (V_DS = 10 V) and below 5e-3 on the other sweeps. Spectre's default reltol is 1e-3, and
the output-curve differences sit at the knees (12 Dec: 5.3e-4 at V_GS 0, V_DS 1 V; 6e-6 at 10 V).
"""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from asm_dc import ids

j = json.load(open(os.path.join(HERE, "asm_device1.json")))
CARD = dict(j["fixed"], **j["fitted [CALIBRATE]"])
CARD["mexpaccd"], CARD["rdc"] = CARD["mexpaccs"], CARD["rsc"]
INST = ("l", "w", "nf")
VGS_OUT = [-1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]


def write():
    mp = {k: v for k, v in CARD.items() if k not in INST}
    model = " \\\n  ".join(" ".join(f"{k}={v:.12g}" for k, v in list(mp.items())[i:i + 4]) for i in range(0, len(mp), 4))
    L = ["simulator lang=spectre", "global 0", "// asm_d1_fit.scs - fitted ASM-HEMT Device 1 card (asm/asm_device1.json), written by check_asm_d1_spectre.py",
         "parameters vgs=0 vds=10", "Vg (g 0) vsource dc=vgs", "Vd (d 0) vsource dc=vds",
         f"model d1asm asm_gan shmod=0 trapmod=0 gatemod=0 \\\n  {model}",
         f"M1 (d g 0 0) d1asm l={CARD['l']:.12g} w={CARD['w']:.12g} nf={int(CARD['nf'])}", "save Vd:p",
         "transfer dc param=vgs start=-2 stop=3 step=0.1"]
    for k, vg in enumerate(VGS_OUT):
        L += [f"set_k{k} alter param=vgs value={vg}", f"out_k{k} dc param=vds start=0 stop=10 step=0.5"]
    open(os.path.join(HERE, "asm_d1_fit.scs"), "w").write("\n".join(L) + "\n")
    print("wrote asm/asm_d1_fit.scs")


def read_raw(path):
    txt = open(path).read(); plots = {}
    for block in re.split(r"(?m)^Plotname:", txt)[1:]:
        name = re.search(r"`(\w+)'", block.splitlines()[0]).group(1)
        nv = int(re.search(r"No\. Variables:\s*(\d+)", block).group(1))
        head = re.split(r"(?m)^Variables:", block.split("Values:", 1)[0], maxsplit=1)[1]
        names = [ln.split()[1] for ln in head.strip().splitlines() if ln.split()][:nv]
        vals = re.split(r"(?m)^(?:Title|Date):", block.split("Values:", 1)[1])[0]
        tok = np.array([float(t) for t in vals.replace(",", " ").split()])
        plots[name] = (names, tok[: (len(tok) // (nv + 1)) * (nv + 1)].reshape(-1, nv + 1)[:, 1:])
    return plots


def compare(path):
    P = read_raw(path); rows = []
    names, a = P["transfer"]
    rows += [("transfer", vg, 10.0, -i) for vg, i in zip(a[:, 0], a[:, names.index("Vd:p")])]
    for k, vg in enumerate(VGS_OUT):
        names, a = P[f"out_k{k}"]
        rows += [(f"out_k{k}", vg, vd, -i) for vd, i in zip(a[:, 0], a[:, names.index("Vd:p")])]
    sp = np.array([r[3] for r in rows]); py = np.array([ids(r[1], r[2], CARD) for r in rows])
    floor = 1e-3 * np.abs(sp).max()
    rel = np.abs(py - sp) / np.maximum(np.abs(sp), floor)
    with open(os.path.join(HERE, "spectre_asm_d1_fit.csv"), "w") as f:
        f.write(f"# Spectre asm_gan, fitted Device 1 card (asm_device1.json), asm_d1_fit.scs; raw: {os.path.basename(path)}\n")
        f.write("sweep,VGS_V,VDS_V,ID_spectre_A,ID_python_A\n")
        for r, p in zip(rows, py):
            f.write(f"{r[0]},{r[1]:.4f},{r[2]:.4f},{r[3]:.9e},{p:.9e}\n")
    for tag in ("transfer", "out"):
        m = np.array([r[0].startswith(tag) for r in rows])
        k = int(np.argmax(rel[m]))
        print(f"{tag:8s} {m.sum():3d} points: max rel diff {rel[m].max():.2e} at V_GS {np.array(rows, dtype=object)[m][k][1]:+.2f}, "
              f"V_DS {np.array(rows, dtype=object)[m][k][2]:.2f};  max |diff| {np.abs(py - sp)[m].max() * 1e3:.4f} mA")
    mt = np.array([r[0] == "transfer" for r in rows])
    ok = rel[mt].max() < 1e-4 and rel[~mt].max() < 5e-3
    print(("PASS" if ok else "FAIL") + " (Step 10a: transfer 1e-4, outputs 5e-3)")
    print("I_D at V_GS 0 / +3 V, V_DS 10 V (Spectre, mA): %.3f / %.3f" % tuple(1e3 * sp[[i for i, r in enumerate(rows) if r[0] == 'transfer' and abs(r[1] - v) < 1e-6][0]] for v in (0.0, 3.0)))
    print("saved asm/spectre_asm_d1_fit.csv")


if __name__ == "__main__":
    write() if sys.argv[1:] == ["write"] else compare(sys.argv[1])
