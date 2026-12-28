#!/bin/sh
# Check every course that can check itself. Needs Python 3.12+ and NumPy, and takes some minutes.
#
#   scripts/check_courses.sh            all of them
#   scripts/check_courses.sh tcp-ip     only courses whose name contains this
#
# validate_course.py   worlds made at random, true examples, pages that match lessons.json
# critic.py            every stage catches its planted bugs and accepts other correct code
cd "$(dirname "$0")/.." || exit 1
logs=$(mktemp -d)
trap 'rm -rf "$logs"' EXIT
export logs
{
    for f in *"$1"*/validate_course.py; do
        [ -f "$f" ] && echo "validate ${f%/*} python3 $f"
    done
    for f in *"$1"*/_build/mutations.py; do
        c=${f%/_build/*}
        [ -f "$c/lessons.json" ] && echo "critic $c python3 .claude/skills/stage-critic/scripts/critic.py $c"
    done
} >"$logs/jobs"
[ -s "$logs/jobs" ] || { echo "no course matches '$1'"; exit 1; }
xargs -P "${JOBS:-3}" -L 1 sh -c '
    kind=$0 course=$1; shift
    if "$@" >"$logs/$kind-$course" 2>&1; then echo "ok    $kind $course"
    else echo "FAIL  $kind $course"; grep -v "^NOTE" "$logs/$kind-$course" | tail -15; exit 1; fi' <"$logs/jobs"
