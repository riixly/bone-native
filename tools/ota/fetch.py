"""Fetches wasm3, the interpreter for updates (MIT license, github.com/wasm3/wasm3), into bone/ota/wasm3: python3 tools/ota/fetch.py
One fixed commit, and a checksum over the files themselves, because GitHub may pack the same files in another way tomorrow."""
import hashlib, io, pathlib, re, sys, tarfile, time, urllib.request

COMMIT = "ae46669c1ef5999c5838d03172cf34c4d25fd1cc"
SHA256 = "8705d42c6a1aaac20c8d2d9c223b0a4daa84014450896abde764005d8ad35134"
root = pathlib.Path(__file__).resolve().parent.parent.parent
out = root / "bone/ota/wasm3"


def checksum(files):
    h = hashlib.sha256()
    for name in sorted(files):
        h.update(f"{name} {len(files[name])}\n".encode() + files[name])
    return h.hexdigest()


def have():
    return {p.name: p.read_bytes() for p in out.glob("*") if p.is_file()} if out.is_dir() else {}


def main():
    if checksum(have()) == SHA256:
        return
    url = f"https://codeload.github.com/wasm3/wasm3/tar.gz/{COMMIT}"
    for turn in range(4):
        try:
            data = urllib.request.urlopen(url, timeout=60).read()
            break
        except OSError as e:
            if turn == 3:
                sys.exit(f"cannot fetch {url}: {e}")
            time.sleep(3 * (turn + 1))
    files = {}
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for m in tar:
            # Only the license and the core. What gives a module files, clocks or the like stays away.
            found = re.fullmatch(r"[^/]+/(?:source/(\w+\.[ch])|(LICENSE))", m.name)
            if m.isfile() and found and not (found[1] or "").startswith(("m3_api_", "m3_wasi", "m3_snapshot.c", "m3_xxh64")):
                files[found[1] or found[2]] = tar.extractfile(m).read()
    got = checksum(files)
    if got != SHA256:
        sys.exit(f"wasm3 {COMMIT} has the checksum {got}, not {SHA256}. Nothing was written.")
    out.mkdir(parents=True, exist_ok=True)
    for p in out.glob("*"):
        p.unlink()
    for name, text in files.items():
        (out / name).write_bytes(text)


main()
