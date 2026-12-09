* n5 2026-12-08: n4 + strain reference, the one change: buffer relaxed, layers above strained to a0 = 3.1859 A
*   (sdevice_n5.par), as Device 2 run n5. Gate WF 5.45 eV and everything else unchanged.
* n4 2026-10-15: n3 + density gradient (eQuantumPotential), MaterialDB default gamma/theta [ASSUME; test for Fig. 1(a) peak shape]
* common_des.cmd - paper Sec. II / Fig. 1(a) structure = ref. [14] Fig. 2(a), VGS = VDS = 0

File {
  Grid=    "n1_msh.tdr"
  Parameter="sdevice_n5.par"

  Plot=   "n5_des.tdr"
  Current="n5_des.plt"
  Output= "n5_des.log"
}

* [ASSUME] gate metal not given in [14]; WF 5.15 eV = Ni (Michaelson, JAP 48, 4729, 1977). Revisit.
Electrode {
  { Name="gate"   Voltage= (0 at 0,  0 at 1e-3) Schottky Workfunction= 5.45 Resist= 10. }
  { Name="drain"  Voltage= (0 at 0,  0 at 1e-3) Schottky Workfunction= 4.3 Resist= 10. } 
  { Name="source" Voltage= 0 Schottky Workfunction= 4.3  Resist= 10. }
}

* [ASSUME] surface donors (from the Synopsys example), now at the graded-AlGaN/SiN surface
Physics (MaterialInterface= "AlGaN/Nitride") {
  Traps (
    (
     Donor 
     Conc=3e13 
     Level 
     FromMidBandGap 
     EnergyMid=0.36 
     eXsection=1e-30 
     hXsection=1e-14 
     Add2TotalDoping(ChargedTraps)
    )
  )
}

* [ASSUME] acceptor traps in the 40 nm GaN channel (not given in [14] or the paper)
Physics (Region="channel") {
  Traps(
    (Acceptor Level Conc= 1e15 EnergyMid= 0.45 FromMidBandGap 
     eXSection=1e-15 hXSection=1e-15 )
  )
}

* [ASSUME] the Oxide block is only a stand-in for the unspecified substrate of [14];
* switch off the polarization sheet at its interface with the Al0.04GaN buffer.
Physics (MaterialInterface="AlGaN/Oxide") {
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
*------------------------------------------------------------------------------
*  Device 1 (long-channel PolFET, paper Fig. 5(a) / ref. [11])
*  Stage 1 check: equilibrium only (Vgs = Vds = 0). Transient sweep removed.
*------------------------------------------------------------------------------


Physics {
  Temperature=  300.00
  AreaFactor=    1e+03

  Fermi
  Thermionic
  Piezoelectric_Polarization(strain)
  DefaultParametersFromFile
  eQuantumPotential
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

Solve {
  Coupled (Iterations= 10000 LinesearchDamping= 1e-5) { Poisson }
  Coupled (Iterations= 100) { Poisson eQuantumPotential }
  Coupled (Iterations= 100) { Poisson Electron Hole eQuantumPotential }
  Plot(FilePrefix="n5_Equi")
}
