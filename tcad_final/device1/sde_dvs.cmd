;; =============================================================================
;;  GaN_Long_Channel - device 1: long-channel PolFET of Nazir et al., IEEE TED
;;  72(9), 2025, Fig. 5(a), measured device of ref. [11] (Sohel et al., IEEE EDL
;;  41(1), 2020). Sentaurus Structure Editor deck, T-2022.03-SP2.  (2026-10-12)
;;  2026-10-12: nested mole-fraction windows (no double counting on edges).
;;
;;  Source tags:
;;   [P5a]  paper Fig. 5(a) / Sec. III text      [R11] ref. [11] text / Fig. 1-2
;;   [ASSUME] not given in either - modelling choice, revisit
;;   [NUM]  numerical / meshing only
;;
;;  Stack, bottom -> top:
;;   substrate (stand-in) / GaN / graded AlxGa1-xN 20 nm, x: 0 -> 0.4 / SiN 150 nm
;;   No AlGaN barrier: d_AlGaN = 0 nm [P5a]. The gate sits on the graded layer.
;;
;;  Coordinates: x vertical, pointing DOWN (substrate bottom x = 0, surface at
;;  negative x). Lower-case x... = bottom edge of a layer, upper-case X... = top.
;; =============================================================================

(sde:clear)
(sde:set-process-up-direction "+Z")

;; ---------------- layer thicknesses [um] ----------------
(define tSub     100e-3)  ; [ASSUME] electrically inert stand-in for the SI SiC substrate [R11]
(define tGaN     1.0)     ; [ASSUME] semi-insulating GaN, thickness not given in [R11]/[P5a]
(define tGraded  20e-3)   ; graded AlGaN channel, 20 nm [P5a][R11]
(define XmaxGrade 0.40)   ; Al fraction at the top of the grade [P5a][R11]
(define tSiN     150e-3)  ; LPCVD SiNx, 150 nm [R11]
(define tGas     350e-3)  ; [NUM] gas above the device

;; ---------------- lateral dimensions [um] ----------------
(define lContact 0.5)     ; [ASSUME] S/D metal length (not given)
(define Lgs 0.5)          ; source-gate spacing [P5a][R11]
(define Lg  0.7)          ; gate length (SiN opening) [P5a][R11]
(define Lgd 3.5)          ; gate-drain spacing [P5a][R11]
(define DeviceLength (+ lContact Lgs Lg Lgd lContact))   ; 5.7 um
(define yG0 (+ lContact Lgs))
(define yG1 (+ yG0 Lg))
;; Gate-connected field plate on the SiN, 0.3 um toward the drain [R11].
;; Fig. 5(a) does not draw it clearly; set #f to drop it.
(define useFieldPlate #t)
(define lFP 0.3)          ; [R11]
(define tFP 0.1)          ; [ASSUME] field-plate metal thickness
;; S/D: alloyed Ti/Al/Ni/Au ohmics [R11], drawn through the graded layer onto
;; the GaN [ASSUME, as Fig. 5(a) sketches the contacts reaching the GaN].

;; ---------------- derived edges ----------------
(define xSub 0)                     (define XSub (- xSub tSub))
(define xGaN XSub)                  (define XGaN (- xGaN tGaN))
(define xGraded XGaN)               (define XGraded (- xGraded tGraded))
(define xSiN XGraded)               (define XSiN (- xSiN tSiN))
(define xGas XSiN)                  (define XGas (- xGas tGas))

;; ---------------- stack ----------------
(sdegeo:create-rectangle (position xSub 0 0)    (position XSub DeviceLength 0)    "Oxide" "substrate")
(sdegeo:create-rectangle (position xGaN 0 0)    (position XGaN DeviceLength 0)    "GaN"   "channel")
(sdegeo:create-rectangle (position xGraded 0 0) (position XGraded DeviceLength 0) "AlGaN" "graded")

;; ---------------- gate: in a 0.7 um SiN opening, on the graded layer -----
(sdegeo:set-default-boolean "BAB")      ; new bodies are trimmed by existing ones
(sdegeo:create-rectangle (position XGraded yG0 0) (position XSiN yG1 0) "Silver" "Con.Gate")
(if useFieldPlate
    (begin
      (sdegeo:create-rectangle (position XSiN yG0 0) (position (- XSiN tFP) (+ yG1 lFP) 0)
                               "Silver" "Con.Gate")
      (sdegeo:bool-unite (find-material-id "Silver"))))

;; ---------------- SiN and gas ----------------
(sdegeo:create-rectangle (position xSiN 0 0) (position XSiN DeviceLength 0) "Nitride" "passivation")
(sde:separate-lumps)
(sdegeo:create-rectangle (position xGas 0 0) (position XGas DeviceLength 0) "Gas" "TopGas")
(sdegeo:set-default-boolean "ABA")      ; back to default: new bodies overwrite

;; ---------------- Al mole fraction: x(y) = Xmax*y/t, y up from GaN [P5a] ----
;; NESTED windows: window k runs from y = k*dy up past the surface and adds
;; Xmax/N, so a mesh row on a window edge is off by at most 0.002, never doubled.
(define nGradeSlices 200)                 ; [NUM] 0.1 nm steps
(define dxGrade (/ tGraded nGradeSlices))
(define dMole (/ XmaxGrade nGradeSlices))
(define epsWin 1.3e-5)                    ; [NUM] top edge reaches past the surface
(do ((i 0 (+ i 1)))
    ((= i nGradeSlices))
  (let* ((xLo  (- xGraded (* i dxGrade)))
         (molX (if (= i 0) (/ dMole 2) dMole))      ; mid-point staircase
         (win  (string-append "GradeWin_"   (number->string i)))
         (prof (string-append "GradeMole_"  (number->string i)))
         (plc  (string-append "GradePlace_" (number->string i))))
    (sdedr:define-refeval-window win "Rectangle" (position xLo 0 0) (position (- XGraded epsWin) DeviceLength 0))
    (sdedr:define-constant-profile prof "xMoleFraction" molX)
    (sdedr:define-constant-profile-placement plc prof win)))

;; ---------------- doping ----------------
;; Unintentionally doped layers [ASSUME]
(sdedr:define-constant-profile "ndop_const" "nSiliconActiveConcentration" 1e10)
(sdedr:define-constant-profile-region "ndop_const_GaN" "ndop_const" "channel")
(sdedr:define-constant-profile-region "ndop_const_Graded" "ndop_const" "graded")
;; Deep acceptors making the lower GaN semi-insulating [R11 "semi-insulating GaN"],
;; density/profile [ASSUME] carried over from the previous deck
(sdedr:define-refeval-window "DeepWin" "Rectangle" (position 0.5 0 0) (position (+ XGaN 0.2) DeviceLength 0))
(sdedr:define-constant-profile "trap_prof" "DeepLevels" 5e16)
(sdedr:define-constant-profile-placement "trap_prof1" "trap_prof" "DeepWin" 0.07)

;; n+ along the bottom and inner side of S/D metal [ASSUME]: alloyed-contact stand-in
(sdedr:define-refeval-window "BaseLine.source.bot" "Line"
  (position xGraded 0 0) (position xGraded lContact 0))
(sdedr:define-refeval-window "BaseLine.source.side" "Line"
  (position xGraded lContact 0) (position XGraded lContact 0))
(sdedr:define-refeval-window "BaseLine.drain.bot" "Line"
  (position xGraded (- DeviceLength lContact) 0) (position xGraded DeviceLength 0))
(sdedr:define-refeval-window "BaseLine.drain.side" "Line"
  (position xGraded (- DeviceLength lContact) 0) (position XGraded (- DeviceLength lContact) 0))
(sdedr:define-gaussian-profile "prof.def" "NDopantActiveConcentration"
  "PeakPos" 0 "PeakVal" 5e19 "ValueAtDepth" 1e6 "Depth" 0.005 "Gauss" "Factor" 0.5)
(sdedr:define-analytical-profile-placement "dop.place.source.bot"  "prof.def" "BaseLine.source.bot"  "Negative" "NoReplace" "Eval")
(sdedr:define-analytical-profile-placement "dop.place.source.side" "prof.def" "BaseLine.source.side" "Negative" "NoReplace" "Eval")
(sdedr:define-analytical-profile-placement "dop.place.drain.bot"   "prof.def" "BaseLine.drain.bot"   "Negative" "NoReplace" "Eval")
(sdedr:define-analytical-profile-placement "dop.place.drain.side"  "prof.def" "BaseLine.drain.side"  "Positive" "NoReplace" "Eval")

;; ---------------- contacts ----------------
(define thermal.reg.bot
  (sdegeo:create-rectangle (position (+ xSub 0.01) 0 0) (position xSub DeviceLength 0) "Aluminum" "Con.thermal"))
;; S/D metal: from the GaN top (graded bottom) up through the SiN
(define source
  (sdegeo:create-rectangle (position xGraded 0 0) (position XSiN lContact 0) "Copper" "Cnt.Source"))
(define drain
  (sdegeo:create-rectangle (position xGraded (- DeviceLength lContact) 0) (position XSiN DeviceLength 0)
                           "Copper" "Cnt.Drain"))
(define gate.reg
  (list (car (find-body-id (position (- XGraded (/ tSiN 2)) (/ (+ yG0 yG1) 2) 0)))))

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
(sdedr:define-refinement-function "RefDef.all" "MaxLenInt" "channel" "graded" 0.5e-3 1.2 "DoubleSide" "UseRegionNames")

;; graded layer + top 50 nm of GaN, whole device: 1 nm vertical, 25 nm lateral
(sdedr:define-refinement-window "Ref.Win.Chan" "Rectangle"
  (position (+ xGraded 0.05) 0 0) (position XGraded DeviceLength 0))
(sdedr:define-refinement-size "Ref.Def.Chan" 1e-3 25e-3 0.5e-3 10e-3)
(sdedr:define-refinement-placement "Ref.Place.Chan" "Ref.Def.Chan" "Ref.Win.Chan")
;; under and around the gate: 10 nm lateral
(sdedr:define-refinement-window "Ref.Win.Gate" "Rectangle"
  (position (+ xGraded 0.05) (- yG0 0.2) 0) (position XGraded (+ yG1 lFP 0.2) 0))
(sdedr:define-refinement-size "Ref.Def.Gate" 1e-3 10e-3 0.5e-3 5e-3)
(sdedr:define-refinement-placement "Ref.Place.Gate" "Ref.Def.Gate" "Ref.Win.Gate")

(sde:build-mesh "n@node@")
