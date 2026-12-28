"""The file that Google Play wants, an .aab. tools/android.sh calls this for `bone build android --bundle`:

    python tools/bundle.py ready                        stops when the key or a tool is missing, before anything takes long
    python tools/bundle.py make RAW FOLDER OUT.aab      RAW is what `aapt2 link --proto-format` wrote, FOLDER has the code and the libraries
    python tools/bundle.py add FOLDER RAW               for an .apk: puts the code and the libraries into RAW, unpacked. The same as `zip -q0r`

Google's bundletool puts the bundle together. It is fetched once, in the one version below, and a file with another checksum is refused.
BONE_KEY names your key, and BONE_KEY_PASS is its password. It goes to Java's own tools by its name in the environment, so it is in no list of
running programs, in no file and in no message. BONE_KEY_ALIAS chooses a key when the file has several.

Nothing is sent anywhere, and no key is ever made here."""
import json, os, pathlib, re, subprocess, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools/libs"))
from pack import fetch

# From https://github.com/google/bundletool/releases, where GitHub shows the same SHA-256. For a newer version change both.
TOOL = ("bundletool a099cfa1543f55593bc2ed16a70a7c67fe54b1747bb7301f37fdfd6d91028e29 "
        "https://github.com/google/bundletool/releases/download/1.18.3/bundletool-all-1.18.3.jar")


def java(name):
    """A program of the JDK, or None."""
    home = os.environ.get("JAVA_HOME")
    end = ".exe" if os.name == "nt" else ""
    if home:
        file = pathlib.Path(home) / "bin" / (name + end)
        return str(file) if file.is_file() else None
    from shutil import which
    return which(name)


def hear(words, what):
    """Runs one of Java's tools, in English and without a question, and stops with what it said when it fails."""
    done = subprocess.run([str(w) for w in words], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    if done.returncode:
        said = done.stdout.strip()
        # Java does not repeat a password. Should it ever do, it still does not get out here.
        secret = os.environ.get("BONE_KEY_PASS")
        sys.exit(f"{what}:\n{said.replace(secret, '***') if secret else said}")
    return done.stdout


def alias():
    """The name of the key within its file."""
    said = hear([java("keytool"), "-J-Duser.language=en", "-list", "-keystore", os.environ["BONE_KEY"], "-storepass:env", "BONE_KEY_PASS"], "BONE_KEY cannot be opened")
    names = re.findall(r"^(.+?), [^\n]*\bPrivateKeyEntry\b", said, re.M)
    wanted = os.environ.get("BONE_KEY_ALIAS")
    if wanted:
        # Java's older files do not tell large letters from small ones.
        if wanted.lower() not in [n.lower() for n in names]:
            sys.exit(f"BONE_KEY has no key called {wanted}. It has: {', '.join(names) or 'none'}")
        return wanted
    if len(names) != 1:
        sys.exit("There is no key to sign with in BONE_KEY." if not names else f"BONE_KEY has several keys. Say which with BONE_KEY_ALIAS: {', '.join(names)}")
    return names[0]


def ready():
    if os.environ.get("BONE_UPDATE_LOCAL"):
        sys.exit("BONE_UPDATE_LOCAL is for trying an app on this computer. Leave it out for a bundle.")
    if not os.environ.get("BONE_KEY") or not os.environ.get("BONE_KEY_PASS"):
        sys.exit("A bundle is signed with your own key: put its file into BONE_KEY and its password into BONE_KEY_PASS.\n"
                 "You make one yourself, once, and keep it in a safe place, for later versions need the same one:\n"
                 "  keytool -genkeypair -keystore my.keystore -alias mine -keyalg RSA -keysize 4096 -validity 10000")
    if not pathlib.Path(os.environ["BONE_KEY"]).is_file():
        sys.exit(f"BONE_KEY: there is no file {os.environ['BONE_KEY']}")
    lack = [name for name in ("java", "keytool", "jarsigner") if not java(name)]
    if lack:
        sys.exit(f"A bundle needs {' and '.join(lack)}, which a whole JDK has and a Java that only runs programs has not. Set JAVA_HOME to a JDK.")
    alias()


def place(name):
    """Where a file of an .apk goes in a bundle: https://developer.android.com/guide/app-bundle/app-bundle-format"""
    if name == "AndroidManifest.xml":
        return "manifest/AndroidManifest.xml"
    if re.fullmatch(r"classes\d*\.dex", name):
        return "dex/" + name
    if name == "resources.pb" or name.startswith(("res/", "assets/", "lib/")):
        return name
    return "root/" + name


def inside(folder):
    """The code and the libraries. The manifest there is only what aapt2 has read."""
    folder = pathlib.Path(folder)
    for file in sorted(p for p in folder.rglob("*") if p.is_file()):
        name = file.relative_to(folder).as_posix()
        if name != "AndroidManifest.xml":
            yield name, file


def add(folder, raw):
    with zipfile.ZipFile(raw, "a", zipfile.ZIP_STORED) as pack:
        for name, file in inside(folder):
            # Always the same date, so that the same code gives the same file.
            pack.writestr(zipfile.ZipInfo(name), file.read_bytes())


def config(plain):
    """How Google Play shall make the .apk files, so that a phone gets what `bone build android` makes."""
    return {
        "optimizations": {
            # An app can offer its languages itself, so all of them stay in it.
            "splitsConfig": {"splitDimension": [{"value": "LANGUAGE", "negate": True}]},
            # Newer phones have memory pages of 16 KB, see tools/pages.py.
            "uncompressNativeLibraries": {"enabled": True, "alignment": "PAGE_ALIGNMENT_16K"},
        },
        # What aapt2 left unpacked stays so: films and sounds are read from within the .apk.
        "compression": {"uncompressedGlob": [f"**.{end}" for end in plain]},
    }


def make(raw, folder, out):
    raw, out = pathlib.Path(raw), pathlib.Path(out)
    base, about = raw.with_name(raw.name + ".zip"), raw.with_name(raw.name + ".json")
    tool = fetch(TOOL, pathlib.Path(os.environ.get("BONE_STORE") or ROOT / "build/libs"))
    out.unlink(missing_ok=True)
    unsigned = out.with_name(out.name + ".unsigned")
    try:
        plain = set()
        with zipfile.ZipFile(raw) as pack, zipfile.ZipFile(base, "w", zipfile.ZIP_DEFLATED) as whole:
            if "resources.arsc" in pack.namelist():
                sys.exit("aapt2 did not write the form that a bundle needs. Take the newest build tools of the Android SDK.")
            for entry in pack.infolist():
                if not entry.is_dir():
                    whole.writestr(place(entry.filename), pack.read(entry))
                    end = re.fullmatch(r"(?:assets|res)/.*\.(\w+)", entry.filename)
                    if end and entry.compress_type == zipfile.ZIP_STORED and entry.file_size:
                        plain.add(end[1])
            for name, file in inside(folder):
                whole.write(file, place(name))
        about.write_text(json.dumps(config(sorted(plain))), "utf-8")
        hear([java("java"), "-jar", tool, "build-bundle", f"--modules={base}", f"--output={unsigned}", f"--config={about}", "--overwrite"], "bundletool refused the app")
        # A bundle has the older kind of signature. `apksigner` does not know the file.
        hear([java("jarsigner"), "-J-Duser.language=en", "-keystore", os.environ["BONE_KEY"], "-storepass:env", "BONE_KEY_PASS", "-signedjar", out, unsigned, alias()], "The bundle could not be signed")
        with zipfile.ZipFile(out) as pack:
            signed = any(re.fullmatch(r"META-INF/[^/]+\.(RSA|EC|DSA)", n) for n in pack.namelist())
        if not signed:
            out.unlink()
            sys.exit("jarsigner left no signature in the bundle, so there is none.")
    finally:
        for file in (base, about, unsigned):
            file.unlink(missing_ok=True)


if __name__ == "__main__":
    work = {"ready": ready, "make": make, "add": add}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if not work:
        sys.exit(__doc__)
    work(*sys.argv[2:])
