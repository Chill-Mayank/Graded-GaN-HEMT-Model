* n34 2026-12-11 (Device 1 final physics, option B): n33 with one change: gate nonlocal tunnelling off
*   (line 'eBarrierTunneling "GateNLM"' removed; the NonLocal mesh definition stays, unused). n33's gate
*   eRecVelocity 1e2 cm/s left I_G unchanged (199.16 mA at V_GS 3, V_DS 0), so the forward gate current flowed through
*   the gate tunnelling model, not the thermionic boundary condition. [CALIBRATE]: the measured gate of [R11] passes
*   at most a few mA there (I_D 0.5 mA [P, Fig. 7(a)]). Source/drain tunnelling (their ohmic emulation) unchanged.
* n33 2026-12-11 (Device 1 final physics, option B): n32 with one change: gate thermionic recombination velocity
*   eRecVelocity = hRecVelocity = 1e2 cm/s (default for a Schottky contact is the thermionic value, ~1e6-1e7 cm/s) [CALIBRATE].
*   n32 gate took 199 mA at V_GS = 3 V, V_DS = 0 (forward conduction over phi_B ~1.87 eV); measured I_D there is 0.5 mA [P, Fig. 7(a)],
*   so the real gate passes at most a few mA. Work function 5.15 eV kept: electrostatics, n_s calibration and n28/n30 unchanged.
* n32 2026-12-09 (Device 1 final physics, option B): n19 with the n28 physics set, nothing else:
*   gate WF 6.415 -> 5.15 eV (Ni [Michaelson 1977]; gate of [R11] Ni-Au-Ni) and Parameter sdevice_n13.par -> sdevice_n25.par
*   (grade relax 0.70 [CALIBRATE, device1_cal n22-n25]). Bias path, mesh, traps, solver unchanged. Purpose: Fig. 7(a) TCAD check, Id-Vd at V_GS = 3 V, final physics.
* n19_full.cmd - Device 1 (paper Fig. 5(a), ref. [11]), final deck, 2026-12-06
* = n15_full.cmd with one change: gate work function 6.2 -> 6.415 eV. Id-Vd at V_GS = 3 V, V_DS 0 -> 10 V (Fig. 7(a)).

File {
  Grid=    "n1_msh.tdr"
  Parameter="sdevice_n25.par"

  Plot=   "n34_des.tdr"
  Current="n34_des.plt"
  Output= "n34_des.log"
}

* gate work function 6.415 eV [CALIBRATE]: n13's turn-on (10 mA at V_DS = 10 V: -0.995 V with 6.2 eV) moved
* +0.215 V onto the measured -0.78 V [P, Fig. 6(a)]; decided 2026-10-29 (Ni-Au-Ni gate [11])

* [ASSUME] surface donors (from the Synopsys example), now at the graded-AlGaN/SiN surface
Physics (MaterialInterface= "AlGaN/Nitride") {
  Traps (
    (
     Donor 
     Conc=3.3e13 
     Level 
     FromMidBandGap 
     EnergyMid=1.2 
     eXsection=1e-30 
     hXsection=1e-14 
     Add2TotalDoping(ChargedTraps)
    )
  )
}

* [ASSUME] acceptor traps in the GaN (region "channel" is now the whole GaN layer)
Physics (Region="channel") {
  Traps(
    (Acceptor Level Conc= 1e15 EnergyMid= 0.45 FromMidBandGap 
     eXSection=1e-15 hXSection=1e-15 )
  )
}

* Device 1 (2026-10-09): no buffer/seed regions any more. The bottom face of the
* GaN touches the inert substrate stand-in; switch off its polarization sheet
* charge there, otherwise it attracts a spurious electron layer at the GaN bottom.
Physics (MaterialInterface="GaN/Oxide") {
  PiezoElectric_Polarization(activation= 0.0)
}

Plot {
  Potential eQuasiFermi hQuasiFermi
  eDensity hDensity SpaceCharge
  Current eCurrent hCurrent CurrentPotential
  ElectricField SemiconductorElectricField InsulatorElectricField
  eMobility hMobility
  eVelocity hVelocity
  Doping DonorConcentration AcceptorConcentration
  PE_Polarization/vector
  PE_Charge PiezoCharge
  ConductionBandEnergy ValenceBandEnergy
  ElectronAffinity
  BandGap EffectiveBandGap BandGapNarrowing
  QCEffectiveBandGap
  xMolefraction yMolefraction
  LatticeTemperature eTemperature hTemperature
  lHeatFlux TotalHeat
  eJouleHeat hJouleHeat JouleHeat
  PeltierHeat ThomsonHeat RecombinationHeat
  DissipationRateDensity
  OpticalAbsorptionHeat
  ThermalConductivity LatticeHeatCapacity
}

Math {
  NumberOfThreads= 8
  ParallelLicense (Wait)
  Wallclock
  Digits= 5
  ErrRef(electron)= 1.000e+04
  ErrRef(hole)= 1.000e+04
  RHSMin= 1.000e-10
  Extrapolate
  Transient= BE
  ExtendedPrecision(80)
  TensorGridAniso(aniso)
  ComputeDopingConcentration
  RefDens_eGradQuasiFermi_EParallelToInterface_HFS= 1.000e+08
  RefDens_hGradQuasiFermi_EParallelToInterface_HFS= 1.000e+08
  Method= Blocked
  SubMethod= ILS(set=12 )
  ILSrc= "set(12) {
          iterative (gmres(100), tolrel=1e-10, tolunprec=1e-4, maxit=200);
          preconditioning (ilut(1e-08,-1),left);
          ordering (symmetric=nd, nonsymmetric=mpsilst); 
          options(verbose=0, refineresidual=10);
          };"
  NonLocal "GateNLM"   (
    Electrode="gate"
    Digits= 4
    Length= 12e-7
    EnergyResolution= 1e-3
  )
  NonLocal "SourceNLM" (
    Electrode="source"
	Digits= 4
	Length= 12e-7
	EnergyResolution= 1e-3
  )			  
  NonLocal "DrainNLM"  (
    Electrode="drain"
	Digits= 4
	Length= 12e-7
	EnergyResolution= 1e-3
  )	
}



Physics {
  Temperature=  300.00
  AreaFactor=    1e+03

  Fermi
  Thermionic
  TEPower(analytic)
  Thermodynamic
  Piezoelectric_Polarization(strain)
  DefaultParametersFromFile
  EffectiveIntrinsicDensity(NoBandgapNarrowing)

  Recombination (
    SRH
    Radiative
  )

  Mobility (
    DopingDependence(Masetti)
    HighFieldSaturation(
      CaugheyThomas
    )
  )

  Aniso (
    Poisson
    direction(SimulationSystem)= (1 0 0)
  )

  eBarrierTunneling "SourceNLM"
  eBarrierTunneling "DrainNLM"

  Traps(
    (Acceptor SFactor = "DeepLevels" Level  EnergyMid=+0.45 FromMidBandGap
     eXSection=1e-15 hXSection=1e-15 )
  )
}

* n15 2026-10-15: Id-Vd at VGS = 3 V, VDS 0 -> 10 V, n13 thermal setup. Compare Fig. 7(a) slope 6-10 V
Electrode {
  { Name="gate"   Voltage= (0 at 0, 3 at 3) Schottky Workfunction= 5.15 eRecVelocity= 1e2 hRecVelocity= 1e2 Resist= 10. }
  { Name="drain"  Voltage= (0 at 0, 0 at 3, 10 at 13) Schottky Workfunction= 4.3 Resist= 400. }
  { Name="source" Voltage= 0 Schottky Workfunction= 4.3 Resist= 400. }
}
Thermode {
  { Name="thermal" Temperature= 300 SurfaceResistance= 2.9e-4 }
  { Name="gate"    Temperature= 300 SurfaceResistance= 2 }
  { Name="drain"   Temperature= 300 SurfaceResistance= 2 }
  { Name="source"  Temperature= 300 SurfaceResistance= 2 }
}
Solve {
  Coupled (Iterations= 10000 LinesearchDamping= 1e-5) { Poisson }
  Coupled (Iterations= 100) { Poisson Electron Hole }
  Coupled (Iterations= 100) { Poisson Electron Hole Temperature }
  Transient ( InitialTime= 0 FinalTime= 13 InitialStep= 1e-4 MaxStep= 0.02 MinStep= 1e-10 Increment= 1.3 ) { Coupled { Poisson Electron Hole Temperature } }
  Plot (FilePrefix= "n34_end")
}
