#!/usr/bin/env bash
# How much slower an app runs as an update without a store than compiled: bench/pace/update.sh iphone|android [ROUNDS]
# One app (bench/pace/app), 30, 100 and 300 rows, 600 changes of a word and two colours. First the installed version, then the same code as
# update 1, which it has loaded from this computer. Needs a simulator or an emulator that runs; BONE_SIM names one of several.
set -euo pipefail
kind=$1; rounds=${2:-3}; sim=${BONE_SIM:-booted}; id=app.tuandev.bonepace; port=8378
cd "$(dirname "$0")/../.."
out=$PWD/build/pace-update; rm -rf "$out"; mkdir -p "$out"
tmp=$(mktemp -d); mkdir "$tmp/keys"; server=""
trap '[ -z "$server" ] || kill $server 2> /dev/null || true; rm -rf "$tmp"' EXIT
openssl ecparam -name prime256v1 -genkey -noout | openssl pkcs8 -topk8 -nocrypt -out "$tmp/keys/private.pem"
export BONE_UPDATE_KEY BONE_UPDATE_LOCAL
BONE_UPDATE_KEY=$(openssl ec -in "$tmp/keys/private.pem" -pubout -outform DER 2> /dev/null | base64 | tr -d '\n')
if [ "$kind" = iphone ]; then BONE_UPDATE_LOCAL=http://localhost:$port; else BONE_UPDATE_LOCAL=http://10.0.2.2:$port; fi

for rows in 30 100 300; do
  app=bench/pace/v; rm -rf "$app"; cp -r bench/pace/app "$app"
  python3 - "$app" "$rows" <<'P'
import pathlib, sys
app, rows = pathlib.Path(sys.argv[1]), sys.argv[2]
code = (app / "app.blood").read_text(encoding="utf-8")
for old, new in (
    ("rows: u64 = 100", f"rows: u64 = {rows}"),
    ("Msg { Mark, Tick, Begin, Step }", "Msg { Mark, Tick, Begin, Step, Told }"),
    ("        .Tick => { s.tick += 1 }\n", "        .Tick => { s.tick += 1 }\n        .Told => {}\n"),
    ("    if s.names.is_empty() { return }\n", "    v.updates(\"update\", bone.Updates { wait: 5.0 }) { move u => .Told }\n    if s.names.is_empty() { return }\n"),
    # Seen on the picture, and not behind the iPhone's camera: which version runs.
    ('v.text("more", "more",', 'v.text("more", if i == 1 { "update ${v.env.update}" } else { "more" },'),
):
    assert code.count(old) == 1, old
    code = code.replace(old, new)
(app / "app.blood").write_text(code, encoding="utf-8")
info = (app / "Info.plist").read_text(encoding="utf-8")
key = "<key>LSRequiresIPhoneOS</key>"
assert info.count(key) == 1
(app / "Info.plist").write_text(info.replace(key, "<key>BoneUpdateURL</key><string>https://example.com</string>\n<key>BoneUpdateKey</key><string></string>\n" + key), encoding="utf-8")
P
  if [ "$kind" = iphone ]; then bash tools/iphone.sh sim $app > "$out/build.txt" 2>&1 || { cat "$out/build.txt"; exit 1; }; cp -R build/sim/Pace.app "$out/$rows.app"
  else bash tools/android.sh $app > "$out/build.txt" 2>&1 || { cat "$out/build.txt"; exit 1; }; cp build/android/V.apk "$out/$rows.apk"; fi
  mkdir "$tmp/web$rows"; python3 tools/ota.py publish "$tmp/web$rows" $app --keys "$tmp/keys" --other-key
  gzip -9 -c "$tmp/web$rows/update-1.wasm" | wc -c | sed 's/^ */packed bytes: /'
  rm -rf "$app"
done

seconds() { python3 -c 'import sys; print(sum(float(x) * 60 ** i for i, x in enumerate(reversed(sys.argv[1].split(":")))))' "$1"; }
spent() {  # of the app alone, in ms
  if [ "$kind" = iphone ]; then python3 -c "print($(seconds "$(ps -o time= -p "$pid" | tr -d ' ')") * 1000)"
  else adb shell "cat /proc/$pid/stat" | awk '{print ($14 + $15) * 10}'; fi
}
start() {
  if [ "$kind" = iphone ]; then pid=$(xcrun simctl launch "$sim" $id | awk '{print $2}')
  else adb shell monkey -p $id -c android.intent.category.LAUNCHER 1 > /dev/null; sleep 1; pid=$(adb shell pidof $id | tr -d '\r'); fi
}
stop() { if [ "$kind" = iphone ]; then xcrun simctl terminate "$sim" $id; else adb shell am force-stop $id; fi; sleep 1; }
measure() {  # NAME: 600 changes after eight quiet seconds
  start; sleep 5; a=$(spent); sleep "$([ "$kind" = iphone ] && echo 27 || echo 40)"; b=$(spent)
  if [ "$kind" = iphone ]; then xcrun simctl io "$sim" screenshot "$out/$1.png" > /dev/null 2>&1; else adb exec-out screencap -p > "$out/$1.png"; fi
  echo "${1%-*}|${1#*-}|$(python3 -c "print(round(($b - $a) / 600, 3))")" | tee -a "$out/results.txt"
}

for round in $(seq "$rounds"); do
  for rows in 30 100 300; do
    if [ "$kind" = iphone ]; then xcrun simctl uninstall "$sim" $id 2> /dev/null || true; xcrun simctl install "$sim" "$out/$rows.app"
    else adb uninstall $id > /dev/null 2>&1 || true; adb install "$out/$rows.apk" > /dev/null; fi
    measure "compiled-$rows"; stop
    python3 tools/ota.py serve "$tmp/web$rows" --port $port > "$tmp/server.txt" 2>&1 & server=$!; sleep 2
    start; for _ in $(seq 20); do sleep 1; ! grep -q "GET /update-1.wasm" "$tmp/server.txt" || break; done; sleep 3; stop
    grep -q "GET /update-1.wasm" "$tmp/server.txt" || { echo "the app never asked for the update:"; cat "$tmp/server.txt"; exit 1; }
    kill $server; wait $server 2> /dev/null || true; server=""
    measure "update-$rows"; stop
  done
done

python3 - "$out/results.txt" <<'P'
import collections, statistics, sys
found = collections.defaultdict(list)
for line in open(sys.argv[1]):
    how, rows, ms = line.split("|")
    found[rows, how].append(float(ms))
show = lambda v: f"{statistics.median(v):.2f} ({min(v):.2f} to {max(v):.2f})"
print("\n| Rows | compiled, ms per change | as an update | times |\n|---|---|---|---|")
for rows in dict.fromkeys(r for r, _ in found):
    a, b = found[rows, "compiled"], found[rows, "update"]
    print(f"| {rows} | {show(a)} | {show(b)} | {statistics.median(b) / max(statistics.median(a), 0.001):.1f} |")
P
