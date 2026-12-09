;; =============================================================================
;;  Paper Sec. II / Fig. 1(a) structure (Nazir et al., IEEE TED 72(9), 2025):
;;  "deck similar to [14]", graded AlGaN x: 0 -> 0.27 under an Al0.27GaN barrier,
;;  VGS = VDS = 0 V. Layer stack from ref. [14] Fig. 2(a) (Venkatesan, Silva-
;;  Oelker, Fay). Sentaurus Structure Editor, T-2022.03-SP2.  (2026-10-12)
;;
;;  Tags: [P2] paper Sec. II   [R14] ref. [14] Fig. 2(a)/text
;;        [ASSUME] given in neither - revisit   [NUM] numerical only
;;  Note: [14] text grades 0 -> 0.15; the paper says 0 -> 0.27. Paper wins.
;;
;;  Stack, bottom -> top:
;;   substrate (stand-in) / Al0.04GaN buffer 0.8 um / GaN 40 nm /
;;   graded AlGaN 6 nm (0 -> 0.27) / Al0.27GaN 9 nm / SiN 50 nm
;;
;;  Coordinates: x vertical, pointing DOWN (substrate bottom x = 0, surface at
;;  negative x). Lower-case x... = bottom edge of a layer, upper-case X... = top.
;; =============================================================================

(sde:clear)
(sde:set-process-up-direction "+Z")

;; ---------------- layer thicknesses [um] ----------------
(define tSub      100e-3)  ; [ASSUME] stand-in; [14] only says "Substrate"
(define tBuffer   800e-3)  ; Al0.04Ga0.96N, 0.8 um [R14]
(define XBuf      0.04)    ; buffer Al fraction [R14]
(define tChannel   40e-3)  ; GaN, 400 A [R14]
(define tGraded     6e-3)  ; graded AlGaN, 60 A [R14]
(define tBarrier    9e-3)  ; Al0.27Ga0.73N, 90 A [R14]
(define XmaxGrade 0.27)    ; grade top = barrier x [P2][R14]
(define tSiN       50e-3)  ; SiN 0.05 um [R14]
(define tGas      200e-3)  ; [NUM]

;; ---------------- lateral dimensions [um] ----------------
(define lContact 0.5)      ; [ASSUME] S/D length (not given)
(define Lsd 0.6)           ; source-drain spacing 0.6 um [R14]
(define Lg  0.05)          ; gate length 50 nm [R14]
(define Lsg (/ (- Lsd Lg) 2))   ; [ASSUME] gate centred (Fig. 2(a) sketch)
(define DeviceLength (+ lContact Lsd lContact))   ; 1.6 um
(define yG0 (+ lContact Lsg))
(define yG1 (+ yG0 Lg))
;; S/D: regrown n+ GaN in [14]; here metal from the channel top up through the
;; SiN plus an n+ Gaussian along its edges [ASSUME stand-in].

;; ---------------- derived edges ----------------
(define xSub 0)            (define XSub (- xSub tSub))
(define xBuffer XSub)      (define XBuffer (- xBuffer tBuffer))
(define xChannel XBuffer)  (define XChannel (- xChannel tChannel))
(define xGraded XChannel)  (define XGraded (- xGraded tGraded))
(define xBarrier XGraded)  (define XBarrier (- xBarrier tBarrier))
(define xSiN XBarrier)     (define XSiN (- xSiN tSiN))
(define xGas XSiN)         (define XGas (- xGas tGas))

;; ---------------- stack ----------------
(sdegeo:create-rectangle (position xSub 0 0)     (position XSub DeviceLength 0)     "Oxide" "substrate")
(sdegeo:create-rectangle (position xBuffer 0 0)  (position XBuffer DeviceLength 0)  "AlGaN" "buffer")
(sdegeo:create-rectangle (position xChannel 0 0) (position XChannel DeviceLength 0) "GaN"   "channel")
(sdegeo:create-rectangle (position xGraded 0 0)  (position XGraded DeviceLength 0)  "AlGaN" "graded")
(sdegeo:create-rectangle (position xBarrier 0 0) (position XBarrier DeviceLength 0) "AlGaN" "barrier")

;; ---------------- gate: on the barrier, through the SiN ----------------
(sdegeo:set-default-boolean "BAB")      ; new bodies are trimmed by existing ones
(sdegeo:create-rectangle (position XBarrier yG0 0) (position XSiN yG1 0) "Silver" "Con.Gate")

;; ---------------- SiN and gas ----------------
(sdegeo:create-rectangle (position xSiN 0 0) (position XSiN DeviceLength 0) "Nitride" "passivation")
(sde:separate-lumps)
(sdegeo:create-rectangle (position xGas 0 0) (position XGas DeviceLength 0) "Gas" "TopGas")
(sdegeo:set-default-boolean "ABA")

;; ---------------- Al mole fraction ----------------
;; Buffer: constant 0.04 [R14] (region-based, cannot leak into other regions).
(sdedr:define-constant-profile "BufMole" "xMoleFraction" XBuf)
(sdedr:define-constant-profile-region "BufMolePlace" "BufMole" "buffer")
;; Grade + barrier with NESTED windows (placements add where windows overlap):
;; window k starts at y = k*dy above the GaN and runs past the surface, adding
;; Xmax/N. Sum = linear grade in the graded layer, Xmax - dMole/2 in the barrier;
;; one more window starting just above the graded/barrier interface adds the
;; last dMole/2, so the barrier is exactly Xmax. Edge rows are off by <= dMole.
(define nGradeSlices 60)                  ; [NUM] 0.1 nm steps
(define dxGrade (/ tGraded nGradeSlices))
(define dMole (/ XmaxGrade nGradeSlices))
(define epsWin 1.3e-5)                    ; [NUM]
(do ((i 0 (+ i 1)))
    ((= i nGradeSlices))
  (let* ((xLo  (- xGraded (* i dxGrade)))
         (molX (if (= i 0) (/ dMole 2) dMole))
         (win  (string-append "GradeWin_"   (number->string i)))
         (prof (string-append "GradeMole_"  (number->string i)))
         (plc  (string-append "GradePlace_" (number->string i))))
    (sdedr:define-refeval-window win "Rectangle" (position xLo 0 0) (position (- XBarrier epsWin) DeviceLength 0))
    (sdedr:define-constant-profile prof "xMoleFraction" molX)
    (sdedr:define-constant-profile-placement plc prof win)))
(sdedr:define-refeval-window "BarTopWin" "Rectangle"
  (position (- xBarrier epsWin) 0 0) (position (- XBarrier epsWin) DeviceLength 0))
(sdedr:define-constant-profile "BarTopMole" "xMoleFraction" (/ dMole 2))
(sdedr:define-constant-profile-placement "BarTopPlace" "BarTopMole" "BarTopWin")

;; ---------------- doping ----------------
;; [ASSUME] unintentionally doped everywhere (no doping given in [14] / paper)
(sdedr:define-constant-profile "ndop_const" "nSiliconActiveConcentration" 1e10)
(sdedr:define-constant-profile-region "ndop_buf" "ndop_const" "buffer")
(sdedr:define-constant-profile-region "ndop_ch"  "ndop_const" "channel")
(sdedr:define-constant-profile-region "ndop_gr"  "ndop_const" "graded")
(sdedr:define-constant-profile-region "ndop_bar" "ndop_const" "barrier")
;; [ASSUME] deep acceptors in the lower buffer, as in the Synopsys example deck
(sdedr:define-refeval-window "DeepWin" "Rectangle" (position xBuffer 0 0) (position (+ XBuffer 0.2) DeviceLength 0))
(sdedr:define-constant-profile "trap_prof" "DeepLevels" 5e16)
(sdedr:define-constant-profile-placement "trap_prof1" "trap_prof" "DeepWin" 0.07)

;; n+ along the bottom and inner side of the S/D metal [ASSUME]
(sdedr:define-refeval-window "BaseLine.source.bot" "Line"
  (position xGraded 0 0) (position xGraded lContact 0))
(sdedr:define-refeval-window "BaseLine.source.side" "Line"
  (position xGraded lContact 0) (position XBarrier lContact 0))
(sdedr:define-refeval-window "BaseLine.drain.bot" "Line"
  (position xGraded (- DeviceLength lContact) 0) (position xGraded DeviceLength 0))
(sdedr:define-refeval-window "BaseLine.drain.side" "Line"
  (position xGraded (- DeviceLength lContact) 0) (position XBarrier (- DeviceLength lContact) 0))
(sdedr:define-gaussian-profile "prof.def" "NDopantActiveConcentration"
  "PeakPos" 0 "PeakVal" 5e19 "ValueAtDepth" 1e6 "Depth" 0.005 "Gauss" "Factor" 0.5)
(sdedr:define-analytical-profile-placement "dop.place.source.bot"  "prof.def" "BaseLine.source.bot"  "Negative" "NoReplace" "Eval")
(sdedr:define-analytical-profile-placement "dop.place.source.side" "prof.def" "BaseLine.source.side" "Negative" "NoReplace" "Eval")
(sdedr:define-analytical-profile-placement "dop.place.drain.bot"   "prof.def" "BaseLine.drain.bot"   "Negative" "NoReplace" "Eval")
(sdedr:define-analytical-profile-placement "dop.place.drain.side"  "prof.def" "BaseLine.drain.side"  "Positive" "NoReplace" "Eval")

;; ---------------- contacts ----------------
(define thermal.reg.bot
  (sdegeo:create-rectangle (position (+ xSub 0.01) 0 0) (position xSub DeviceLength 0) "Aluminum" "Con.thermal"))
(define source
  (sdegeo:create-rectangle (position xGraded 0 0) (position XSiN lContact 0) "Copper" "Cnt.Source"))
(define drain
  (sdegeo:create-rectangle (position xGraded (- DeviceLength lContact) 0) (position XSiN DeviceLength 0)
                           "Copper" "Cnt.Drain"))
(define gate.reg
  (list (car (find-body-id (position (- XBarrier (/ tSiN 2)) (/ (+ yG0 yG1) 2) 0)))))

(sdegeo:define-contact-set "source")
(sdegeo:set-contact source "source" "remove")
(sdegeo:define-contact-set "drain")
(sdegeo:set-contact drain "drain" "remove")
(sdegeo:define-contact-set "gate")
(sdegeo:set-contact gate.reg "gate" "remove")
(sdegeo:define-contact-set "thermal")
(sdegeo:set-contact thermal.reg.bot "thermal" "remove")

;; ---------------- mesh [NUM] ----------------
(define xmin (position:x (car (bbox (get-body-list)))))
(define xmax (position:x (cdr (bbox (get-body-list)))))
(define ymin (position:y (car (bbox (get-body-list)))))
(define ymax (position:y (cdr (bbox (get-body-list)))))

(sdedr:define-refinement-window "whole" "Rectangle" (position xmin ymin 0) (position xmax ymax 0))
(sdedr:define-refinement-size "RefDef.all" (/ (- xmax xmin) 30) (/ (- ymax ymin) 60)
                                           (/ (- xmax xmin) 180) (/ (- ymax ymin) 300))
(sdedr:define-refinement-function "RefDef.all" "DopingConcentration" "MaxGradient" 1)
(sdedr:define-refinement-placement "meshwhole" "RefDef.all" "whole")
(sdedr:define-refinement-function "RefDef.all" "MaxLenInt" "All" "All" 10e-3 2 "DoubleSide")
(sdedr:define-refinement-function "RefDef.all" "MaxLenInt" "All" "Contact" 5e-3 1.5)
;; <= 0.5 nm at the 2DEG-forming interfaces (GaN_HEMT_FermiStat readme)
(sdedr:define-refinement-function "RefDef.all" "MaxLenInt" "channel" "graded" 0.5e-3 1.2 "DoubleSide" "UseRegionNames")
(sdedr:define-refinement-function "RefDef.all" "MaxLenInt" "graded" "barrier" 0.5e-3 1.2 "DoubleSide" "UseRegionNames")

;; barrier + grade + top 30 nm of GaN, whole width: 1 nm vertical, 10 nm lateral
(sdedr:define-refinement-window "Ref.Win.Chan" "Rectangle"
  (position (+ xChannel 0.03) 0 0) (position XBarrier DeviceLength 0))
(sdedr:define-refinement-size "Ref.Def.Chan" 1e-3 10e-3 0.5e-3 5e-3)
(sdedr:define-refinement-placement "Ref.Place.Chan" "Ref.Def.Chan" "Ref.Win.Chan")
;; around the 50 nm gate: 2 nm lateral
(sdedr:define-refinement-window "Ref.Win.Gate" "Rectangle"
  (position (+ xChannel 0.03) (- yG0 0.05) 0) (position XBarrier (+ yG1 0.05) 0))
(sdedr:define-refinement-size "Ref.Def.Gate" 1e-3 2e-3 0.5e-3 1e-3)
(sdedr:define-refinement-placement "Ref.Place.Gate" "Ref.Def.Gate" "Ref.Win.Gate")

(sde:build-mesh "n@node@")
