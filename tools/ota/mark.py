"""The hash that says for which app an update can be: `ota_fingerprint` in bone/ota_run.blood. tools/names.py writes it into bone/parts.blood of the app
and, called by tools/ota_module.py, into that of the update.

An update relies on everything that is compiled: the framework (it speaks with its hosts), the parts that are built in, what the app asks of the phones in
its Info.plist, its own folders `ios` and `android`, and its add-ons. When one of them changes, the app needs a new version in the store. What the hash does not see: the app's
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
    keys = {k: v for k, v in info.items() if k.startswith("Bone") and not k.startswith(("BoneUpdate", "BoneStart", "BoneIcon", "BoneCollects", "BoneTracks", "BoneReasons"))}
    add("plist", json.dumps(keys, sort_keys=True, default=str))
    for folder in ("ios", "android"):
        for file in sorted(p for p in (source / folder).rglob("*") if p.is_file()) if (source / folder).is_dir() else []:
            h.update(file.relative_to(source).as_posix().encode() + b"\n" + file.read_bytes().replace(b"\r\n", b"\n"))
    # An add-on is compiled into the app, and an update can only ask it.
    if (source / "addons/lock.json").is_file():
        table = json.loads((source / "addons/lock.json").read_text("utf-8"))["addons"]
        add("addons", "\n".join(f"{name} {about['sha256']}" for name, about in sorted(table.items())))
    return re.sub(r"(.{8})(?=.)", r"\1-", h.hexdigest()[:40])
