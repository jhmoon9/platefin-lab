#!/bin/bash
# sweep.sh: run the base case "platefin" at several inlet velocities.
#
#   bash scripts/sweep.sh                  # U = 1 2 3 m/s
#   bash scripts/sweep.sh 1 1.5 2 2.5 3    # other velocities: list them ALL
#   FORCE=1 bash scripts/sweep.sh          # re-run even if up to date
#
# Each velocity gets a copy runs/U<value> of the base case in which only the
# line "Uin ...;" of 0/U is changed. A copy is re-used if its inputs and the
# finished log are unchanged, so running the script twice is safe and fast.
# The screen output of each run goes to runs/U<value>.log, outside the copy,
# because Allrun first cleans the copy (including its log.* files).
# Results: runs/results/summary.csv, parametric.png, U*_field.png, and the
# hand-calculation comparison printed at the end. runs/results/ is deleted
# and written anew on every call, so it compares only the velocities of
# that call.
set -u
KIT=$(cd "$(dirname "$0")/.." && pwd)
BASE="$KIT/platefin"
RUNS="$KIT/runs"
VELOCITIES=${*:-"1 2 3"}

case "$KIT" in
    *" "*)
        echo "The folder path contains a space, which OpenFOAM cannot handle:"
        echo "    $KIT"
        echo "Copy the kit to a path without spaces, e.g. ~/platefin_kit"
        exit 1 ;;
esac
if ! command -v buoyantSimpleFoam > /dev/null 2>&1
then
    echo "OpenFOAM is not loaded. Type this first, then run again:"
    echo "    source /usr/lib/openfoam/openfoam2512/etc/bashrc"
    exit 1
fi
if [ ! -f "$BASE/0/U" ] || ! grep -q "^Uin " "$BASE/0/U"
then
    echo "Base case $BASE/0/U with a line 'Uin <value>;' not found."
    exit 1
fi

# seconds from a monotonic clock (the WSL wall clock can jump while running)
now() {
    if [ -r /proc/uptime ]; then cut -d' ' -f1 /proc/uptime; else date +%s; fi
}

# checksum of everything that defines the case (not results or the mesh)
inputs_sum() {
    ( cd "$1" && find 0 system constant -maxdepth 1 -type f | LC_ALL=C sort \
        | xargs md5sum ) | md5sum | cut -c1-32
}

# true if $1 is a plain positive decimal number such as 2, 1.5 or .5
is_velocity() {
    awk -v u="$1" 'BEGIN { exit !(u ~ /^[0-9]*\.?[0-9]+$/ && u + 0 > 0) }'
}

mkdir -p "$RUNS"
t_all=$(now)
dirs=()
for U in $VELOCITIES
do
    if ! is_velocity "$U"
    then
        echo "Skipping '$U': not a positive number"
        continue
    fi
    run="$RUNS/U$U"
    log="$RUNS/U$U.log"
    want="$(inputs_sum "$BASE") U=$U"
    if [ -z "${FORCE:-}" ] && [ -f "$run/.inputs" ] \
       && [ "$(cat "$run/.inputs")" = "$want" ] \
       && grep -q "^End" "$run/log.buoyantSimpleFoam" 2> /dev/null
    then
        echo "U = $U m/s: up to date, re-using $run"
        dirs+=("$run")
        continue
    fi
    rm -rf "$run"
    mkdir -p "$run/constant"
    cp -r "$BASE/0" "$BASE/system" "$BASE/Allrun" "$BASE/Allclean" "$run/"
    find "$BASE/constant" -maxdepth 1 -type f -exec cp {} "$run/constant/" \;
    sed -i "s/^Uin .*/Uin             $U;      \/\/ inlet velocity [m\/s] (set by sweep.sh)/" "$run/0/U"
    grep -q "^Uin  *$U;" "$run/0/U" || { echo "Could not set Uin in $run/0/U"; exit 1; }

    echo "U = $U m/s: running in $run"
    t0=$(now)
    NO_POST=1 sh "$run/Allrun" > "$log" 2>&1
    rc=$?
    t1=$(now)
    awk -v a="$t0" -v b="$t1" 'BEGIN{printf "    elapsed %.1f s\n", b - a}'
    if [ $rc -ne 0 ] || ! grep -q "^End" "$run/log.buoyantSimpleFoam" 2> /dev/null
    then
        echo "    FAILED, see $log and the log.* files in $run"
        echo "    Last lines of $log:"
        tail -n 15 "$log"
        continue
    fi
    grep "SIMPLE solution converged" "$run/log.buoyantSimpleFoam" | sed 's/^/    /'
    echo "$want" > "$run/.inputs"
    dirs+=("$run")
done
t_end=$(now)
awk -v a="$t_all" -v b="$t_end" 'BEGIN{printf "All runs: %.1f s\n\n", b - a}'

[ ${#dirs[@]} -gt 0 ] || exit 1
rm -rf "$RUNS/results"      # so that no figure of an earlier call is left
python3 "$KIT/scripts/post.py" "${dirs[@]}" -o "$RUNS/results" || exit 1
echo
python3 "$KIT/scripts/hand_calc.py" --csv "$RUNS/results/summary.csv"
if [ $# -gt 0 ]
then
    echo
    echo "Note: runs/results/ now compares only U = $VELOCITIES m/s. To compare"
    echo "more velocities, list them all at once (finished runs are re-used):"
    echo "    bash scripts/sweep.sh 1 1.5 2 2.5 3"
fi
