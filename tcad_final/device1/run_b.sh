#!/bin/sh
# run_b.sh - Device 1 option-B final runs (9 Dec 2026), in final_dev1_cal (has n1_msh.tdr and Molefraction.txt).
#   sh run_b.sh load      show running sdevice jobs, their folders, CPU load and free memory
#   sh run_b.sh ns        n30 (gate sweep, V_DS = 0, isothermal, ~1 h)
#   sh run_b.sh out       n31 and n32 side by side (output curves with self-heating, ~2.5-5 h)
#   sh run_b.sh check     start/end lines and model lines of each .out
# ns/out refuse to start if the 1-minute load is above 24 (32 cores, each run asks for up to 8 threads).
cd "$(dirname "$0")" || exit 1
load() {
  echo "== running sdevice jobs:"; ps -eo pid,etime,rss,args | grep '[s]device' | awk '{printf "  pid %-8s %-11s %5.1f GB  %s\n",$1,$2,$3/1048576,$NF}'
  for p in $(pgrep -f "sdevice "); do echo "  $p -> $(readlink /proc/$p/cwd)"; done
  echo "== load: $(cut -d' ' -f1-3 /proc/loadavg)   cores: $(nproc)"; free -g | awk 'NR==2{print "== memory free/available GB: "$4" / "$7}'
}
busy() { l=$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1); [ "$l" -gt 24 ] && { echo "load $l > 24: not starting; run 'sh run_b.sh load' and wait"; exit 1; }; return 0; }
need() { for f in n1_msh.tdr Molefraction.txt sdevice_n25.par "$@"; do [ -f "$f" ] || { echo "missing $f here"; exit 1; }; done; }
run1() { if [ -f "$1_des.out" ]; then echo "$1: .out exists, skipped"; else echo "$1: start $(date)"; sdevice "$1_full.cmd" > "$1_des.out" 2>&1; echo "$1: exit $? $(date)"; fi; }
case "${1:-}" in
  load) load ;;
  ns)   need n30_full.cmd; load; busy; run1 n30 ;;
  out)  need n31_full.cmd n32_full.cmd; load; busy; run1 n31 & run1 n32 & wait ;;
  check)
    for r in n30 n31 n32; do
      [ -f "${r}_des.out" ] || { echo "$r: not run"; continue; }
      echo "== $r"; grep -m1 "Date:" "${r}_des.out"
      for k in 'WorkFunction = 5.15' 'relax = 0.7' 'ModelParameters file: sdevice_n25.par'; do printf '  %-40s %s\n' "$k" "$(grep -c -F "$k" "${r}_des.out")"; done
      grep -E 'simulation (finished|failed)' "${r}_des.out" | tail -1
    done ;;
  *) echo "usage: sh run_b.sh load | ns | out | check" ;;
esac
