#!/bin/sh
# run_cal.sh - Device 1 option B calibration (8 Dec 2026): equilibrium runs, one after another (about 1 min each).
#   n20 baseline (WF 6.415 eV) | n21 WF 5.15 eV (Ni) | n22/n23/n24 = n21 + grade relax 0.4/0.6/0.8
#   sh run_cal.sh all      mesh, then n20 ... n24 (a run whose .out exists is skipped)
#   sh run_cal.sh check    start/end lines and the model lines of every .out
#   nohup sh run_cal.sh tr3 > tr3.log 2>&1 &   n17 (WF 6.415, reference), n28 (B, donors 1.2), n29 (B, Hall donors): Id-Vg at 10 V, parallel, ~5 h
#   sh run_cal.sh cut      svisual cuts at the gate centre (y = 1.35 um) and in the access region (y = 3.5 um) + n_s table
cd "$(dirname "$0")" || exit 1
RUNS="${RUNS:-n20 n21 n22 n23 n24 n25 n26 n27}"
case "${1:-}" in
  all)
    if [ ! -f n1_msh.tdr ]; then sed 's/@node@/1/' sde_dvs.cmd > n1_dvs.cmd; sde -e -l n1_dvs.cmd > n1_dvs.out 2>&1; fi
    [ -f n1_msh.tdr ] || { echo "mesh failed: see n1_dvs.out"; exit 1; }
    for r in $RUNS; do
      if [ -f "${r}_des.out" ]; then echo "$r: skipped (.out exists)"; else echo "$r: start $(date)"; sdevice "${r}_full.cmd" > "${r}_des.out" 2>&1; echo "$r: exit $? $(date)"; fi
    done ;;
  check)
    for r in $RUNS; do
      [ -f "${r}_des.out" ] || { echo "$r: not run"; continue; }
      echo "== $r  $(ls -l --time-style=+%F_%T ${r}_des.out | awk '{print $6}')"
      for k in 'Parsing "Molefraction.txt"' 'Piezoelectric polarization model: strain' 'WorkFunction = 6.415' 'WorkFunction = 5.15' 'relax = 1' 'relax = 0.4' 'relax = 0.6' 'relax = 0.8' 'relax = 0.7' 'EnergyMid=1.5' 'EnergyMid=1.8'; do
        printf '  %-44s %s\n' "$k" "$(grep -c -F "$k" "${r}_des.out")"; done
      grep -E 'simulation (finished|failed)' "${r}_des.out" | tail -1
    done ;;
  cut)
    svisual -b cut_d1.tcl > cut_d1.log 2>&1 ;;
  cut2)
    svisual -b cut_d1b.tcl > cut_d1b.log 2>&1
    for r in n25 n26 n27; do for y in gate acc; do [ -f "d1_${r}_${y}.csv" ] && sh ns_d1.sh "d1_${r}_${y}.csv"; done; done ;;
  cutx)
    for r in $RUNS; do for y in gate acc; do [ -f "d1_${r}_${y}.csv" ] && sh ns_d1.sh "d1_${r}_${y}.csv"; done; done ;;
  tr3)
    for r in n17 n28 n29; do
      if [ -f "${r}_des.out" ]; then echo "$r: skipped (.out exists)"; else (echo "$r: start $(date)"; sdevice "${r}_full.cmd" > "${r}_des.out" 2>&1; echo "$r: exit $? $(date)") & fi
    done
    wait ;;
  *) echo "usage: sh run_cal.sh all | check | cut | cut2 | tr3" ;;
esac
