"""Tries on this computer whether apps behave as an update exactly as they do compiled: python3 tools/ota/try.py examples/hello examples/reach
Both get the same taps, texts, timers, frames and drags, and every order for the phone and every tree must be the same. See bench/ota/main.blood.

    python3 tools/ota/try.py --pace        how long one update takes, for bench/pace/app with 30, 100 and 300 rows, and how large the module is"""
import gzip, os, pathlib, re, shutil, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent.parent
work = root / "build/ota"


def blood(tree, *words):
    line = ["blood"]
    if os.name == "nt" and (root / "b.ps1").is_file():
        shutil.copy(root / "b.ps1", tree)
        line = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(tree / "b.ps1")]
    done = subprocess.run([*line, *words], cwd=tree, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    return done


def must(done):
    if done.returncode:
        sys.exit(f"{done.args} failed:\n{done.stdout[-6000:]}")


def link(tree, *words):
    """Builds the trial. Blood may leave a function in that only a phone has. Nobody calls it here, so it gets a stand-in that ends the program."""
    phone = set(re.findall(r'^ +"(\w+)"$', (tree / "bone/package.blood").read_text("utf-8"), re.M))
    package, names = tree / "bench/ota/package.blood", set()
    while True:
        done = blood(tree, *words)
        more = {n for n in re.findall(r"undefined (?:symbol|reference)[^\w]+(\w+)", done.stdout) if n in phone and not n.startswith("bone_")} - names
        if not done.returncode or not more:
            return must(done)
        names |= more
        (tree / "bench/ota/none.c").write_bytes(("#include <stdlib.h>\n" + "".join(f"void {n}(void) {{ abort(); }}\n" for n in sorted(names))).encode())
        package.write_bytes(re.sub(r"ffi: Ffi \{.*\}\n\}", 'ffi: Ffi { common: Link { c_sources: ["none.c"] } }\n}', package.read_text("utf-8")).encode())
        must(blood(tree, "pkg", "lock"))


def attempt(app, name, *how):
    wasm = work / f"{name}.wasm"
    subprocess.run([sys.executable, root / "tools/ota_module.py", "--any", app, "-o", wasm], check=True, stdout=subprocess.DEVNULL)
    size, small = wasm.stat().st_size, len(gzip.compress(wasm.read_bytes(), 9))
    print(f"--- {name}: module {size} bytes, gzip {small}", flush=True)
    tree = work / "try"
    shutil.rmtree(tree, ignore_errors=True)
    skip = shutil.ignore_patterns(".*", "build", "__pycache__")
    for folder in ("bone", "tools", "bench/ota"):
        shutil.copytree(root / folder, tree / folder, ignore=skip)
    # With everything beside the app that it names.
    shutil.copytree(root / "examples", tree / "examples", ignore=skip)
    shutil.copytree(app, tree / "app", ignore=skip)
    package = tree / "app/package.blood"
    package.write_bytes(re.sub(r'(name: "bone", source: \.Path \{ path: ")[^"]*', r"\1../bone", package.read_text("utf-8")).encode())
    for door in ("entry", "droid"):
        (tree / door).mkdir()
    subprocess.run([sys.executable, tree / "tools/names.py", tree / "app"], check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, BONE_OTA_ENGINE="1"))
    (tree / "workspace.blood").write_bytes(b'Workspace { members: ["bone", "app", "bench/ota"] }\n')
    exe = tree / ("try.exe" if os.name == "nt" else "try")
    must(blood(tree, "pkg", "lock"))
    link(tree, "build", "bench/ota", "--release", f"--opt={os.environ.get('BONE_OPT', 'z')}", "-o", exe.name)
    return subprocess.run([exe, wasm, *how]).returncode


def main():
    bad = []
    if sys.argv[1:2] == ["--pace"]:
        for rows in map(int, sys.argv[2:] or (30, 100, 300)):
            app = work / "pace-app"
            shutil.rmtree(app, ignore_errors=True)
            shutil.copytree(root / "bench/pace/app", app)
            text = (app / "app.blood").read_text("utf-8")
            (app / "app.blood").write_bytes(text.replace("rows: u64 = 100", f"rows: u64 = {rows}").encode())
            package = app / "package.blood"
            package.write_bytes(re.sub(r'(name: "bone", source: \.Path \{ path: ")[^"]*', r"\1../../../bone", package.read_text("utf-8")).encode())
            attempt(app, f"pace-{rows}", "pace")
        return
    for app in map(pathlib.Path, sys.argv[1:]):
        name = app.resolve().name if app.resolve().name != "app" else app.resolve().parent.name
        if attempt(app.resolve(), name):
            bad.append(name)
    if bad:
        sys.exit("NOT THE SAME: " + " ".join(bad))


main()
