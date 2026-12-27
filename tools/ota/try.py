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
    whole = package.read_text("utf-8")
    while True:
        done = blood(tree, *words)
        more = {n for n in re.findall(r"undefined (?:symbol|reference)[^\w]+(\w+)", done.stdout) if n in phone and not n.startswith("bone_")} - names
        if not done.returncode or not more:
            return must(done)
        names |= more
        (tree / "bench/ota/none.c").write_bytes(("#include <stdlib.h>\n" + "".join(f"void {n}(void) {{ abort(); }}\n" for n in sorted(names))).encode())
        package.write_bytes(whole.replace("ffi: Ffi {}", 'ffi: Ffi { common: Link { c_sources: ["none.c"] } }').encode())
        must(blood(tree, "pkg", "lock"))


def bad_modules():
    """Modules that mean harm, or that are broken: each has what an update must have, and does one thing wrong."""
    def many(items):
        return bytes([len(items)]) + b"".join(items)

    def part(kind, body):
        out, n = b"", len(body)
        while n > 127:
            out, n = out + bytes([n & 127 | 128]), n >> 7
        return bytes([kind]) + out + bytes([n]) + body

    def module(call, pages=1, wants=False):
        kinds = many([b"\x60\x02\x7f\x7f\x01\x7f", b"\x60\x02\x7f\x7f\x00", b"\x60\x00\x01\x7e", b"\x60\x03\x7e\x7f\x7f\x01\x7f", b"\x60\x03\x7e\x7f\x7f\x00"])
        first = 1 if wants else 0
        names = ["blood_alloc", "blood_free", "bone_ota_open", "bone_ota_call", "bone_ota_take"]
        code = [b"\x41\x80\x08\x0b", b"\x0b", b"\x42\x01\x0b", call + b"\x0b", b"\x0b"]
        return (b"\0asm\1\0\0\0" + part(1, kinds) + (part(2, many([b"\x03env\x04exit\x00\x01"])) if wants else b"") + part(3, bytes([5, 0, 1, 2, 3, 4]))
                + part(5, bytes([1, 0]) + (bytes([pages]) if pages < 128 else bytes([pages & 127 | 128, pages >> 7 & 127 | 128, pages >> 14])))
                + part(7, many([bytes([len(n)]) + n.encode() + b"\0" + bytes([i + first]) for i, n in enumerate(names)]))
                + part(10, many([part(0, b"\0" + c)[1:] for c in code])))

    return {
        "deep": module(b"\x20\x00\x20\x01\x20\x02\x10\x03"),          # calls itself
        "endless": module(b"\x03\x40\x0c\x00\x0b\x41\x01"),               # a loop without end
        "stops": module(b"\x00"),                                          # unreachable
        "outside": module(b"\x41\x7f\x28\x02\x00"),                      # reads the last address of all
        "long": module(b"\x41\x7f"),                                      # says that its answer has 4 thousand million words
        "empty": module(b"\x41\x00"),
        "nonsense": module(b"\x41\x04"),                                  # four words, but they are nothing
        "grows": module(b"\x41\x80\x80\x03\x40\x00"),                    # wants 3 GB
        "large": module(b"\x41\x01", pages=40000),
        "wants": module(b"\x41\x01", wants=True),
        "form": module(b"\x41\x01")[:60],
        "text": b"<html>404</html>",
        "none": b"",
    }


def attempt(app, name, *how):
    wasm = work / f"{name}.wasm"
    subprocess.run([sys.executable, root / "tools/ota_module.py", "--any", app, "-o", wasm], check=True, stdout=subprocess.DEVNULL)
    size, small = wasm.stat().st_size, len(gzip.compress(wasm.read_bytes(), 9))
    print(f"--- {name}: module {size} bytes, gzip {small}", flush=True)
    subprocess.run([sys.executable, root / "tools/ota/fetch.py"], check=True)
    tree = work / "try"
    shutil.rmtree(tree, ignore_errors=True)
    skip = shutil.ignore_patterns(".*", "build", "__pycache__")
    for folder in ("bone", "ota", "tools", "bench/ota"):
        shutil.copytree(root / folder, tree / folder, ignore=skip)
    # With everything beside the app that it names.
    shutil.copytree(root / "examples", tree / "examples", ignore=skip)
    shutil.copytree(app, tree / "app", ignore=skip)
    package = tree / "app/package.blood"
    package.write_bytes(re.sub(r'(name: "bone", source: \.Path \{ path: ")[^"]*', r"\1../bone", package.read_text("utf-8")).encode())
    for door in ("entry", "droid"):
        (tree / door).mkdir()
    subprocess.run([sys.executable, tree / "tools/names.py", tree / "app"], check=True, stdout=subprocess.DEVNULL)
    (tree / "workspace.blood").write_bytes(b'Workspace { members: ["bone", "ota", "app", "bench/ota"] }\n')
    exe = tree / ("try.exe" if os.name == "nt" else "try")
    must(blood(tree, "pkg", "lock"))
    link(tree, "build", "bench/ota", "--release", f"--opt={os.environ.get('BONE_OPT', 'z')}", "-o", exe.name)
    if not how:
        bad = work / "bad"
        shutil.rmtree(bad, ignore_errors=True)
        bad.mkdir()
        for name, data in bad_modules().items():
            (bad / f"{name}.wasm").write_bytes(data)
        done = subprocess.run([exe, "bad", *sorted(bad.glob("*.wasm")), bad / "missing.wasm"])
        if done.returncode:
            return done.returncode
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
