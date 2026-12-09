# cut_d1.tcl - Sentaurus Visual, batch: vertical cuts of the Device 1 calibration runs (equilibrium).
# y = 1.35 um: gate centre (gate 1.0-1.7 um); y = 3.5 um: gate-drain access region (Hall comparison, as n2/n20).
set H [pwd]
# 8 Dec, second set: n25-n27 (first set n20-n24 already cut)
foreach r {n25 n26 n27} {
  set f $H/${r}_Equi_des.tdr
  if {![file exists $f]} { puts "missing $f"; continue }
  load_file $f -name ${r}_Equi_des
  create_plot -dataset ${r}_Equi_des
  foreach {tag y} {gate 1.35 acc 3.5} {
    set cut [create_cutline -plot Plot_${r}_Equi_des -type y -at $y]
    export_variables {X eDensity ConductionBandEnergy PE_Charge xMoleFraction} -dataset $cut -filename $H/d1_${r}_${tag}.csv -overwrite
    puts "wrote d1_${r}_${tag}.csv"
  }
}
exit
