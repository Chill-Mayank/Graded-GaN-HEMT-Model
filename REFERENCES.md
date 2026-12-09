# References

Every outside source this repository uses, with the tag that marks it in code, decks and READMEs, and where it is used.
Run files (`*.cmd`, `*.par`) are left byte-identical to the runs that produced the results; where a run file says
"cite later" or "literature value", the citation is here.

## The replicated paper and its references

| Tag | Reference | Used for |
|---|---|---|
| [P] | M. S. Nazir, M. M. Shayoub, N. Venkatesan, P. Fay, and Y. S. Chauhan, "A compact model for polarization-graded HEMTs demonstrating enhanced linearity," *IEEE Trans. Electron Devices*, vol. 72, no. 9, pp. 4795–4801, Sep. 2025, doi: 10.1109/TED.2025.3592176. | the model, both devices, every measured curve (`paper_data/`) |
| [R11] | S. H. Sohel *et al.*, "Linearity improvement with AlGaN polarization-graded field effect transistors with low pressure chemical vapor deposition grown SiN<sub>x</sub> passivation," *IEEE Electron Device Lett.*, vol. 41, no. 1, pp. 19–22, Jan. 2020 (ref. [11] of [P]). | Device 1: stack, LPCVD SiN, field plate, Ti/Al/Ni/Au ohmics, Ni-Au-Ni gate, Hall n_s 1.1×10¹³ cm⁻² and µ 910 cm²/V·s; Figs. 6(a), 7(a), 10, 11 data |
| [R14] | N. Venkatesan, G. Silva-Oelker, and P. Fay, "Graded-channel GaN-based HEMTs for high linearity amplifiers at millimeter-wave," in *Proc. IEEE BCICTS*, Nov. 2019, pp. 1–4 (ref. [14] of [P]). | Device 2 / Structure A deck basis ("a deck similar to [14]"), Al₀.₀₄GaN buffer |
| [R12] | N. Venkatesan, G. Silva-Oelker, W. Turner, J.-S. Moon, and P. Fay, "Polarization-graded high-electron-mobility transistors for improved Johnson's figure of merit," *Phys. Status Solidi A*, vol. 221, no. 21, 2024, Art. no. 2300923. | background on the graded devices |
| [R15] | X. Aymerich-Humet, F. Serra-Mestres, and J. Millán, "An analytical approximation for the Fermi-Dirac integral F₁/₂(η)," *Solid-State Electron.*, vol. 24, no. 10, pp. 981–982, 1981. | Eq. (2) of [P] (`fermi.py`, Verilog-A) |
| [T] | M. S. Nazir, PhD thesis, IIT Kanpur. | access-resistance form, Eqs. 5.1–5.3 |

## Physics and parameter sources

| Reference | Used for |
|---|---|
| O. Ambacher *et al.*, "Two-dimensional electron gases induced by spontaneous and piezoelectric polarization charges in N- and Ga-face AlGaN/GaN heterostructures," *J. Appl. Phys.*, vol. 85, no. 6, pp. 3222–3233, 1999. | strain reference (relaxed buffer, layers strained to it): Device 2 n5, Structure A n5 |
| O. Ambacher *et al.*, "Pyroelectric properties of Al(In)GaN/GaN hetero- and quantum well structures," *J. Phys.: Condens. Matter*, vol. 14, no. 13, pp. 3399–3434, 2002, doi: 10.1088/0953-8984/14/13/302. | P_SP(x) = −0.090x − 0.034(1−x) + 0.021x(1−x) C/m²; with the piezoelectric term on GaN it gives the coefficients of Eq. (3) of [P] (printed item 2: SI units) |
| D. Jena *et al.*, "Realization of wide electron slabs by polarization bulk doping in graded III–V nitride semiconductor alloys," *Appl. Phys. Lett.*, vol. 81, no. 23, pp. 4395–4397, 2002. | 3-D electron slab in graded AlGaN |
| H. B. Michaelson, "The work function of the elements and its periodicity," *J. Appl. Phys.*, vol. 48, no. 11, pp. 4729–4733, 1977. | Ni work function 5.15 eV (Device 1 option B, runs n21–n29) |
| D. Qiao, L. S. Yu, S. S. Lau, J. M. Redwing, J. Y. Lin, and H. X. Jiang, "Dependence of Ni/AlGaN Schottky barrier height on Al mole fraction," *J. Appl. Phys.*, vol. 87, no. 2, pp. 801–804, 2000, doi: 10.1063/1.371944. | physical Ni/AlGaN barrier heights (Device 1 audit) |
| L. S. Yu, Q. J. Xing, D. Qiao, S. S. Lau, K. S. Boutros, and J. M. Redwing, "Internal photoemission measurement of Schottky barrier height for Ni on AlGaN/GaN heterostructure," *Appl. Phys. Lett.*, vol. 73, no. 26, pp. 3917–3919, 1998, doi: 10.1063/1.122935. | Ni/GaN 1.02 eV, Ni/Al₀.₁₅GaN 1.28 eV |
| Ioffe Institute, "SiC – thermal properties," NSM Archive, https://www.ioffe.ru/SVA/NSM/Semicond/SiC/thermal.html. | 4H-SiC κ = 3.7 W/(cm·K) at 300 K (`sdevice_n13.par`, `sdevice_n25.par`: "literature value, cite later") |
| A. Ortiz-Conde *et al.*, "A review of recent MOSFET threshold voltage extraction methods," *Microelectron. Reliab.*, vol. 42, pp. 583–596, 2002. | threshold extraction (ELR, −V_DS/2 term) |
| D. E. Ward and R. W. Dutton, "A charge-oriented model for MOS transistor capacitances," *IEEE J. Solid-State Circuits*, vol. SC-13, no. 5, pp. 703–708, 1978. | terminal-charge partition |
| Synopsys, *Sentaurus Device User Guide* and MaterialDB, version T-2022.03, 2022. | all TCAD; [EX] = the Synopsys GaN application examples (surface donors, traps, GaN_HFET_SH thermal setup) |

## Industry model (ASM-HEMT, `asm/`, `gcon/`)

| Reference | Used for |
|---|---|
| S. Khandelwal, S. Ghosh, S. A. Ahsan, A. Dasgupta, and Y. S. Chauhan, *ASM-HEMT 101.0.0 Technical Manual*, 2018 (CC BY 4.0). | model equations, parameter names, extraction flow |
| ASM-HEMT Verilog-A code, version 101.0.0, https://github.com/sourabhberkeley/ASM-HEMT (ECL-2.0). | `asm/asm_dc.py` is a Python transcription of its DC core |
| S. Khandelwal *et al.*, "A robust surface-potential-based compact model for GaN HEMT IC design," *IEEE Trans. Electron Devices*, vol. 60, no. 10, pp. 3216–3222, 2013. | ASM-HEMT surface potential |
| S. A. Ahsan, S. Ghosh, S. Khandelwal, and Y. S. Chauhan, "Physics-based multi-bias RF large-signal GaN HEMT modeling and parameter extraction flow," *IEEE J. Electron Devices Soc.*, vol. 5, no. 5, pp. 310–319, 2017. | two-step extraction (`asm/fit_asm_d2_2step.py`) |
| Cadence Spectre 20.1 built-in `asm_gan` model. | verification of the Python transcription |

## Values still marked [ASSUME] without a source

- `selfheat.py`: mobility exponent 1.5 and v_sat coefficient 3×10⁻⁴ K⁻¹. The option is off and no reported result uses it; cite before using it.
- Geometry the papers do not give (contact lengths, GaN and substrate thicknesses, SiN thickness, field-plate thickness): marked [ASSUME] where defined.
