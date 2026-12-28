#!/bin/bash
# SPDX-FileCopyrightText: 2026 Andrii Co.
# SPDX-License-Identifier: Apache-2.0
#
# check.sh [CRATE..]: checks the proofs of the example crates in this folder (all of them, if none is named) with the
# toolchain of a segments.rs release, in its Docker image and without Bazel.
#
# It runs the compiler's own steps on each crate: interface, contracts, bodies, theorem. That says whether the
# proofs check. It is a trial and gives no verdict: a verdict comes only from `bazel build` in a Rattle project, where
# the same crates build with the BUILD.bazel beside them. It works for crates that depend on the standard library
# alone, and it reads where the image keeps the proved library, so it is tied to the image named below.
set -u
IMAGE=${RATTLE_IMAGE:-dist.segments.rs/rattle:2026.12.25}
here=$(cd "$(dirname "$0")" && pwd)

if [ ! -x /opt/rattle/src/rattle/build/rattle ]; then
    command -v docker >/dev/null 2>&1 || { echo "check.sh: needs Docker, or to run inside the Rattle image" >&2; exit 2; }
    exec docker run --rm --platform linux/amd64 -v "$here:$here:ro" -w "$here" "$IMAGE" bash "$here/check.sh" "$@"
fi

R=/opt/rattle/src/rattle
B=/var/cache/rattle/out/execroot/_main/bazel-out/k8-fastbuild/bin/external/rattle+
TABLE=/var/cache/rattle/out/execroot/_main/external/rattle++call_table+call_table/src
LIBRARY="core os access global alloc heap std"
[ -e "$B/bazel/checked_logic" ] || { echo "check.sh: this image has no proved library at $B" >&2; exit 2; }

# The libraries of the logic, in the order of the toolchain's own list.
logic=()
while IFS=' ' read -r label name; do
    folder=${label#//}; target=${folder#*:}; folder=${folder%%:*}
    case $name in RattleLinuxHost) continue ;; esac
    if [ "$name" = RattleCallTable ]; then src=$TABLE
    elif [ "$folder" = antt ]; then
        case $target in
            std) src=$R/antt/lib/src ;; native) src=$R/antt/lib/native/src ;; text) src=$R/antt/lib/native-text/src ;;
            reals) src=$R/antt/lib/reals/src ;; collections) src=$R/antt/port/collections/src ;;
            seplogic) src=$R/antt/port/seplogic/src ;; *) echo "check.sh: unknown AnTT library $target" >&2; exit 2 ;;
        esac
    else src=$R/$folder/src
    fi
    logic+=(--logic "$name=$src")
done < <(sed -n 's|^ *"\(//[^"]*\)": "\([A-Za-z0-9_]*\)".*|\1 \2|p' "$R/bazel/BUILD.bazel")

below() { for c in $LIBRARY; do printf '%s\n%s\n' "$1" "$B/library/$c/$c.$2"; done; }
mapfile -t interfaces < <(below --interface rti)
mapfile -t layouts < <(below --codegen-interface rtc)
mapfile -t contracts < <(below --contracts contracts)
proving=(--threads 2 --untracked --checked-logic "$B/bazel/checked_logic" --logic-hashes "$B/bazel/logic.hashes"
    "${logic[@]}" "${contracts[@]}")

antt_files() { # OPTION FOLDER: the option and NAME=PATH for each .antt file below FOLDER
    [ -d "$2" ] || return 0
    (cd "$2" && find . -name '*.antt' | sed 's|^\./||' | sort) | while read -r f; do printf '%s\n%s\n' "$1" "$f=$2/$f"; done
}

failed=0
[ $# -gt 0 ] || set -- $(cd "$here" && for d in */; do [ -f "$d/src/lib.rt" ] && echo "${d%/}"; done)
for name in "$@"; do
    crate=$here/$name; root=$crate/src/lib.rt; work=$(mktemp -d)
    [ -f "$root" ] || { echo "$name: no src/lib.rt" >&2; failed=1; continue; }
    mapfile -t specs < <(antt_files --antt "$crate/specs")
    mapfile -t proofs < <(antt_files --antt "$crate/proofs")
    # A crate whose constants are computed from library types says `const_eval = True`, and every step then takes the
    # library's layouts, as the Bazel rule gives them.
    computed=()
    grep -q 'const_eval = True' "$crate/BUILD.bazel" 2>/dev/null && computed=("${layouts[@]}")
    step() { # LABEL then the compiler's words
        local label=$1 out rc; shift
        out=$(cd "$work" && "$R/build/rattle" "$@" 2>&1); rc=$?
        [ $rc -eq 0 ] || { echo "$name: $label failed"; printf '%s\n' "$out" | head -c 8000; return 1; }
    }
    if step interface interface --crate-name "$name" --output "$name.rti" "${interfaces[@]}" \
            --codegen-output "$name.rtc" "${layouts[@]}" "$root" &&
        step contracts contracts --crate-name "$name" --output "$name.contracts" "${interfaces[@]}" "${proving[@]}" \
            "${computed[@]}" --library-crates "${LIBRARY// /,}" "${specs[@]}" "$root" &&
        step bodies bodies --crate-name "$name" --output "$name.rtb" "${interfaces[@]}" \
            --export-output "$name.rtg" "${layouts[@]}" "$root" &&
        step theorem theorem --crate-name "$name" --output "$name.theorem" "${interfaces[@]}" "${proving[@]}" \
            "${computed[@]}" --contracts "$name.contracts" "${proofs[@]}" "$root"; then
        echo "$name: its proofs check"
    else
        failed=1
    fi
    rm -rf "$work"
done
exit $failed
