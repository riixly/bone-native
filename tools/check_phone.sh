#!/usr/bin/env bash
# The app that checks itself, on a simulator or an emulator that runs: tools/check_phone.sh ios|android
# It builds examples/check with all kits, starts it, films it, and prints the lines that are not `ok`. What it found stays in build/check/ios or build/check/android, and
# nothing else: the app, its settings on the phone and what tools/names.py wrote are taken away again. See examples/check/README.md.
#   BONE_CHECK_ONLY=build   only builds
set -uo pipefail
kind=${1:-}
case "$kind" in ios|android) ;; *) echo "tools/check_phone.sh ios|android" >&2; exit 2;; esac
cd "$(dirname "$0")/.."
python=$(command -v python3 || command -v python)
out=build/check/$kind; work=build/checking; app=$work/check
mkdir -p "$out"
clean() {
  rm -rf "$work" build/app build/addons build/sim/Check.app build/sim/Check.app.dSYM build/android/Check build/android/Check.apk
  "$python" tools/names.py > /dev/null; blood pkg lock > /dev/null 2>&1
}
trap clean EXIT

# $1: which kits. The app has a file for those of Blood alone, and one for those that need Swift or a library of Google.
build() {
  rm -rf "$work"; mkdir -p "$work"; cp -r examples/check "$app"
  # It lies one folder deeper than examples/check.
  sed -i.old 's#"\.\./\.\./bone"#"../../../bone"#' "$app/package.blood"; rm "$app/package.blood.old"
  local kits=""
  if [ "$1" != none ]; then kits="contacts calendar motion speech bluetooth nfc away health"; cp "$app/kits_plain.txt" "$app/kits_plain.blood"; fi
  if [ "$1" = all ]; then kits="$kits widgets siri genuine"; cp "$app/kits_native.txt" "$app/kits_native.blood"; fi
  for kit in $kits; do "$python" tools/bone.py add "kits/$kit" "$app" --yes || return 1; done
  if [ "$1" = all ]; then "$python" tools/bone.py add examples/addons/addons/counter "$app" --yes || return 1; fi
  # The address of the local server has no https, which both phones want to know. The server is examples/check/server.py.
  export BONE_UPDATE_LOCAL=http://localhost:8399
  if [ "$kind" = ios ]; then bash tools/iphone.sh sim "$app"; else bash tools/android.sh "$app"; fi
}

# A machine with a phone costs money. So when a kit does not build, the rest is tried all the same.
built=
for with in all plain none; do
  if build $with > "$out.build-$with.txt" 2>&1; then built=$with; break; fi
  echo "wrong the build with the kits \"$with\": see $out.build-$with.txt"
  tail -15 "$out.build-$with.txt"
done
[ -n "$built" ] || exit 1
[ "${BONE_CHECK_ONLY:-}" != build ] || exit 0
if [ "$kind" = ios ]; then what=build/sim/Check.app; else what=build/android/Check.apk; fi
"$python" tools/check_watch.py "$kind" "$what" "$out"; how=$?
if [ "$built" = all ]; then exit $how; fi
exit 1
