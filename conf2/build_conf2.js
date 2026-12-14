// build_conf2.js - second conference paper (implementation, RF verification, TCAD inputs), IEEE conference layout
// (US Letter, two columns, Times New Roman 10 pt). Layout helpers copied from gcon/build_paper.js.
// Run from the repo root after python3 conf2/plot_conf2.py:  node conf2/build_conf2.js conf2 [out.docx]  -> conf2/conf2_draft.docx
// With figdir (holding the fig*.png of plot_conf2.py) the figures are embedded; without it, boxed placeholders.
// Every number in the text comes from conf2/data/numbers.json, the repo README tables or the files they cite.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle,
  ShadingType, SectionType, ImageRun, VerticalAlign,
} = require("docx");

const FIGDIR = process.argv[2] || null;
const OUT = path.join(__dirname, process.argv[3] || "conf2_draft.docx");
const COLW = 5040;                               // dxa, one column: (8.5 - 2*0.625 - 0.25) in / 2

// runs: "_{x}" subscript, "^{x}" superscript, "*x*" italic
function runs(t, o = {}) {
  const out = [];
  const re = /(_\{[^}]*\}|\^\{[^}]*\}|\*[^*]+\*)/g;
  let last = 0, m;
  while ((m = re.exec(t)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: t.slice(last, m.index), ...o }));
    const s = m[0];
    if (s.startsWith("_{")) out.push(new TextRun({ text: s.slice(2, -1), subScript: true, ...o }));
    else if (s.startsWith("^{")) out.push(new TextRun({ text: s.slice(2, -1), superScript: true, ...o }));
    else out.push(new TextRun({ text: s.slice(1, -1), ...o, italics: true }));
    last = m.index + s.length;
  }
  if (last < t.length) out.push(new TextRun({ text: t.slice(last), ...o }));
  return out;
}
const P = (t, o = {}) => new Paragraph({ children: runs(t, o.run || {}), alignment: o.align || AlignmentType.JUSTIFIED,
  indent: o.noindent ? undefined : { firstLine: 202 }, spacing: { after: 0, line: 240 }, keepNext: o.keepNext });
const H1 = (t) => new Paragraph({ children: [new TextRun({ text: t, smallCaps: true })], alignment: AlignmentType.CENTER,
  spacing: { before: 160, after: 80 }, keepNext: true });
const H2 = (t) => new Paragraph({ children: [new TextRun({ text: t, italics: true })], spacing: { before: 80, after: 40 }, keepNext: true });
const EQ = (t, n) => new Paragraph({ children: [...runs(t), new TextRun({ text: `\t(${n})` })], alignment: AlignmentType.CENTER,
  tabStops: [{ type: "right", position: COLW }], spacing: { before: 60, after: 60 } });
const CAP = (t) => new Paragraph({ children: runs(t, { size: 16 }), alignment: AlignmentType.JUSTIFIED, spacing: { before: 40, after: 120 } });
const TCAP = (n, t) => [
  new Paragraph({ children: [new TextRun({ text: `TABLE ${n}`, size: 16 })], alignment: AlignmentType.CENTER, spacing: { before: 120, after: 0 }, keepNext: true }),
  new Paragraph({ children: [new TextRun({ text: t, size: 16, smallCaps: true })], alignment: AlignmentType.CENTER, spacing: { after: 40 }, keepNext: true }),
];
const thin = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
function table(rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: widths, alignment: AlignmentType.CENTER,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0,
      children: r.map((c, j) => new TableCell({
        width: { size: widths[j], type: WidthType.DXA },
        margins: { top: 20, bottom: 20, left: 50, right: 50 },
        borders: { top: i === 0 ? thin : none, bottom: (i === 0 || i === rows.length - 1) ? thin : none, left: none, right: none },
        children: [new Paragraph({ children: runs(c, { size: 15, bold: i === 0 }), alignment: j === 0 ? AlignmentType.LEFT : AlignmentType.CENTER })],
      })),
    })),
  });
}
function figure(file, wIn, hIn, label) {
  if (FIGDIR && fs.existsSync(path.join(FIGDIR, file))) {
    return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120 }, keepNext: true,
      children: [new ImageRun({ type: "png", data: fs.readFileSync(path.join(FIGDIR, file)),
        transformation: { width: wIn * 96, height: hIn * 96 }, altText: { title: label, description: label, name: file } })] });
  }
  const b = { style: BorderStyle.SINGLE, size: 6, color: "808080", space: 8 };
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 0 }, keepNext: true,
    border: { top: b, bottom: b, left: b, right: b },
    children: [new TextRun({ text: `[${label}: insert conf2/${file} (python3 conf2/plot_conf2.py)]`, size: 16, color: "606060" })] });
}


// ------------------------------------------------------------------ front matter (one column)
const front = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
    children: [new TextRun({ text: "From Paper to Circuit Simulator: A Verified Verilog-A Implementation of a Compact Model for Polarization-Graded GaN HEMTs", size: 48 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
    children: [new TextRun({ text: "Mayank Ratnakar, Nikhil Chander, and Nitanshu Chauhan", size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
    children: [new TextRun({ text: "Department of Electronics and Communication Engineering, Indian Institute of Technology Bhilai, Durg 491002, India", size: 18, italics: true })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 },
    children: [new TextRun({ text: "[e-mail addresses]", size: 18 })] }),
];
const PENDING = (t) => new Paragraph({ children: runs(t, { color: "C00000" }), alignment: AlignmentType.JUSTIFIED,
  indent: { firstLine: 202 }, spacing: { after: 0, line: 240 } });

// ------------------------------------------------------------------ body (two columns)
const body = [
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 60 }, children: [
    new TextRun({ text: "Abstract", bold: true, italics: true, size: 18 }),
    new TextRun({ text: "—A compact model is useful for design only once it runs in a circuit simulator. We implement the recently published compact model for polarization-graded GaN HEMTs of Nazir et al. in Verilog-A, verify it in Cadence Spectre at DC, in S-parameters and in harmonic balance, and test it against the measured DC, small-signal and large-signal data of the published work. Three published properties matter in practice. Its closed-form channel charge has no real root over part of the bias range, which leaves a 16-mS notch in the transconductance of a 0.7-µm device; a safeguarded numerical charge solution removes it. Its terminal charges are not source–drain symmetric: the ratio of gate–drain to gate–source capacitance tends to 1.12–1.34 instead of 1 at zero drain bias. Its intrinsic gate–drain capacitance vanishes in saturation, so RF accuracy rests on fringing capacitances. With drain-induced barrier lowering taken from Sentaurus TCAD, not fitted, the output curves of a 50-nm device are predicted within 1.40 mA rms; across 50–200 nm in TCAD, the 50-nm parameters do not track the threshold, and the extrapolated threshold shift is not a valid DIBL input. The Verilog-A model matches its Python reference within 0.08 % at DC and 0.05 dB in S-parameters. Against the measurement, it fits |S21| of the 50-nm device to 110 GHz and the current gain of the 0.7-µm device more closely than the published model, but the 50-nm admittances less closely, and no memoryless model can reproduce the published two-tone intermodulation from the published transconductance.", bold: true, size: 18 }),
  ] }),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120 }, children: [
    new TextRun({ text: "Index Terms", bold: true, italics: true, size: 18 }),
    new TextRun({ text: "—Compact model, GaN HEMT, polarization grading, RF, Spectre, TCAD, Verilog-A.", bold: true, size: 18 }),
  ] }),

  H1("I. Introduction"),
  P("Grading the aluminium fraction of a GaN HEMT spreads its polarization charge through the graded layer, and the channel electrons follow it as a three-dimensional slab [3]. The transconductance *g*_{m} then stays near its peak over a wider gate-voltage range, which lowers intermodulation distortion. Nazir *et al.* [1] published the first compact model built for this physics and validated it against measured DC, S-parameter and large-signal data on two graded devices [9], [10]."),
  P("A compact model becomes a design tool only when it runs robustly in a circuit simulator at every bias, conserves charge, and takes inputs that can be set from data. No implementation of [1] is public. In a companion paper [2] we compared the model with the industry-standard ASM-HEMT at DC and corrected its printed gate capacitance. Here we address the implementation itself and test it from DC to large signal."),
  P("The contributions are: (i) a Verilog-A implementation of [1], verified in Spectre at DC, in S-parameters and in harmonic balance, with its code public [13]; (ii) three properties of the published formulation that matter for circuit use, namely a closed-form charge that fails over part of the bias range, terminal charges that are not source–drain symmetric, and an intrinsic *C*_{gd} that vanishes in saturation; (iii) short-channel and strain inputs taken from calibrated TCAD instead of fitted, and a TCAD test of gate-length scaling; and (iv) a comparison with the measured RF and large-signal data of [1], with a finding on its published intermodulation."),

  H1("II. Model and Implementation"),
  H2("A. The Model of [1]"),
  P("The sheet charge *n* follows from the Fermi–Dirac integral *F*_{1/2}, which [1] evaluates with an analytic approximation [8], through a gate equation that combines the polarization of the graded layer with the gate capacitance *C*_{g}″. Regional closed forms for the OFF, middle and ON regions (Eqs. (9)–(14) of [1]) are joined by Eq. (15). The drain current, Eq. (17), integrates the charge along the channel with a field-dependent mobility and a charge-dependent saturation velocity; nonlinear access resistances connect the intrinsic channel to the terminals, and Ward–Dutton partitioning [4] gives the terminal charges. We implement the printed model with the corrections listed in [2].", { noindent: true }),
  H2("B. Charge Solution"),
  P("With the constants of Device 1 (*V*_{OFF} = −1.26 V, *C*_{g}″/*q* = 2.63 × 10^{12} cm^{−2}/V), the middle-region root of Eq. (14) is not real below *V*_{GS} = −0.48 V; for Device 2 with the printed *C*_{g}″ it is not real below −0.06 V. Where the root fails, the closed form departs from the numerical solution of the two charge equations (Fig. 1(a)) and leaves a notch in *g*_{m}: with the same fitted parameters, the closed form gives 16 mS at −0.41 V, where the numerical solution gives 39 mS and the measurement 38 mS (Fig. 1(b)), and its *g*_{m} rms error is 1.51 mS against 0.90 mS. We therefore solve the charge equations numerically. In Verilog-A this is a bracketed, safeguarded Newton iteration followed by one final Newton step, so that the simulator receives exact derivatives; *F*_{1/2} uses the approximation of [1], which is within 0.33 % of the exact integral in *n*."),
  figure("fig1_charge.png", 3.4, 3.79, "Fig. 1"),
  CAP("Fig. 1.  Device 1. (a) Sheet charge from the closed form of [1] and from the numerical solution of its two charge equations; shaded: no real root of Eq. (14). (b) *g*_{m} at *V*_{DS} = 10 V with the same fitted parameters for both charge solutions."),
  H2("C. Terminal Charges"),
  P("The Ward–Dutton charges pass every consistency check we applied: the columns of the capacitance matrix sum to zero within 2 × 10^{−13} of the largest entry, the rows within 8 × 10^{−13}, *C*_{gg} at *V*_{DS} = 0 equals *qWL dn*/*dV*_{GS} within 2 × 10^{−10}, and the drain-to-source split at pinch-off is 40/60. They are not, however, source–drain symmetric. As *V*_{DS} → 0 the drain-end charge follows the drain with slope 1 while the source-end charge follows the gate with slope *a* < 1, so *C*_{gd}/*C*_{gs} tends to 1/(2*a* − 1) instead of 1 (Fig. 2): 1.118 at *V*_{GS} = 0 V and 1.339 at −1 V. A model that is to pass the symmetry tests of [5], as needed for switches and mixers, must reformulate the charge partition. In saturation the intrinsic *C*_{gd} falls below 10^{−4} fF, because Eq. (17) has no channel-length modulation; the RF response of the model then rests on fringing capacitances, which [1] mentions but does not specify."),
  figure("fig2_caps.png", 3.4, 3.5, "Fig. 2"),
  CAP("Fig. 2.  Device 1, intrinsic capacitances from the Ward–Dutton charges. (a) *C*_{gs} and *C*_{gd} against *V*_{DS} at *V*_{GS} = 0 V. (b) Their ratio as *V*_{DS} → 0; dotted: the limit 1/(2*a* − 1)."),
  H2("D. Verilog-A and Spectre"),
  P("The Verilog-A module contains the numerical charge solution, Eq. (17), the Ward–Dutton charges, the access resistances through their exact explicit inverse (no inner iteration), source–drain interchange, a gate resistance *R*_{G}, fringing capacitors, and an optional drain-induced barrier lowering (DIBL) term. A line-for-line Python copy was tested before every Spectre run [13]. Table I lists the checks in Cadence Spectre 20.1 [12]. The DC agreement with the Python model that uses the exact *F*_{1/2} (0.11–0.30 %) is set by the approximation of [1]; the agreement with the line-for-line copy is exact to the printed digits. Harmonic balance converges at every power step of both large-signal tests below."),
  ...TCAP("I", "Verification of the Verilog-A Model in Spectre"),
  table([
    ["Check", "Result", "Criterion"],
    ["DC, both devices, against the Python copy", "0.0000 %", "0.01 %"],
    ["DC against the Python model, exact *F*_{1/2}", "0.30 % (Dev. 1), 0.11 % (Dev. 2)", "0.5 %"],
    ["DC, Device 2, corrected *C*_{g}″ [2]", "0.08 % (at the knees)", "0.5 %"],
    ["S-param., Device 1, 1–60 GHz", "*H*_{21} 0.004 dB, *U* 0.000 dB", "0.05 dB"],
    ["S-param., Device 2^{*}, 1–110 GHz", "|*S*_{21}| ≤ 0.014 dB, *H*_{21} ≤ 0.043 dB", "0.05 dB"],
    ["Harmonic balance, 1 and 2 tones", "converges at every step", "–"],
  ], [2050, 2060, 790]),
  new Paragraph({ children: runs("^{*}With DIBL, four biases, printed *C*_{g}″; the corrected form changes one constant in the same code.", { size: 14 }), spacing: { after: 120 } }),

  H1("III. Inputs From TCAD"),
  P("Device 2, a 50-nm graded HEMT on a relaxed Al_{0.04}Ga_{0.96}N buffer [10], and Device 1, a 0.7-µm barrier-less polarization-graded FET [9], were simulated in Sentaurus Device [7] with the calibration of [2]; at *V*_{DS} = 5 V the Device 2 current at *V*_{GS} = 0 is within 1.4 % of the measurement (477 against 471 mA/mm).", { noindent: true }),
  P("*Strain reference.* Sentaurus strains every layer to the GaN lattice by default. On a relaxed AlGaN buffer the layers above are strained to the buffer instead (*a*_{0} = 3.1859 Å by Vegard's law [11]). Setting this reference explicitly adds −0.93 × 10^{12} cm^{−2} of polarization charge at the buffer/channel junction (−0.92 × 10^{12} cm^{−2} expected), raises the back barrier from 0.73 to 1.32 eV, and lowers the sheet density under the gate by 26 %. Graded devices on AlGaN buffers therefore need the strain reference set explicitly before any compact-model input is taken from TCAD."),
  P("*Drain-induced barrier lowering.* The model of [1] has no DIBL. From TCAD, the threshold voltage of Device 2 (extrapolated in the linear region [6]) shifts by −0.38 V between *V*_{DS} = 0.05 and 5 V (Section V discusses this definition). We apply it as *V*_{OFF}(*V*_{DS}) = *V*_{OFF,0} − σ(*V*_{DS} − 0.05 V) with σ = 0.077, unfitted. The output curves of Fig. 7(b) of [1], not used in the fit, are then predicted within 1.41 mA rms with the printed *C*_{g}″, against 3.78 mA for a refit without DIBL, and within 1.40 mA with the corrected *C*_{g}″ of [2]."),
  P("*Forward gate current.* For the output curves of Device 1 at *V*_{GS} = +3 V, the nonlocal gate-tunnelling model of the TCAD deck carried 199 mA of forward gate current at *V*_{DS} = 0 (1.3 A/mm), which made the drain current negative below 1.5 V, whereas the measured drain current at *V*_{DS} = 0 is 0.5 mA. Lowering the thermionic recombination velocity of the gate contact had no effect; removing gate tunnelling reduced the gate current to 12.4 mA and restored the shape of the curve. TCAD inputs for forward-biased gates must therefore be checked against the measured gate current."),

  H1("IV. Comparison With Measured RF Data"),
  H2("A. Device 2: S-Parameters to 110 GHz"),
  P("The S-parameter device of [1] is on at *V*_{GS} = −2 V, whereas the DC device is off below −1.5 V. Its *V*_{OFF} shift (−0.98 V) and access mobility (560 instead of 872 cm^{2}/V·s) are therefore set from the low-frequency *g*_{m}, and *R*_{G} = 2.7 Ω, *C*_{GS,Fr} = 29.5 fF and *C*_{GD,Fr} = 11.4 fF are fitted on all four panels of Fig. 9 of [1] at once (Fig. 3). The model reaches a lower |*S*_{21}| error than the published model but higher errors in Re *Y*_{21}, Re *Y*_{22} and *H*_{21} (Table II). The output conductance is the clearest gap: at 1–3 GHz the measured Re *Y*_{22} is 3.5 and 5.2 mS at *V*_{GS} = −1 and 0 V, against 1.9 and 1.7 mS from the model with DIBL. At DC, the measured output curves of [1] between 3 and 7 V give 1.35–1.75 mS and our TCAD 1.44–1.80 mS, so the excess at RF points to a DC-to-RF dispersion (trapping or self-heating) that our implementation does not contain.", { noindent: true }),
  figure("fig3_sparams.png", 3.4, 3.2, "Fig. 3"),
  CAP("Fig. 3.  Device 2, *V*_{DS} = 3 V, corrected *C*_{g}″ [2]: (a) |*S*_{21}|, (b) Re *Y*_{21}, (c) Re *Y*_{22}, (d) |*H*_{21}|. Circles: measured [1]; thin lines: model of [1]; dashed: this work."),
  ...TCAP("II", "RMS Error Against the Measured RF Data of [1]"),
  table([
    ["Quantity", "Model of [1]", "This work"],
    ["Dev. 2, |*S*_{21}| (dB)", "1.76", "1.41"],
    ["Dev. 2, Re *Y*_{21} (mS)", "1.50", "3.55"],
    ["Dev. 2, Re *Y*_{22} (mS)", "0.93", "2.64"],
    ["Dev. 2, |*H*_{21}| (dB)", "0.79", "1.61"],
    ["Dev. 1, |*H*_{21}| (dB)", "0.82", "0.29"],
    ["Dev. 1, *U* (dB)", "3.18", "3.17"],
    ["Dev. 1, *f*_{T} / *f*_{MAX} (GHz)^{†}", "1.6 / 1.9", "3.9 / 5.2"],
    ["Dev. 1, *P*_{OUT} / gain (dB)^{†}", "0.24 / 0.22", "1.65 / 1.72"],
    ["Dev. 1, *P*_{f0}, two tones (dB)^{†}", "0.30", "0.78"],
    ["Dev. 1, IM3 (dB)^{†}", "0.85", "31.4"],
  ], [2300, 1300, 1300]),
  new Paragraph({ children: runs("^{†}Predicted, not fitted.", { size: 14 }), spacing: { after: 120 } }),
  H2("B. Device 1: Current Gain and Maximum Frequencies"),
  P("With *R*_{G} = 17.5 Ω and *C*_{GD,Fr} = 16.7 fF fitted to |*H*_{21}| and *U* at one bias, the model reproduces |*H*_{21}| with a third of the error of the published model (Fig. 4(a)); *f*_{T} and *f*_{MAX} against drain current are then predicted (Fig. 4(b)). The published *f*_{T} and *f*_{MAX} equal a −20 dB/dec extrapolation of the published |*H*_{21}| and *U* lines from any frequency between 1 and 5 GHz, whereas the published *U* line reaches 0 dB only near 60 GHz; we extract the same way. Our *U* likewise flattens above about 30 GHz, through the Ward–Dutton drain transcapacitance, so its unity-gain crossing (121 GHz) lies far above the extrapolated *f*_{MAX} (49.5 GHz).", { noindent: true }),
  figure("fig4_ss_d1.png", 3.4, 3.79, "Fig. 4"),
  CAP("Fig. 4.  Device 1, *V*_{DS} = 10 V. (a) |*H*_{21}| and *U* at *V*_{GS} = 0 V; *R*_{G} and *C*_{GD,Fr} fitted here. (b) *f*_{T} and *f*_{MAX} against drain current, extrapolated at −20 dB/dec from 2 GHz, predicted."),
  H2("C. Device 1: Large Signal at 10 GHz"),
  P("Nothing is fitted in the harmonic-balance simulations at the bias of [1] (*V*_{DS} = 15 V, *I*_{D} = 25 mA, Fig. 5). The single-tone output power is within 1.65 dB rms and the gain about 1 dB low; gain compression and efficiency depend on harmonic terminations that [1] does not give. In two-tone operation the fundamental is within 0.78 dB, but IM3 is 31 dB above the measurement, although its slope (2.7 dB/dB) is that of a third-order product. The cause is the transconductance itself: at this bias the measured *g*_{m}, the published model and ours all give a third-order coefficient of −4.4 to −6.5 mS/V², which implies IM3 of −30 to −35 dBc at the measured gate swing, against −62 dBc measured; the baseband termination changes IM3 by less than 0.3 dB. A memoryless model that reproduces the published DC transconductance cannot reproduce the published IM3; [1] does not state how its simulation reached it.", { noindent: true }),
  figure("fig5_ls_d1.png", 3.4, 3.79, "Fig. 5"),
  CAP("Fig. 5.  Device 1, Spectre harmonic balance, not fitted. (a) Single tone at 10 GHz: output power and gain against delivered input power. (b) Two tones at 10 and 10.01 GHz: fundamental and IM3 per tone. Circles: measured [1]; thin lines: model of [1]; dashed: this work."),

  H1("V. Gate-Length Scaling"),
  P("To test whether the 50-nm parameters carry over to other gate lengths, we simulated Device 2 in TCAD at *L*_{G} = 100 and 200 nm, changing only *L*_{G} in the calibrated deck. The model keeps every 50-nm parameter. In the first variant only *L* changes; in the second, *V*_{OFF} and σ are also taken from the TCAD at each length by the same linear-extrapolation (ELR) protocol as at 50 nm (Section III). Table III and Fig. 6 compare both with the TCAD at *V*_{DS} = 5 V.", { noindent: true }),
  P("Changing only *L* keeps the 5-V current within 4.3 % and 6.7 % rms of the TCAD maximum at 100 and 200 nm (2.9 % at 50 nm), but this agreement comes from the on-state. The model keeps the 50-nm threshold, whereas the TCAD gate voltage at 1 mA/mm moves from −1.46 to −0.87 V; the model's *I*_{D} at *V*_{GS} = 0 is therefore 10 % and 20 % high, and its *g*_{m} peak falls with *L*_{G} (436 to 375 mS/mm) where the TCAD peak rises (396 to 483 mS/mm). Taking σ from the ELR threshold shift makes the prediction worse (10.4 % and 17.9 %), because that shift changes sign: −0.38, −0.06 and +0.14 V at 50, 100 and 200 nm. At a constant current of 1 mA/mm the shift is −0.61, −0.29 and −0.14 V, roughly halving with each doubling of *L*_{G}, as barrier lowering should. The ELR shift also contains the drain-bias dependence of series resistance and velocity saturation, which at long gates outweighs the barrier lowering. A DIBL input for a scalable model therefore needs a constant-current definition, and the 50-nm σ, set with the ELR definition, is a lumped term rather than a pure barrier-lowering coefficient. At *V*_{DS} = 0.05 V the error is 24–27 % at every length; it is already 27 % at 50 nm, where it comes from fitting the card to the measured data of [1] rather than to our TCAD."),
  ...TCAP("III", "Gate-Length Scaling of Device 2 (TCAD Reference)"),
  table([
    ["*L*_{G} (nm)", "50", "100", "200"],
    ["Δ*V*_{T}, ELR (V)", "−0.38", "−0.06", "+0.14"],
    ["Δ*V*_{T}, at 1 mA/mm (V)", "−0.61", "−0.29", "−0.14"],
    ["*I*_{D}(*V*_{GS} = 0), TCAD", "477", "380", "297"],
    ["   model, only *L*", "469", "419", "356"],
    ["   model, ELR input", "469", "279", "139"],
    ["rms, only *L* / ELR (%)", "2.9 / 2.9", "4.3 / 10.4", "6.7 / 17.9"],
    ["*g*_{m} peak, TCAD / only *L*", "396 / 436", "442 / 410", "483 / 375"],
  ], [2050, 950, 950, 950]),
  new Paragraph({ children: runs("Δ*V*_{T}: threshold shift from *V*_{DS} = 0.05 to 5 V. Other rows at *V*_{DS} = 5 V; *I*_{D} in mA/mm, *g*_{m} in mS/mm, rms over *V*_{GS} = −1.5 to +1 V as % of the TCAD maximum.", { size: 14 }), spacing: { after: 120 } }),
  figure("fig6_lg.png", 3.4, 3.79, "Fig. 6"),
  CAP("Fig. 6.  Device 2 at *V*_{DS} = 5 V and *L*_{G} = 50, 100 and 200 nm: (a) *I*_{D}, (b) *g*_{m}. Solid: TCAD; dashed: model with the 50-nm parameters and only *L* changed; dotted: model with *V*_{OFF} and σ from the ELR thresholds at each length."),

  H1("VI. Limitations"),
  P("The model contains no trapping or self-heating, so the DC-to-RF dispersion of the output conductance is outside its scope. The S-parameter device of [1] is not in the state of its DC device, which forces a separate *V*_{OFF} shift. Harmonic terminations are not given in [1]. All measured data were read from the figures of [1] (from the vector drawing of the PDF). The source–drain asymmetry of Section II-C is a property of the published charge partition, which we kept."),

  H1("VII. Conclusion"),
  P("The compact model of [1] for polarization-graded GaN HEMTs is now available as verified Verilog-A code that runs in Spectre at DC, in S-parameters and in harmonic balance. Making it robust required replacing its closed-form charge by a safeguarded numerical solution; using it for RF requires fringing capacitances, because its intrinsic *C*_{gd} vanishes in saturation; and using it for symmetric circuits requires a new charge partition. Strain and short-channel inputs can be taken from calibrated TCAD without fitting at the fitted gate length; across gate lengths, the threshold shift must be defined at constant current, because the linear-extrapolation shift changes sign at long gates. Against the measured data, the implementation matches the published model in small-signal accuracy but not in two-tone intermodulation, which the published transconductance cannot produce."),

  H1("Acknowledgment"),
  P("The authors thank M. S. Nazir and co-authors for the published model and measured data of [1]. AI assistance (Claude, Anthropic) was used to write and test the Python and Verilog-A code and the TCAD decks, to process the digitized data and run the fits, and to draft the text of all sections; the authors revised the text, checked every result against the code and data, and take full responsibility for the content."),

  H1("References"),
  ...[
    "M. S. Nazir *et al.*, “A compact model for polarization-graded HEMTs demonstrating enhanced linearity,” *IEEE Trans. Electron Devices*, vol. 72, no. 9, pp. 4795–4801, Sep. 2025, doi: 10.1109/TED.2025.3592176.",
    "M. Ratnakar, N. Chander, and N. Chauhan, “Can an industry-standard compact model describe polarization-graded GaN HEMTs? ASM-HEMT versus a graded-channel model on two devices,” submitted to IEEE GCON, 2027.",
    "D. Jena *et al.*, “Realization of wide electron slabs by polarization bulk doping in graded III–V nitride semiconductor alloys,” *Appl. Phys. Lett.*, vol. 81, no. 23, pp. 4395–4397, 2002.",
    "D. E. Ward and R. W. Dutton, “A charge-oriented model for MOS transistor capacitances,” *IEEE J. Solid-State Circuits*, vol. SC-13, no. 5, pp. 703–708, Oct. 1978.",
    "C. C. McAndrew, “Validation of MOSFET model source–drain symmetry,” *IEEE Trans. Electron Devices*, vol. 53, no. 9, pp. 2202–2206, Sep. 2006, doi: 10.1109/TED.2006.881005.",
    "A. Ortiz-Conde *et al.*, “A review of recent MOSFET threshold voltage extraction methods,” *Microelectron. Reliab.*, vol. 42, pp. 583–596, 2002.",
    "Synopsys, *Sentaurus Device User Guide*, version T-2022.03, 2022.",
    "X. Aymerich-Humet, F. Serra-Mestres, and J. Millán, “An analytical approximation for the Fermi-Dirac integral F_{1/2}(η),” *Solid-State Electron.*, vol. 24, no. 10, pp. 981–982, 1981.",
    "S. H. Sohel *et al.*, “Linearity improvement with AlGaN polarization-graded field effect transistors with low pressure chemical vapor deposition grown SiN_{x} passivation,” *IEEE Electron Device Lett.*, vol. 41, no. 1, pp. 19–22, Jan. 2020.",
    "N. Venkatesan, G. Silva-Oelker, and P. Fay, “Graded-channel GaN-based HEMTs for high linearity amplifiers at millimeter-wave,” in *Proc. IEEE BCICTS*, Nov. 2019, pp. 1–4.",
    "O. Ambacher *et al.*, “Two-dimensional electron gases induced by spontaneous and piezoelectric polarization charges in N- and Ga-face AlGaN/GaN heterostructures,” *J. Appl. Phys.*, vol. 85, no. 6, pp. 3222–3233, 1999.",
    "Cadence Design Systems, *Spectre Circuit Simulator*, version 20.1.",
    "M. Ratnakar, “Graded-GaN-HEMT-Model: Python and Verilog-A implementation, TCAD decks and data,” GitHub repository, 2026. [Online]. Available: https://github.com/Chill-Mayank/Graded-GaN-HEMT-Model",
  ].map((r, i) => new Paragraph({ children: [new TextRun({ text: `[${i + 1}]\t`, size: 16 }), ...runs(r, { size: 16 })],
    tabStops: [{ type: "left", position: 360 }], indent: { left: 360, hanging: 360 }, spacing: { after: 20 }, alignment: AlignmentType.LEFT })),
];

const doc = new Document({
  styles: { default: { document: { run: { font: "Times New Roman", size: 20 } } } },
  sections: [
    { properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1080, bottom: 1440, left: 900, right: 900 } } }, children: front },
    { properties: { type: SectionType.CONTINUOUS, column: { count: 2, space: 360 },
        page: { size: { width: 12240, height: 15840 }, margin: { top: 1080, bottom: 1440, left: 900, right: 900 } } }, children: body },
  ],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("wrote", OUT, FIGDIR ? "(figures from " + FIGDIR + ")" : "(figure placeholders)"); });
