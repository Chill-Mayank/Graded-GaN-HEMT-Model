// build_paper.js - GCON 2027 draft in the IEEE conference layout (US Letter, two columns, Times New Roman 10 pt).
// Run from the repo root: node gcon/build_paper.js [figdir]  -> gcon/GCON2027_draft.docx
// With figdir (holding fig1 ... fig6 png from plot_gcon.py) the figures are
// embedded; without it, each figure is a boxed placeholder with its caption.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle,
  ShadingType, SectionType, ImageRun, VerticalAlign,
} = require("docx");

const FIGDIR = process.argv[2] || null;
const OUT = path.join(__dirname, process.argv[3] || "GCON2027_draft.docx");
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
    children: [new TextRun({ text: `[${label}: insert gcon/${file} (python3 gcon/plot_gcon.py)]`, size: 16, color: "606060" })] });
}

// ------------------------------------------------------------------ front matter (one column)
const front = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
    children: [new TextRun({ text: "Can an Industry-Standard Compact Model Describe Polarization-Graded GaN HEMTs? ASM-HEMT Versus a Graded-Channel Model on Two Devices", size: 48 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
    children: [new TextRun({ text: "Mayank Ratnakar, Nikhil Chander, and Nitanshu Chauhan", size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
    children: [new TextRun({ text: "Department of Electronics and Communication Engineering, Indian Institute of Technology Bhilai, Durg 491002, India", size: 18, italics: true })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 },
    children: [new TextRun({ text: "[e-mail addresses]", size: 18 })] }),
];

// ------------------------------------------------------------------ body (two columns)
const body = [
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 60 }, children: [
    new TextRun({ text: "Abstract", bold: true, italics: true, size: 18 }),
    new TextRun({ text: "—Polarization grading spreads the channel electrons of a GaN HEMT into a three-dimensional slab and flattens the transconductance. A compact model for such devices was published recently, whereas circuit design relies on the industry-standard ASM-HEMT model, built for a two-dimensional electron gas at an abrupt interface. We test whether ASM-HEMT can describe graded devices, using the two devices of the published work: a 50-nm graded HEMT and a 0.7-µm polarization-graded FET. Both models are fitted to the same measured data with the same weights and inputs from calibrated Sentaurus TCAD, and both are verified in Cadence Spectre, within 0.1 % for ASM-HEMT and 0.08 % for the graded-channel model in Verilog-A. On the 50-nm device, both fit the drain current and the flat transconductance (rms 0.18 and 0.25 mA), but ASM-HEMT needs its velocity and access parameters at their physical bounds. The gate charge shows why: ASM-HEMT holds 24–30 % less ON-state charge than TCAD, and the industry two-step extraction then drives its mobility to 2500 cm²/V·s. The graded-channel model tracks it within 5–12 %, but only after correcting its printed gate capacitance, which counts the barrier twice. On the barrier-less 0.7-µm device, ASM-HEMT misplaces the transconductance peak (1.2 V instead of 0.3 V), with errors 2.8 to 3.9 times those of the graded-channel model. The published third-order transconductance is a ±0.22 V difference, not an exact derivative; processed the same way, both models reach 19–24 % of its peak, against 13 % for the published curve.", bold: true, size: 18 }),
  ] }),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120 }, children: [
    new TextRun({ text: "Index Terms", bold: true, italics: true, size: 18 }),
    new TextRun({ text: "—ASM-HEMT, compact model, GaN HEMT, linearity, parameter extraction, polarization grading, TCAD.", bold: true, size: 18 }),
  ] }),

  H1("I. Introduction"),
  P("GaN high electron mobility transistors (HEMTs) are the device of choice for RF power amplifiers, where linearity is as important as gain and power. In a conventional AlGaN/GaN HEMT, the polarization charge sits at one abrupt interface and the electrons form a thin two-dimensional electron gas (2DEG). Grading the aluminium fraction spreads this charge through the graded layer, and the electrons follow it as a three-dimensional slab [2]. The transconductance *g*_{m} then stays near its peak over a wider gate-voltage range, which reduces intermodulation distortion."),
  P("Nazir *et al.* [1] recently published the first compact model built for this physics and validated it on two graded devices. Circuit design, however, runs on industry-standard models. For GaN HEMTs the Compact Model Coalition (CMC) has standardized ASM-HEMT [3]–[6], a surface-potential model derived for a 2DEG in a triangular quantum well. Whether that model can describe a graded device has not been tested."),
  P("This paper makes that test on both devices of [1]. Its contributions are: (i) a like-for-like comparison of the two models on the same measured data, with the same physical inputs from calibrated TCAD; (ii) a direct comparison of each model's gate charge with TCAD, which explains how ASM-HEMT compensates; (iii) the industry two-step extraction of ASM-HEMT, and a like-for-like distortion comparison after finding how the published *g*_{m3} was processed; (iv) a second, barrier-less device on which ASM-HEMT fails; and (v) verified implementations of both models, with the printed equations of [1] that had to be corrected, including a gate-capacitance error that the published model itself carries."),

  H1("II. Devices and Inputs"),
  P("Device 2 of [1] has a 50-nm gate, two fingers of 37.5 µm, an Al_{0.27}Ga_{0.73}N barrier on a 6-nm AlGaN layer graded from *x* = 0.15 to 0, and 0.6-µm access regions. Device 1 of [1] is a long-channel polarization-graded FET [10]: a 0.7-µm gate on a 20-nm AlGaN layer graded from *x* = 0.4 at the top to 0, with no barrier, a width of 150 µm and access lengths of 0.5 and 3.5 µm. The measured curves of both devices at continuous bias are taken from [1] by reading the vector drawing of the published PDF, which gives the plotted positions exactly."),
  P("Inputs that the measured curves do not fix come from our Sentaurus TCAD models of the two devices [7], built from the published layer stacks with Fermi–Dirac statistics, strain-based piezoelectric polarization [8] and drift–diffusion transport. Without fitting, the Device 2 model reproduces the measured turn-on at 1 mA/mm within 7 mV (−1.464 V against −1.457 V). The Device 1 model uses a Ni gate (work function 5.15 eV [11]) and a graded layer 70 % relaxed from the GaN lattice, the one parameter calibrated to the measured turn-on; it then reproduces the measured transfer curve within 3.5 mA and 4.4 mS rms. Table I lists the inputs. Both models receive the same mobility, access density and threshold shift; the gate capacitance enters each in its own form, the graded-channel model from the layer thicknesses and ASM-HEMT through TBAR from the TCAD charge slope."),
  ...TCAP("I", "Fixed inputs of both models"),
  table([
    ["Quantity", "Device 2", "Device 1"],
    ["Gate length / width", "50 nm / 75 µm", "0.7 µm / 150 µm"],
    ["*L*_{SG} / *L*_{GD} (µm)", "0.6 / 0.6", "0.5 / 3.5"],
    ["Channel mobility (cm^{2}/V·s)", "1380 (TCAD)", "910 (Hall [10])"],
    ["Access *n*_{s} (10^{12} cm^{-2})", "3.6 (TCAD)", "11.3 (TCAD)"],
    ["*C*_{g}″/*q*, graded model (10^{12} cm^{-2}V^{-1})", "3.50, ε/(*d*+*t*)", "2.63, ε/*t*"],
    ["*C*_{g}″/*q*, TCAD slope (10^{12} cm^{-2}V^{-1})", "3.61", "3.78"],
    ["ASM-HEMT TBAR (ε_{r} = 9.5)", "14.55 nm", "13.9 nm"],
    ["Threshold shift 0.05 → 5 V", "−0.38 V (TCAD)", "none"],
  ], [1900, 1570, 1570]),
  P("In ASM-HEMT, the threshold shift of Device 2 sets ETA0 = 0.109 through its DIBL term, and *C*_{g}″ sets the effective barrier thickness TBAR. In the graded-channel model, the shift moves *V*_{OFF} from −0.63 V, fitted to the TCAD sheet densities at *V*_{DS} = 0.05 V, to −1.01 V. Device 1 is long enough that neither model needs a DIBL term."),

  H1("III. The Two Models"),
  H2("A. Graded-channel model [1]"),
  P("Voltage balance across the layers under the gate, together with Gauss's law for the polarization and channel charges, gives the gate line"),
  EQ("*q n*_{ch} = *C*_{g}″(*V*_{G} − *V*_{OFF} − *E*_{F}/*q*),", 1),
  P("in which the electron count *n*_{ch} of the slab follows from the Fermi–Dirac integral of order one-half, mapped to a sheet density with a 2/3 power and solved in the OFF, middle and ON regions, which a smooth minimum joins. Drift–diffusion integration along the channel then gives the drain current, with a field-dependent mobility, a charge-dependent saturation velocity and nonlinear access resistances, and Ward–Dutton partitioning [9] gives the terminal charges.", { noindent: true }),
  P("Our implementation follows the printed paper only. Ten printed equations could not be used as printed; Table V lists each with the correction that the paper's own figures require. One of them matters for Device 2: the printed gate capacitance *C*_{g}″ = ε/(2*d*+*t*) counts the barrier twice, because the derivation of [1] includes the drop of *n*_{ch} across the barrier both in the barrier term and in the grade term. Gauss's law gives ε/(*d*+*t*), which our TCAD supports (free fit 3.32 × 10^{12} against 3.50 × 10^{12} cm^{-2}V^{-1}), and [1] itself uses *d*+*t* in its vertical field. The printed form leaves the model with 38 % less charge than TCAD at *V*_{GS} = 0, yet the published parameter study (Fig. 7(c) of [1]) is reproduced only with it, so the published model carries this error. We use ε/(*d*+*t*) throughout; Device 1 has no barrier and is unaffected."),
  H2("B. ASM-HEMT [3]–[6]"),
  P("ASM-HEMT solves the Schrödinger and Poisson equations for the two lowest subbands of a triangular well at an abrupt interface. The Fermi potential follows analytically, refined by Householder steps, and gives the surface potentials ψ_{s} and ψ_{d} at the two ends of the channel. The drain current is"),
  EQ("*I*_{D} = (*W*/*L*) µ_{eff} *C*_{g} (*V*_{g0} − ψ_{m} + *V*_{tv}) ψ_{ds} / [1 + (THESAT·ψ_{ds})^{2}]^{1/2},", 2),
  P("with ψ_{m} the mean and ψ_{ds} the difference of the end potentials, and the channel charge per area is *C*_{g}(*V*_{g0} − ψ_{s}). Velocity saturation enters through THESAT and the knee parameter DELTA, and the access regions through bias-dependent resistances that saturate at a current set by VSATACCS.", { noindent: true }),
  P("We transcribed the DC core of the open-source Verilog-A code (version 101.0.0) [4] into Python and compared it with the built-in model of Cadence Spectre 20.1 (component asm_gan). Over 66 bias points at default parameters, the two agree within 10^{-5} with the access resistances off and within 10^{-3} with them on; the fitted Device 2 card agrees within 5 × 10^{-4} at 47 points and the fitted Device 1 card within 6 × 10^{-4} at 240 points, the largest differences at the knees of the output curves. Every ASM-HEMT curve below is therefore equally a Spectre result. The graded-channel model is likewise coded in Verilog-A and run in Spectre: on the fitted Device 2 card it matches our Python implementation within 0.08 %, again largest at the output-curve knees, so both models can be used directly in circuit simulation."),

  H1("IV. Extraction"),
  P("*One-step fit.* Both models are fitted by least squares to the measured transfer curve and transconductance, with weights of 1 per mA and 2 per mS: for Device 2, 25 + 25 points at *V*_{DS} = 5 V above *V*_{GS} = −1.5 V; for Device 1, the transfer points at 10 V together with the output curves. The Device 2 output curves are a prediction, not part of the fit. Their gate voltages are not printed in [1], so each curve is assigned the gate voltage at which the published model gives the same current at 5 V."),
  P("The graded-channel model has six free parameters for Device 2 and five for Device 1. ASM-HEMT has eight: VOFF, VSAT, THESAT, NFACTOR, DELTA, VSATACCS, MEXPACCS and RSC = RDC. Its mobility is fixed to the value of Table I, the saturation velocities are bounded to 0.5–2.5 × 10^{5} m/s and the contact resistance to at least 0.02 Ω·mm. Without these bounds, ASM-HEMT reaches a lower error on Device 2 (0.08 mA, 0.42 mS with the mobility allowed up to 3000 cm^{2}/V·s and the velocities up to 6 × 10^{5} m/s), but its mobility and saturation velocity simply run to whatever limits are set, values no GaN channel supports."),
  P("*Two-step fit.* The extraction flow recommended for ASM-HEMT [3], [6] fixes the charge and low-field parameters on low-*V*_{DS} data first, then the saturation parameters on high-*V*_{DS} data. We follow it for Device 2 with TCAD in place of the missing low-*V*_{DS} measurement: step 1 fits VOFF, NFACTOR and U0 (bounded to 2500 cm^{2}/V·s) to the TCAD transfer curve at *V*_{DS} = 0.05 V; step 2 fits CDSCD and the six saturation and access parameters to the measured data at 5 V."),
  P("*Derivative refit.* To test whether either model describes distortion better when asked to, both Device 2 fits are repeated with the measured *g*_{m2} and *g*_{m3} of [1] (Fig. 6(c) there) added to the objective, each scaled to its measured peak, with the model *g*_{m3} processed as the data are (Section V-C)."),
  ...TCAP("II", "Fitted ASM-HEMT parameters"),
  table([
    ["Parameter", "Dev. 2, one-step", "Dev. 2, two-step", "Dev. 1"],
    ["VOFF (V)", "−0.603", "−0.651^{†}", "−1.480"],
    ["NFACTOR", "1.26", "0.44^{†}", "0.00^{b}"],
    ["U0 (cm^{2}/V·s)", "1380, fixed", "2500^{†b}", "910, fixed"],
    ["CDSCD", "10^{-3}, default", "0.073", "10^{-3}, default"],
    ["VSAT (10^{5} m/s)", "2.50^{b}", "1.38", "2.50^{b}"],
    ["THESAT (V^{-1})", "9.06", "1.00^{b}", "1.31"],
    ["DELTA", "8.0", "10^{b}", "10^{b}"],
    ["VSATACCS (10^{5} m/s)", "2.50^{b}", "2.50^{b}", "0.65"],
    ["MEXPACCS", "1.33", "1.36", "1.91"],
    ["RSC (Ω·mm)", "0.02^{b}", "0.02^{b}", "0.39"],
  ], [1460, 1190, 1190, 1200]),
  new Paragraph({ children: runs("^{†}Step 1, fitted to TCAD.  ^{b}At a bound.", { size: 14 }), spacing: { after: 80 } }),
  P("The graded-channel parameters stay physical: for Device 2, an access mobility of 872 cm^{2}/V·s and *V*_{SAT0} = 0.88 × 10^{5} m/s; for Device 1, 631 cm^{2}/V·s and 0.75 × 10^{5} m/s. Only its access-resistance exponent β ends at its bound on Device 2, and widening that bound changes no result."),

  H1("V. Results"),
  H2("A. Device 2: current and transconductance"),
  figure("fig1_transfer.png", 3.4, 2.6, "Fig. 1"),
  CAP("Fig. 1.  Device 2 transfer curve and transconductance at *V*_{DS} = 5 V: measured [1] (symbols), the published model of [1], our implementation of it, and ASM-HEMT (one-step fit)."),
  P("Both models reproduce the transfer curve and the broad *g*_{m} plateau (Fig. 1). The drain-current rms is 0.18 mA for the graded-channel model and 0.25 mA for ASM-HEMT; the *g*_{m} rms is 0.94 and 0.88 mS (Table III). The published curve of [1] scores 0.25 mA and 0.76 mS on the same points. The gate-voltage swing over which *g*_{m} stays above 80 % of its peak (GVS80) is 1.33 V measured, 1.49 V for the graded-channel model and 1.38 V for ASM-HEMT."),
  figure("fig2_output.png", 3.4, 2.6, "Fig. 2"),
  CAP("Fig. 2.  Device 2 output curves: measured [1] and both models (prediction, not fitted)."),
  P("The output curves of Fig. 2 are predicted with similar accuracy: 1.40 mA rms for the graded-channel model and 1.16 mA for ASM-HEMT, against 0.45 mA for the published curves. Both fits overestimate the output conductance at low gate bias. Neither models self-heating, which the continuous-bias data contain."),
  ...TCAP("III", "Device 2: rms error against the measured data of [1]"),
  table([
    ["Quantity", "Publ. [1]", "Graded", "ASM 1-step", "ASM 2-step"],
    ["*I*_{D}, Fig. 1 (mA)", "0.25", "0.18", "0.25", "0.25"],
    ["*g*_{m}, Fig. 1 (mS)", "0.76", "0.94", "0.88", "0.94"],
    ["*I*_{D}, Fig. 2 (mA)^{*}", "0.45", "1.40", "1.16", "1.21"],
    ["*g*_{m2} (% of peak)", "8.0", "13.4", "10.7", "12.6"],
    ["*g*_{m3}, processed^{‡} (% of peak)", "12.6", "24.4", "19.3", "22.7"],
    ["GVS80 (V); meas. 1.33", "1.21", "1.49", "1.38", "1.45"],
  ], [1400, 840, 840, 980, 980]),
  new Paragraph({ children: runs("^{*}Prediction, not fitted. ^{‡}Central difference of *g*_{m2} over ±0.22 V, as in the data of [1] (Section V-C).", { size: 14 }), spacing: { after: 80 } }),

  H2("B. Device 2: gate charge against TCAD"),
  figure("fig3_charge.png", 3.4, 1.95, "Fig. 3"),
  CAP("Fig. 3.  Device 2 electron sheet density under the gate at *V*_{DS} = 0.05 V: our TCAD (symbols, integrated over the gate cross-section), the charge of our fitted graded-channel model and the ASM-HEMT charge *C*_{g}(*V*_{g0} − ψ_{s})/*q* of both fitted cards. Left: log scale; right: linear."),
  P("Fig. 3 compares the charge each model uses with the TCAD sheet density. The graded-channel model, with the corrected *C*_{g}″, follows TCAD from subthreshold to the ON state (5 % low at 0 V, 12 % at 0.4 V); with the printed form it would be 38 % and 44 % low. The one-step ASM-HEMT card has a subthreshold slope too shallow by a factor of about 1.5 (135 against 88 mV/dec between −1.3 and −1.1 V) and 24 times too much charge at −1 V; the two-step card corrects this. In the ON state, however, both ASM-HEMT cards hold 24–26 % less charge than TCAD at 0 V and 28–30 % less at 0.4 V, although their *C*_{g} is set from the TCAD charge slope. The difference is the Fermi-level term ψ_{s}: the 2DEG subband relation of ASM-HEMT raises the Fermi level faster with charge than the electron slab does, which acts as a smaller quantum capacitance in series with *C*_{g}."),
  P("This explains the extracted parameters of Table II. With too little charge, ASM-HEMT needs more current per electron: the one-step fit pushes both saturation velocities to their upper bound, and the two-step fit, where step 1 must match the TCAD current at 0.05 V, drives U0 to its 2500 cm^{2}/V·s bound, 1.8 times the TCAD mobility. Step 2 then reaches the same accuracy as the one-step fit (Table III) with a physical VSAT, but with THESAT, DELTA, VSATACCS and RSC at bounds."),

  H2("C. Device 2: linearity"),
  figure("fig4_linearity.png", 3.4, 4.3, "Fig. 4"),
  CAP("Fig. 4.  Device 2 transconductance and its first two derivatives at *V*_{DS} = 5 V (DC fits of Fig. 1), which set the second- and third-order distortion. The model *g*_{m3} is processed like the measured curve: a central difference of *g*_{m2} over ±0.22 V."),
  P("The measured *g*_{m3} of [1] is not an exact derivative. It equals a central difference of the measured *g*_{m2} over ±0.22 V (rms 0.054 S/mm/V^{2}, against 0.37 for the exact derivative), and the published model curve is processed the same way (±0.23 V, rms 0.009). An exact model derivative compared with these data shows a large positive–negative swing near −1.2 V that the data cannot show, and errors of 78 % and 55 % of the peak. Processed like the data (Fig. 4), both models follow the measured shape: the *g*_{m3} error is 24 % of the peak for the graded-channel model and 19 % for ASM-HEMT (23 % two-step), against 13 % for the published curve. The remaining error comes from the *g*_{m2} peak, which both fits make sharper and higher than measured (1.2 and 1.0 against 0.88 S/mm/V; rms 13.4 % and 10.7 %). The processing width matters: ±0.18 to ±0.26 V gives 34 to 19 % and 25 to 17 %, but ASM-HEMT stays the lower of the two. These results do not depend on the fit settings: halving or doubling the *g*_{m} weight, opening the graded model's β bound or restarting from parameters scaled by 0.7 or 1.4 changes the rms errors by at most 0.04 mA and the *g*_{m3} errors by at most 0.2 points; with its velocity and contact bounds opened to unphysical values, ASM-HEMT reaches 14.5 %, still above the published curve."),
  P("Refitting with *g*_{m2} and the processed *g*_{m3} in the objective changes neither model materially: the *g*_{m3} error goes from 24.4 to 24.3 % and from 19.3 to 19.0 %, with the DC errors unchanged (0.18 mA and 0.94 mS; 0.25 mA and 0.88 mS). The DC fits are therefore already the best distortion fits these parameter sets reach. The published curve of [1] is closer, so its parameter values, which are not given in [1], differ from ours in a way the DC data do not constrain."),

  H2("D. Device 1: a barrier-less graded FET"),
  figure("fig6_device1.png", 3.4, 4.1, "Fig. 5"),
  CAP("Fig. 5.  Device 1: (a) transfer curve and *g*_{m} at *V*_{DS} = 10 V; (b) output curves. Measured [1], [10] (symbols), our implementation of the model of [1], and ASM-HEMT with U0 fixed to the Hall mobility and with U0, U0ACCS and TBAR also free."),
  P("Device 1 has no barrier: the gate sits directly on the graded layer, so the electron slab fills from the top of the grade as the gate voltage rises. Its measured *g*_{m} peaks at 0.30 V and then falls steadily (Fig. 5(a)). The graded-channel model follows this shape (peak at 0.24 V; rms 0.48 mA, 0.90 mS and 1.04 mA on the output curves, against 0.51, 0.96 and 1.28 for the published model). ASM-HEMT does not: its *g*_{m} keeps rising to 1.2 V, then falls faster than measured, and its errors are 2.8 to 3.9 times larger (Table IV). Neither result depends on the fit settings: with the *g*_{m} weight halved or doubled, the velocity, δ and contact bounds opened, or other start points, the ASM-HEMT peak stays between 0.8 and 1.3 V and its errors between 2.6 and 4.5 times those of the graded-channel model, whose peak stays at 0.22–0.24 V. Freeing U0, the access mobility and TBAR as well lowers the errors by a third, but U0 then sits at its 2500 cm^{2}/V·s bound, TBAR stays at 15.6 nm, and the *g*_{m} peak moves only to 1.0 V. The *g*_{m} shape of this device is set by the charge, which ASM-HEMT's 2DEG relation cannot reproduce with any parameter set we found."),
  ...TCAP("IV", "Device 1: rms error against the measured data of [1]"),
  table([
    ["Quantity", "Publ. [1]", "Graded", "ASM, U0 Hall", "ASM, free"],
    ["*I*_{D}, 10 V (mA)", "0.51", "0.48", "1.87", "1.32"],
    ["*g*_{m}, 10 V (mS)", "0.96", "0.90", "3.48", "2.48"],
    ["*I*_{D}, output (mA)", "1.28", "1.04", "2.89", "2.06"],
    ["*g*_{m} peak (V); meas. 0.30", "–", "0.24", "1.18", "0.96"],
    ["GVS80 (V); meas. 2.89", "–", "2.70", "3.06", "3.32"],
  ], [1500, 800, 800, 980, 960]),

  H1("VI. Discussion"),
  P("The two devices give a consistent picture. ASM-HEMT can be made to reproduce a graded device with a barrier at the level of drain current and *g*_{m}, which is what most circuit simulations need, but not through the physics that produces the flat *g*_{m}. A graded channel adds electrons gradually as the Fermi level enters the slab; ASM-HEMT has no such charge relation, holds too little charge in the ON state, and compensates with mobility, velocity saturation and access resistance at the limits of their physical range. Its parameters then describe the curve rather than the device and should not be expected to scale with gate length, temperature or layer design. Without a barrier, where the charge alone sets the *g*_{m} shape, the compensation fails."),
  P("The industry two-step flow does not remove the problem; it moves it. Anchoring the charge to low-*V*_{DS} data, as the flow intends, exposes the charge deficit directly as an unphysical mobility. A graded-channel charge option in ASM-HEMT, for example the slab electron count of (1) in place of the 2DEG surface potential, would keep the standard model's verified framework and restore physical parameters. Our verified Python and Spectre implementations make such an extension straightforward to test. For distortion, compared like for like, both models describe *g*_{m3} within 19–24 % of its peak, ASM-HEMT slightly better; neither reaches the 13 % of the published curve, and refitting does not close the gap, which sits in the sharpness of the *g*_{m2} peak."),
  P("Three limits apply. The measured data are read from published figures, whose resolution is about 0.5 mA on Device 1. The Device 2 output-curve gate voltages are inferred, not printed. Neither model includes self-heating, which affects the output curves of both devices at high power. The *g*_{m3} comparison relies on the ±0.22 V processing that we inferred from the published curves; [1] does not state it. If the measured *g*_{m2} is itself a difference over the 0.1 V measurement step, all derivative errors fall by 1–3 points and the ranking is unchanged."),
  ...TCAP("V", "Printed equations of [1] corrected in this work"),
  table([
    ["Equation", "As printed", "Correction used"],
    ["(2)", "no 2/√π factor", "factor restored (Fig. 1(b) of [1] within 0.8 %)"],
    ["(3)–(6)", "polarization in C cm^{-2}", "SI units (V_{Total} 0.656 V, not 6563 V)"],
    ["(8)", "signs of *n*_{ch}, *V*_{OFF} terms", "sign-consistent form"],
    ["below (8)", "*C*_{g}″ = ε/(2*d*+*t*)", "ε/(*d*+*t*): barrier counted once"],
    ["(10)–(11)", "prefactor not raised to 2/3", "prefactor^{2/3}"],
    ["(14)", "4*P*_{1}*P*_{2} under the root", "re-derived root"],
    ["(15)", "(*n*_{sm} − *n*_{on})", "(*n*_{sm} + *n*_{on})"],
    ["(16)", "−*q n*_{ch}", "+*q n*_{ch}"],
    ["*V*_{DSAT}", "built on *V*_{g0}", "*q n*_{total}/*C*_{g}″"],
    ["below (18)", "substitution divides by *V*_{DS}", "*V*_{ch,d} − *V*_{ch,s}"],
  ], [900, 1900, 2240]),

  H1("VII. Conclusion"),
  P("ASM-HEMT and the graded-channel model of [1] were compared on the two polarization-graded devices of [1] with identical data, weights and TCAD-derived inputs, and with both implementations verified in Cadence Spectre. On the 50-nm device with a barrier, both reproduce the drain current and the flat transconductance within 0.25 mA and 0.95 mS rms, the graded-channel model after correcting its printed gate capacitance, but ASM-HEMT holds 24–30 % less ON-state charge than TCAD and compensates with parameters at their physical bounds, in the one-step and the industry two-step extraction alike. On the barrier-less 0.7-µm device it cannot place the *g*_{m} peak, and its errors are 2.8 to 3.9 times those of the graded-channel model. Compared after the same processing as the published data, both describe the third-order transconductance within 19–24 % of its peak. A graded-channel charge option is needed before ASM-HEMT can serve polarization-graded devices with physical parameters."),

  H1("Acknowledgment"),
  P("The authors thank M. S. Nazir and co-authors for the published model and measured data of [1], and the ASM-HEMT developers for the open-source model code. AI assistance (Claude, Anthropic) was used to transcribe the ASM-HEMT code into Python, to process the digitized data and run the fits, and to draft the text of all sections; the authors revised the text, checked every result against the code and data, and take full responsibility for the content."),

  H1("References"),
  ...[
    "M. S. Nazir *et al.*, “A compact model for polarization-graded HEMTs demonstrating enhanced linearity,” *IEEE Trans. Electron Devices*, vol. 72, no. 9, pp. 4795–4801, Sep. 2025, doi: 10.1109/TED.2025.3592176.",
    "D. Jena *et al.*, “Realization of wide electron slabs by polarization bulk doping in graded III–V nitride semiconductor alloys,” *Appl. Phys. Lett.*, vol. 81, no. 23, pp. 4395–4397, 2002.",
    "S. Khandelwal, S. Ghosh, S. A. Ahsan, A. Dasgupta, and Y. S. Chauhan, “ASM-HEMT 101.0.0 technical manual,” Macquarie Univ. and IIT Kanpur, 2018.",
    "S. Khandelwal and Y. S. Chauhan, “ASM-HEMT Verilog-A code, version 101.0.0,” 2018. [Online]. Available: https://github.com/sourabhberkeley/ASM-HEMT",
    "S. Khandelwal *et al.*, “A robust surface-potential-based compact model for GaN HEMT IC design,” *IEEE Trans. Electron Devices*, vol. 60, no. 10, pp. 3216–3222, Oct. 2013.",
    "S. A. Ahsan, S. Ghosh, S. Khandelwal, and Y. S. Chauhan, “Physics-based multi-bias RF large-signal GaN HEMT modeling and parameter extraction flow,” *IEEE J. Electron Devices Soc.*, vol. 5, no. 5, pp. 310–319, 2017.",
    "Synopsys, *Sentaurus Device User Guide*, version T-2022.03, 2022.",
    "O. Ambacher *et al.*, “Two-dimensional electron gases induced by spontaneous and piezoelectric polarization charges in N- and Ga-face AlGaN/GaN heterostructures,” *J. Appl. Phys.*, vol. 85, no. 6, pp. 3222–3233, 1999.",
    "D. E. Ward and R. W. Dutton, “A charge-oriented model for MOS transistor capacitances,” *IEEE J. Solid-State Circuits*, vol. SC-13, no. 5, pp. 703–708, Oct. 1978.",
    "S. H. Sohel *et al.*, “Linearity improvement with AlGaN polarization-graded field effect transistors with low pressure chemical vapor deposition grown SiN_{x} passivation,” *IEEE Electron Device Lett.*, vol. 41, no. 1, pp. 19–22, Jan. 2020.",
    "H. B. Michaelson, “The work function of the elements and its periodicity,” *J. Appl. Phys.*, vol. 48, no. 11, pp. 4729–4733, 1977.",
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
