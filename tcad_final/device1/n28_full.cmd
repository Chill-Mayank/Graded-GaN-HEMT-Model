* n28 2026-12-08 (Device 1 option B test): n17 (Id-Vg, V_DS = 10 V, self-heating) with the n25 physics:
*   gate WF 5.15 eV (Ni) and grade relax = 0.70 (sdevice_n25.par); surface donors unchanged (1.2 eV). Access n_s 6.68e12.
* n17_full.cmd - Device 1 (paper Fig. 5(a), ref. [11]), final deck, 2026-12-06
* = n13_full.cmd with one change: gate work function 6.2 -> 6.415 eV. Id-Vg at V_DS = 10 V, V_GS -1.6 -> 3 V (Fig. 6(a)).

File {
  Grid=    "n1_msh.tdr"
  Parameter="sdevice_n25.par"

  Plot=   "n28_des.tdr"
  Current="n28_des.plt"
  Output= "n28_des.log"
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

  eBarrierTunneling "GateNLM"
  eBarrierTunneling "SourceNLM"
  eBarrierTunneling "DrainNLM"

  Traps(
    (Acceptor SFactor = "DeepLevels" Level  EnergyMid=+0.45 FromMidBandGap
     eXSection=1e-15 hXSection=1e-15 )
  )
}

* n13 2026-10-15: n8 + thermal fix (SiC kappa in substrate, bottom R 2.9e-4 cm2K/W, Rth ~5 K.mm/W [CALC])
* Thermal setup from the Synopsys GaN self-heating example (GaN_HFET_SH) [EX]:
*  bottom thermode: SurfaceResistance, example range 2e-4 ... 2.4e-3 cm2K/W, start 2e-4 [CALIBRATE]
*  gate/drain/source thermodes: 2 cm2K/W (heat leaves mainly through the substrate) [EX]
Electrode {
  { Name="gate"   Voltage= (0 at 0, 0 at 1, -1.6 at 2, 3 at 6.6) Schottky Workfunction= 5.15 Resist= 10. }
  { Name="drain"  Voltage= (0 at 0, 10 at 1) Schottky Workfunction= 4.3 Resist= 400. }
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
  Transient ( InitialTime= 0 FinalTime= 6.6 InitialStep= 1e-4 MaxStep= 0.02 MinStep= 1e-10 Increment= 1.3 ) { Coupled { Poisson Electron Hole Temperature } }
  Plot (FilePrefix= "n28_end")
}
