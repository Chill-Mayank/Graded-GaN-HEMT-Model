#!/bin/sh
# Structure A final runs. Usage: sh run_sA.sh mesh | n4 | n5 | all | check
# Skips a run whose .out already exists. One job at a time.
set -e
run() { if [ -f "$1_des.out" ]; then echo "skip $1 ($1_des.out exists)"; else sdevice "$1_full.cmd" > "$1_des.out" 2>&1; fi; }
case "$1" in
  mesh) if [ -f n1_msh.tdr ]; then echo 'skip mesh'; else sed 's/@node@/1/' sde_dvs.cmd > n1_dvs.cmd; sde -e -l n1_dvs.cmd > n1_dvs.out 2>&1; fi ;;
  n4) run n4 ;;
  n5) run n5 ;;
  all) sh "$0" mesh; run n4; run n5 ;;
  check)
    for r in n4 n5; do
      [ -f "${r}_des.out" ] || { echo "$r: no .out"; continue; }
      echo "== $r"; ls -l --time-style=+%F_%T "${r}_des.out" | awk '{print "  .out time", $6}'
      for k in 'Parsing "Molefraction.txt"' 'Piezoelectric polarization model: strain' 'WorkFunction = 5.45' 'relax = 1' 'a0 = 3.1859' 'eQuantumPotential'; do
        printf '  %-45s %s\n' "$k" "$(grep -c "$k" "${r}_des.out" || true)"; done
      grep -E 'simulation (finished|failed)|Total CPU' "${r}_des.out" | tail -2
    done ;;
  *) echo "usage: sh run_sA.sh mesh|n4|n5|all|check" ;;
esac
