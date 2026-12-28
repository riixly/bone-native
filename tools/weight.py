"""What `bone build` says at its end: how long its large steps took, how large the app is, and which parts of it are the largest.

    python tools/weight.py step "Blood"     notes in the file BONE_STEPS that this step begins now. The build scripts do that
    python tools/weight.py show FILE        only the sizes, of an .apk, an .aab or an .app"""
import os, pathlib, sys, time, zipfile

MOST = 6


def step(name):
    with open(os.environ["BONE_STEPS"], "a", encoding="utf-8") as file:
        file.write(f"{time.time()} {name}\n")


def size(n):
    return f"{n / 1_000_000:.2f} MB" if n >= 100_000 else f"{n / 1000:.1f} KB"


def times(lines, end):
    """Each step with its seconds. One that comes again, such as for a second processor, counts together."""
    begun = [(float(at), name) for at, _, name in (line.partition(" ") for line in lines if line.strip())]
    out = {}
    for (at, name), (after, _) in zip(begun, [*begun[1:], (end, "")]):
        out[name] = out.get(name, 0) + after - at
    return out


def parts(app):
    """The whole size, and that of each file inside. In an .apk or .aab as it is packed."""
    if app.is_dir():
        found = {file.relative_to(app).as_posix(): file.stat().st_size for file in app.rglob("*") if file.is_file() and not file.is_symlink()}
        return sum(found.values()), found
    with zipfile.ZipFile(app) as whole:
        return app.stat().st_size, {one.filename: one.compress_size for one in whole.infolist()}


def show(app, steps=(), end=0.0):
    lines = []
    if steps:
        spent = times(steps, end)
        lines += [f"{sum(spent.values()):7.1f} s  in all", *(f"{seconds:7.1f} s  {name}" for name, seconds in spent.items() if seconds >= 0.05), ""]
    whole, found = parts(app)
    lines.append(f"{size(whole):>10}  {app.name}" + ("" if app.is_dir() else ", as it is packed"))
    large = sorted(found.items(), key=lambda one: -one[1])
    lines += [f"{size(n):>10}  {name}" for name, n in large[:MOST]]
    if rest := large[MOST:]:
        lines.append(f"{size(sum(n for _, n in rest)):>10}  {len(rest)} smaller file" + ("s" if len(rest) > 1 else ""))
    return "\n".join(lines)


if __name__ == "__main__":
    if sys.argv[1] == "step":
        step(sys.argv[2])
    else:
        print(show(pathlib.Path(sys.argv[2])))
