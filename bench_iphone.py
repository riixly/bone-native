"""Sizes of the iPhone builds, and memory, start and films in a simulator, in turns: bench_iphone.py WORK"""
import json, os, pathlib, re, shutil, statistics, subprocess, sys, tempfile, time

work = pathlib.Path(sys.argv[1])
out = work / "out"
out.mkdir(exist_ok=True)


def run(*w, wait=300):
    return subprocess.run([str(x) for x in w], capture_output=True, text=True, errors="replace", timeout=wait).stdout


def sim(*w, wait=300):
    return run("xcrun", "simctl", *w, wait=wait)


for app in sorted((work / "phone").glob("*.app")):
    t = pathlib.Path(tempfile.mkdtemp())
    shutil.copytree(app, t / "Payload" / app.name, symlinks=True)
    files = [f for f in t.rglob("*") if f.is_file() and not f.is_symlink()]
    # A store build has no debug names left in it, a plain Xcode build does.
    for f in files:
        if "Mach-O" in run("file", "-b", f):
            run("strip", "-rSTx", f)
    subprocess.run("zip -qr9 a.ipa Payload", shell=True, cwd=t)
    print("RESULT size", app.stem, sum(f.stat().st_size for f in files), "zipped", (t / "a.ipa").stat().st_size, flush=True)

phone = sim("create", "bench", "iPhone 17").strip()
sim("boot", phone)
sim("bootstatus", phone, "-b", wait=900)
time.sleep(90)
apps = {}
for app in sorted((work / "sim").glob("*.app")):
    apps[app.stem] = run("plutil", "-extract", "CFBundleIdentifier", "raw", app / "Info.plist").strip()
    sim("install", phone, app)
print(apps, run("sw_vers", "-productVersion").strip(), sim("list", "runtimes"))
mem, order = {a: [] for a in apps}, list(apps)
for r in range(0, 8):
    for a in order:
        said = sim("launch", phone, apps[a]).split()
        time.sleep(9)
        got = re.search(r"Footprint: ([\d.]+) ([KMG])B", run("footprint", "-p", said[-1])) if said else None
        mb = float(got[1]) * {"K": 1 / 1024, "M": 1, "G": 1024}[got[2]] if got else None
        print("run", r, a, "MB", mb, "load", os.getloadavg()[0], flush=True)
        if r and mb:
            mem[a].append(mb)
        if r == 0:
            sim("io", phone, "screenshot", out / f"still-{a}.png")
        sim("terminate", phone, apps[a])
        time.sleep(1)
    order = order[1:] + order[:1]

# iOS itself logs how long a start took. Its log names no app, so it is read after each single start.
start, order = {a: [] for a in apps}, list(apps)
for r in range(0, 11):
    for a in order:
        began = time.strftime("%Y-%m-%d %H:%M:%S")
        time.sleep(1)
        sim("launch", phone, apps[a])
        time.sleep(5)
        sim("terminate", phone, apps[a])
        time.sleep(1)
        log = sim("spawn", phone, "log", "show", "--start", began, "--signpost", "--style", "ndjson", "--predicate", 'subsystem == "com.apple.app_launch_measurement"')
        if r == 0:
            (out / f"log-{a}.txt").write_text(log)
        ev = []
        for line in log.splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("signpostName") and d.get("machTimestamp"):
                ev.append((d["signpostName"], d.get("signpostType"), d["machTimestamp"]))
        b = [x[2] for x in ev if x[1] == "begin"]
        e = [x[2] for x in ev if "FirstFrame" in x[0] and x[1] in ("end", "event")]
        # A tick of an Apple processor is 125/3 ns.
        ms = (max(e) - min(b)) * 125 / 3 / 1e6 if b and e else None
        print("start", r, a, ms, sorted({f"{x[0]}:{x[1]}" for x in ev}), "load", os.getloadavg()[0], flush=True)
        if r and ms:
            start[a].append(ms)
    order = order[1:] + order[:1]


def show(v, d):
    return f"{statistics.median(v):.{d}f} ({min(v):.{d}f} to {max(v):.{d}f}, n={len(v)})" if v else "none"


for a in apps:
    print("RESULT", a, "memory MB", show(mem[a], 1), "| start ms", show(start[a], 0), flush=True)
for a in apps:
    film = subprocess.Popen(["xcrun", "simctl", "io", phone, "recordVideo", "--codec", "h264", "--force", str(out / f"film-{a}.mp4")])
    time.sleep(4)
    sim("launch", phone, apps[a])
    time.sleep(6)
    film.send_signal(2)
    film.wait(60)
    sim("terminate", phone, apps[a])
