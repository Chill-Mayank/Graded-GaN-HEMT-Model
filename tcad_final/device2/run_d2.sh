#!/bin/sh
# run_d2.sh - Device 2 (paper Fig. 5(b)) final TCAD deck: mesh, then the three simulations, one after another.
# Sentaurus T-2022.03-SP2, terminal flow. Works only on the files in this folder.
#
#   sh run_d2.sh all      mesh, eq, lin, sat (about 4 h of wall time on our server)
#   sh run_d2.sh mesh     sde_dvs.cmd -> n1_msh.tdr                                   (about 1 min)
#   sh run_d2.sh eq       run n5: equilibrium                                         (about 30 s)
#   sh run_d2.sh lin      run n8: V_GS -3 -> +1 V at V_DS = 0.05 V, 19 snapshots      (about 1 h)
#   sh run_d2.sh sat      run n7: V_GS -3 -> +1 V at V_DS = 5 V                        (about 3 h)
#   sh run_d2.sh check    start and end time and the model lines of every .out
#
# Start long jobs in the background so a dropped SSH session does not stop them:
#   nohup sh run_d2.sh all > run_d2.log 2>&1 &
# A run whose .out already exists is skipped, so finished results are never overwritten; to redo one, delete its
# .out first. Use a fresh folder for the final check, not GaN_Dev2, which holds the original runs.

cd "$(dirname "$0")" || exit 1

need() {
    for f in "$@"; do
        [ -f "$f" ] || { echo "missing $f in $(pwd)"; exit 1; }
    done
}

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
             'WorkFunction = 5.45 eV' 'relax = 1' 'a0 = 3.1859'; do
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
    deck=$1; stem=$2
    if [ -f "${stem}_des.out" ]; then echo "$deck: ${stem}_des.out exists, skipped"; return; fi
    need "$deck" n1_msh.tdr sdevice_n5.par Molefraction.txt
    echo "$deck: start $(date)"
    sdevice "$deck" > "${stem}_des.out" 2>&1
    st=$?
    echo "$deck: exit code $st at $(date)"
    report "${stem}_des.out"
}

case "${1:-}" in
    mesh) mesh ;;
    eq)   run n5_full.cmd n5 ;;
    lin)  run n8_full.cmd n8 ;;
    sat)  run n7_full.cmd n7 ;;
    all)  mesh; run n5_full.cmd n5; run n8_full.cmd n8; run n7_full.cmd n7 ;;
    check)
        for s in n5 n8 n7; do report "${s}_des.out"; done
        echo "  snapshots n8_vg_*_des.tdr: $(ls n8_vg_*_des.tdr 2>/dev/null | wc -l) (a full run writes 19)" ;;
    *) echo "usage: sh run_d2.sh all | mesh | eq | lin | sat | check"; exit 1 ;;
esac
