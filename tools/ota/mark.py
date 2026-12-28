"""The hash that says for which app an update can be: `ota_fingerprint` in bone/ota_run.blood. tools/names.py writes it into bone/parts.blood of the app
and, called by tools/ota_module.py, into that of the update.

An update relies on everything that is compiled: the framework (it speaks with its hosts), the parts that are built in, what the app asks of the phones in
its Info.plist, and its own `ios/` folder. When one of them changes, the app needs a new version in the store. What the hash does not see: the app's
`Sound`, which always stays the compiled one, and its assets."""
import hashlib, json, re


def plain(text):
    """Without comments, empty lines and the ends of lines, which mean nothing."""
    lines = (line.strip() for line in text.replace("\r\n", "\n").split("\n"))
    return "\n".join(line for line in lines if line and not line.startswith("//"))


def mark(root, source, has, info):
    h = hashlib.sha256()

    def add(name, text):
        data = text.encode()
        h.update(f"{name} {len(data)}\n".encode() + data)

    for file in sorted((root / "bone").glob("*.blood")):
        # parts.blood has addresses and keys in it; what counts of it is in `has`. An update tests nothing, and may bring other words. The others are written from these.
        if file.name in ("parts.blood", "package.blood", "wordbook.blood") or file.name.endswith("_tests.blood"):
            continue
        add(file.name, plain(file.read_text("utf-8")))
    add("parts", "\n".join(sorted(has)))
    keys = {k: v for k, v in info.items() if k.startswith("Bone") and not k.startswith(("BoneUpdate", "BoneStart", "BoneIcon"))}
    add("plist", json.dumps(keys, sort_keys=True, default=str))
    if (source / "ios").is_dir():
        for file in sorted(p for p in (source / "ios").rglob("*") if p.is_file()):
            h.update(file.relative_to(source).as_posix().encode() + b"\n" + file.read_bytes().replace(b"\r\n", b"\n"))
    return re.sub(r"(.{8})(?=.)", r"\1-", h.hexdigest()[:40])
