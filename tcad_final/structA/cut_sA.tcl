# cut_sA.tcl - Sentaurus Visual, batch: vertical cut at the gate centre (Y = 0.8 um) of Structure A, equilibrium.
# n5 (final_structA, buffer relaxed) and the original n4 (GaN_SecII, GaN relaxed) for comparison.
# Run from final_structA:  svisual -b cut_sA.tcl
set H /home/TESLA/Synopsys1/STDB/hemt
foreach {tdr name out} [list \
    $H/final_structA/n5_Equi_des.tdr n5_Equi_des $H/final_structA/sA_n5_cut.csv \
    $H/GaN_SecII/n4_Equi_des.tdr     n4_Equi_des $H/final_structA/sA_n4_cut.csv] {
  load_file $tdr -name $name
  create_plot -dataset $name
  set cut [create_cutline -plot Plot_$name -type y -at 0.8]
  export_variables {X eDensity ConductionBandEnergy xMoleFraction} -dataset $cut -filename $out -overwrite
  puts "wrote $out"
}
exit
