#!/bin/sh
# run_d1.sh - Device 1 (paper Fig. 5(a), ref. [11]) final TCAD deck: mesh, then the runs, in this folder only.
# Sentaurus T-2022.03-SP2, terminal flow. Gate work function 6.415 eV in every run.
#
#   sh run_d1.sh mesh     sde_dvs.cmd -> n1_msh.tdr                                          (seconds)
#   sh run_d1.sh eq       n20: equilibrium, all contacts at 0 V                              (about 1 min)
#   sh run_d1.sh ns       n16: V_GS -3 -> +1 V at V_DS = 0, isothermal                        (about 15 min)
#   sh run_d1.sh tr       n17: Id-Vg at V_DS = 10 V, self-heating                             (about 5 h)
#   sh run_d1.sh o0       n18: Id-Vd at V_GS = 0 V, self-heating                              (about 2.5 h)
#   sh run_d1.sh o3       n19: Id-Vd at V_GS = 3 V, self-heating                              (about 2.5 h)
#   sh run_d1.sh all      mesh, eq, ns, tr, o0, o3 one after another                          (about 10 h)
#   sh run_d1.sh par      mesh, eq, ns, then tr, o0 and o3 side by side, as on 15 Oct          (about 5.5 h)
#   sh run_d1.sh check    start/end time and the model lines of every .out
#
# Start in the background:  nohup sh run_d1.sh par > run_d1.log 2>&1 &
# A run whose .out exists is skipped; delete the .out to redo it. Use a fresh folder (final_dev1), not
# GaN_Long_Channel, which holds the original runs n1-n16.

cd "$(dirname "$0")" || exit 1

need() { for f in "$@"; do [ -f "$f" ] || { echo "missing $f in $(pwd)"; exit 1; }; done; }

report() {
    f=$1
    if [ ! -f "$f" ]; then echo "  $f: not run yet"; return; fi
    echo "  $f"
    grep -m1 "Date:" "$f" | sed 's/^[[:space:]]*Date:/    started: /'
    if grep -q "simulation finished" "$f"; then
        grep -m1 "simulation finished" "$f" | sed 's/^.*(Date: /    finished: /; s/)\.$//'
    else
        echo "    NOT finished (still running, or stopped: see the end of $f)"
    fi
    for s in 'Parsing "Molefraction.txt"' 'Piezoelectric polarization model: strain' \
             'WorkFunction = 6.415 eV' 'ModelParameters file: sdevice_n13.par' 'relax = 1'; do
        printf '    %-44s %s\n' "$s" "$(grep -c -F "$s" "$f")"
    done
}

mesh() {
    if [ -f n1_msh.tdr ]; then echo "mesh: n1_msh.tdr exists, kept"; return; fi
    need sde_dvs.cmd
    sed 's/@node@/1/' sde_dvs.cmd > n1_dvs.cmd
    echo "mesh: start $(date)"
    sde -e -l n1_dvs.cmd > n1_dvs.out 2>&1
    if [ -f n1_msh.tdr ]; then echo "mesh: n1_msh.tdr written $(date)"; else echo "mesh failed: see n1_dvs.out"; exit 1; fi
}

run() {
    stem=$1
    if [ -f "${stem}_des.out" ]; then echo "${stem}: ${stem}_des.out exists, skipped"; return; fi
    need "${stem}_full.cmd" n1_msh.tdr sdevice_n13.par Molefraction.txt
    echo "${stem}: start $(date)"
    sdevice "${stem}_full.cmd" > "${stem}_des.out" 2>&1
    st=$?
    echo "${stem}: exit code $st at $(date)"
    report "${stem}_des.out"
}

case "${1:-}" in
    mesh) mesh ;;
    eq)   run n20 ;;
    ns)   run n16 ;;
    tr)   run n17 ;;
    o0)   run n18 ;;
    o3)   run n19 ;;
    all)  mesh; run n20; run n16; run n17; run n18; run n19 ;;
    par)  mesh; run n20; run n16
          run n17 & run n18 & run n19 &
          wait ;;
    check) for s in n20 n16 n17 n18 n19; do report "${s}_des.out"; done ;;
    *) echo "usage: sh run_d1.sh mesh | eq | ns | tr | o0 | o3 | all | par | check"; exit 1 ;;
esac
