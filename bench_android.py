"""Memory, start and films of the same screen in five apps, in turns: bench_android.py WORK"""
import os, pathlib, re, statistics, subprocess, sys, time

work = pathlib.Path(sys.argv[1])
out = work / "out"
out.mkdir(exist_ok=True)
APPS = {"bone-old": "app.tuandev.bonerainold", "bone": "app.tuandev.bonerain", "react-native": "com.rnsame", "flutter": "app.tuandev.flsame", "kotlin": "app.tuandev.ktrain"}


def adb(*w, wait=120):
    return subprocess.run(["adb", *w], capture_output=True, text=True, errors="replace", timeout=wait).stdout.replace("\r", "")


def sh(w, wait=120):
    return adb("shell", w, wait=wait)


def shot(name):
    (out / name).write_bytes(subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout)


page = {}
for a, id_ in APPS.items():
    # The real package of React Native does not start on an emulator with an x86 processor: see bench/android.sh.
    file = "react-native-unpacked" if a == "react-native" else a
    print(a, adb("install", "-r", "--abi", "arm64-v8a", str(work / "apk" / f"{file}.apk"), wait=300).strip().split("\n")[-1])
    page[a] = sh(f"cmd package resolve-activity --brief -c android.intent.category.LAUNCHER {id_}").strip().split("\n")[-1]
    print(a, page[a])
    assert "/" in page[a], a
print("device", sh("getprop ro.build.fingerprint").strip(), sh("nproc").strip(), "cores")
start, mem = {a: [] for a in APPS}, {a: [] for a in APPS}
order = list(APPS)
# Round 0 only fills the caches. Each round begins with another app.
for r in range(0, 16):
    for a in order:
        sh(f"am force-stop {APPS[a]}")
        time.sleep(2)
        said = sh(f"am start -W -n '{page[a]}'")
        t, state = re.search(r"TotalTime: (\d+)", said), re.search(r"LaunchState: (\w+)", said)
        m = None
        if r <= 7:
            time.sleep(10)
            found = re.search(r"TOTAL PSS:\s+(\d+)", sh(f"dumpsys meminfo {APPS[a]}"))
            m = int(found[1]) if found else None
        else:
            time.sleep(2)
        if r == 0:
            shot(f"still-{a}.png")
        alive = bool(sh(f"pidof {APPS[a]}").strip())
        print("run", r, a, "start", t and t[1], state and state[1], "pss", m, "alive", alive, "load", os.getloadavg()[0], flush=True)
        if r and alive and t and "Status: ok" in said and state and state[1] == "COLD":
            start[a].append(int(t[1]))
        if r and alive and m:
            mem[a].append(m)
        sh(f"am force-stop {APPS[a]}")
    order = order[1:] + order[:1]


def show(v):
    return f"{statistics.median(v) / 1000:.2f} ({min(v) / 1000:.2f} to {max(v) / 1000:.2f}, n={len(v)})" if v else "none"


for a in APPS:
    print("RESULT", a, "memory MB", show(mem[a]), "| cold start s", show(start[a]), flush=True)
# From the home screen each app is opened and used.
for a in APPS:
    sh(f"am force-stop {APPS[a]}; input keyevent HOME")
    time.sleep(3)
    film = subprocess.Popen(["adb", "shell", "screenrecord --bit-rate 16000000 --time-limit 16 /sdcard/f.mp4"])
    time.sleep(2)
    sh(f"am start -n '{page[a]}'")
    time.sleep(5)
    sh("input tap 540 1250")
    time.sleep(2)
    # Each app has its slider a little higher or lower.
    y = {"react-native": 2001, "flutter": 1986, "kotlin": 2001}.get(a, 2055)
    sh(f"input swipe 497 {y} 860 {y} 1500")
    film.wait(60)
    adb("pull", "/sdcard/f.mp4", str(out / f"film-{a}.mp4"))
    shot(f"used-{a}.png")
    sh(f"am force-stop {APPS[a]}")
