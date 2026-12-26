#!/usr/bin/env bash
# Films examples/update as it brings itself up to date, on a simulator or an emulator that runs: tools/film-update.sh iphone|android
# One film, one installation: nobody to ask (update 0), an update is there (0, then 1), nobody to ask again (still 1). Then update 2, which
# breaks as soon as it draws: the app has to go on with 1 by itself, now and at the next starts.
# The key is made for this run only and thrown away.
set -euo pipefail
kind=$1
cd "$(dirname "$0")/.."
sim=${BONE_SIM:-booted}   # where several simulators run, the one to take
out=$PWD/build/film; mkdir -p "$out"
id=app.tuandev.boneupdate; port=8377
tmp=$(mktemp -d); mkdir -p "$tmp/keys" "$tmp/web"
server=""; trap '[ -z "$server" ] || kill $server 2> /dev/null || true; rm -rf "$tmp"' EXIT
openssl ecparam -name prime256v1 -genkey -noout | openssl pkcs8 -topk8 -nocrypt -out "$tmp/keys/private.pem"
export BONE_UPDATE_KEY; BONE_UPDATE_KEY=$(openssl ec -in "$tmp/keys/private.pem" -pubout -outform DER 2> /dev/null | base64 | tr -d '\n')
if [ "$kind" = iphone ]; then export BONE_UPDATE_LOCAL=http://localhost:$port; else export BONE_UPDATE_LOCAL=http://10.0.2.2:$port; fi

rm -rf build/update; cp -r examples/update build/update
sed -i.old -E 's#^( *)// film: #\1#' build/update/app.blood; rm build/update/app.blood.old
if [ "$kind" = iphone ]; then bash tools/iphone.sh sim build/update; else bash tools/android.sh build/update; fi
python3 tools/ota.py publish "$tmp/web" build/update --keys "$tmp/keys" --other-key --with look.blood=look-1.txt --note "High tide"
ls -l "$tmp/web"
python3 - <<'END'
code = open("examples/update/app.blood", encoding="utf-8").read()
head = "pub fn draw(s: State, mut v: bone.View<Msg>) {\n"
assert code.count(head) == 1
open("build/update/broken.txt", "w", encoding="utf-8").write(code.replace(head, head + "    let none: Vec<u32> = []\n    if none[s.asks.to_u64()] == 7 { return }\n"))
END

picture() { if [ "$kind" = iphone ]; then xcrun simctl io $sim screenshot "$out/update-$kind-$1.png"; else adb exec-out screencap -p > "$out/update-$kind-$1.png"; fi; }
start() { if [ "$kind" = iphone ]; then xcrun simctl launch $sim "$id"; else adb shell monkey -p "$id" -c android.intent.category.LAUNCHER 1 > /dev/null; fi; }
stop() { if [ "$kind" = iphone ]; then xcrun simctl terminate $sim "$id"; else adb shell am force-stop "$id"; fi; }
serve() { python3 tools/ota.py serve "$tmp/web" --port $port > "$tmp/server.txt" 2>&1 & server=$!; sleep 2; }

if [ "$kind" = iphone ]; then
  xcrun simctl install $sim build/sim/Update.app
  xcrun simctl io $sim recordVideo --codec h264 --force "$out/update-iphone.mp4" & film=$!
  sleep 4
else
  adb install -r build/android/Update.apk; adb logcat -c || true
  adb shell screenrecord --time-limit 120 /sdcard/film.mp4 & film=$!
  sleep 2
fi

start; sleep 2; picture 1-first; sleep 7; picture 2-first-open; stop
serve
start; sleep 2; picture 3-asking; sleep 4; picture 4-anew; sleep 9; picture 5-open; stop
kill $server; wait $server 2> /dev/null || true; server=""
start; sleep 2; picture 6-again; sleep 8; picture 7-again-open
stop
python3 tools/ota.py publish "$tmp/web" build/update --keys "$tmp/keys" --other-key --with app.blood=broken.txt --note "Breaks"
serve
start; sleep 14; picture 8-broken; stop
start; sleep 14; picture 9-broken-again; stop
start; sleep 9; picture 10-after
kill $server; wait $server 2> /dev/null || true; server=""
echo "what the server was asked:"; cat "$tmp/server.txt"

if [ "$kind" = iphone ]; then
  kill -INT $film; wait $film || true
  find "$(xcrun simctl get_app_container $sim "$id" data)" -ipath "*update*" -exec ls -ld {} + | cut -c1-240 || true
  xcrun simctl spawn $sim launchctl list | grep "$id" || { echo "the app is gone"; ls ~/Library/Logs/DiagnosticReports; exit 1; }
else
  wait $film || true; adb pull /sdcard/film.mp4 "$out/update-android.mp4"
  adb logcat -d | grep -E "AndroidRuntime|DEBUG  |System.err|blood|JNI" | tail -60 > "$out/update-android.txt" || true
  adb shell pidof "$id" || { echo "the app is gone"; cat "$out/update-android.txt"; exit 1; }
fi
ls -l "$out"
