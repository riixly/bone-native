"""The rarer things that an add-on may have, for tools/addons.py and the build scripts:

    "each" in addon.json     parts that are there once for each entry of a list in the app, such as one widget for each in the app's widgets.json
    "closed" in "android"    receivers that Android calls also when the app is not running: `Addon.droid_closed`
    android/res/             resources: layouts, pictures, xml. Their names begin with that of the add-on and _
    ios/extension/*.swift    a program of its own beside the app, such as the widgets, as PlugIns/NAME.appex
    ios/shared/*.swift       what the app and that program both know
    ios/extension/*.blood    the same in Blood, in the namespace NAME_extension. It does not know the framework, and has a small *.c beside it that calls it
                             from a constructor: see kits/receive
    ios/extension/Info.plist what kind of extension it is. Without it, it is one of widgets

    python tools/addon_more.py res FOLDER          copies the resources of all add-ons into FOLDER, before aapt2 compiles it
    python tools/addon_more.py sign NAME.app       signs the extensions again, each with its own entitlements, for tools/testflight.sh

**Each.** In addon.json:

    "each": { "file": "widgets.json", "most": 5, "fields": { "id": "id", "name": "text", "sizes": "some small medium large" } }

The app has a file widgets.json, a list such as [{ "id": "rain", "name": "Rain", "sizes": ["small"] }]. In the files of the add-on, whatever is between
a line with `each of widgets.json` and one with `end of each` is there once for each entry, with `__N__` as its number from 0 on and `__id__`,
`__name__` as what it says. So is a file with `__N__` in its name, and so is a text with `__N__` in a list of addon.json. The kinds of fields: `id` (small
letters, digits, _), `text`, `some` with the words that may be in it, and `phrases`, texts that each have {app} where the app's name is said. A `?` behind the
kind means that it may be missing.

Nothing of an add-on is run here either."""
import json, os, pathlib, plistlib, re, subprocess, sys
from xml.sax.saxutils import escape

EACH = re.compile(r"^[^\n]*\beach of [\w.-]+\.json\b[^\n]*\n(.*?)^[^\n]*\bend of each\b[^\n]*\n", re.S | re.M)
RES = re.compile(r"android/res/(values|layout|drawable|xml|mipmap|color)(-[\w+-]+)?/([a-z0-9_]+)\.(xml|png|webp)")


def wrong(text):
    # Here and not above, because addons.py asks for this file while it begins itself.
    import addons
    return addons.Wrong(text)


# ---------------------------------------------------------------- each


def entries(rule, name, app):
    """The list of the app, looked through."""
    if not isinstance(rule, dict) or set(rule) != {"file", "most", "fields"} or not re.fullmatch(r"[a-z][\w-]*\.json", str(rule.get("file"))) \
            or not isinstance(rule["most"], int) or not isinstance(rule["fields"], dict):
        raise wrong('addon.json: each is { "file": "NAME.json", "most": 5, "fields": { ... } }, see tools/addon_more.py.')
    file = pathlib.Path(app) / rule["file"]
    if not file.is_file():
        raise wrong(f"{name} needs a file {rule['file']} beside your Info.plist. Its README shows one.")
    try:
        list_ = json.loads(file.read_text("utf-8-sig"))
    except ValueError as error:
        raise wrong(f"{file} cannot be read: {error}")
    if not isinstance(list_, list) or not 1 <= len(list_) <= rule["most"] or not all(isinstance(one, dict) for one in list_):
        raise wrong(f"{file} is a list [ ... ] with 1 to {rule['most']} entries {{ ... }}.")
    out, seen = [], set()
    for i, one in enumerate(list_):
        where = f"{file}, entry {i + 1}"
        for key in one:
            if key not in rule["fields"]:
                raise wrong(f"{where}: nobody knows {key!r}. There are {', '.join(rule['fields'])}.")
        out.append({key: field(where, key, kind, one.get(key)) for key, kind in rule["fields"].items()})
        for key, kind in rule["fields"].items():
            if kind == "id":
                if out[-1][key] in seen:
                    raise wrong(f"{where}: {key} {out[-1][key]!r} is there twice.")
                seen.add(out[-1][key])
    return out


def field(where, key, kind, value):
    kind, *words = kind.split()
    if kind.endswith("?"):
        kind = kind[:-1]
        if value is None:
            return [] if kind in ("some", "phrases") else ""
    if value is None:
        raise wrong(f"{where}: {key} is missing.")
    if kind == "id" and isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9_]{0,30}", value):
        return value
    if kind == "text" and is_text(value):
        return value
    if kind == "some" and isinstance(value, list) and value and all(v in words for v in value):
        return value
    if kind == "phrases" and isinstance(value, list) and value and all(is_text(v) and v.count("{app}") == 1 for v in value):
        return value
    raise wrong(f"{where}: {key} is " + {"id": "a word of small letters, digits and _, with a letter first", "text": "a text of one line, up to 200 letters",
                                         "some": f"a list of {', '.join(words)}", "phrases": "a list of phrases, and each has {app} once, where the name of the app is said"}[kind] + ".")


def is_text(value):
    return isinstance(value, str) and 0 < len(value.strip()) <= 200 and all(c >= " " and c != "\x7f" for c in value)


def written(value, end):
    """As it stands between the quotes of this language. A list of words is one text with spaces, and phrases are one text after the other."""
    if isinstance(value, list):
        if any("{app}" in v for v in value):
            return '", "'.join("\\(.applicationName)".join(written(p, end) for p in v.split("{app}")) for v in value)
        value = " ".join(value)
    if end == ".xml":
        # In a resource a \ begins a sign of its own, a quote must have one before it, and @ or ? at the beginning would name another resource.
        text = re.sub(r"(['\"\\])", r"\\\1", value)
        return escape("\\" + text if text[:1] in ("@", "?") else text, {'"': "&quot;"})
    text = value.replace("\\", "\\\\").replace('"', '\\"')
    return text.replace("$", "$$") if end == ".blood" else text


def fill(text, one, number, end):
    text = re.sub(r"__([a-z]+)__", lambda m: written(one[m[1]], end) if m[1] in one else m[0], text)
    return text.replace("__N__", str(number))


def expand(files, app):
    """The files of an add-on as this app needs them. What `bone add` looked at, and what the checksum is of, are the files as they came."""
    try:
        said = json.loads(files["addon.json"].decode("utf-8-sig"))
        rule = said.get("each") if isinstance(said, dict) else None
    except (KeyError, ValueError):
        return files
    if rule is None:
        return files
    list_ = entries(rule, said.get("name"), app)

    def numbered(value):
        if isinstance(value, dict):
            return {k: numbered(v) for k, v in value.items()}
        if isinstance(value, list):
            return [w for v in value for w in ([v.replace("__N__", str(i)) for i in range(len(list_))] if isinstance(v, str) and "__N__" in v else [numbered(v)])]
        return value

    out, plist = {}, pathlib.Path(app) / "Info.plist"
    app_id = plistlib.loads(plist.read_bytes()).get("CFBundleIdentifier", "") if plist.is_file() else ""
    for name, data in files.items():
        end = pathlib.PurePosixPath(name).suffix
        if name == "addon.json" or end not in (".blood", ".swift", ".xml"):
            out[name] = data
            continue
        text = data.decode("utf-8-sig").replace("\r\n", "\n")
        text = EACH.sub(lambda m: "".join(fill(m[1], one, i, end) for i, one in enumerate(list_)), text)
        if is_res(name):
            # Android puts it into the manifest by itself, but not into resources.
            text = text.replace("${applicationId}", app_id)
        if "__N__" in name:
            for i, one in enumerate(list_):
                out[name.replace("__N__", str(i))] = fill(text, one, i, end).encode()
        else:
            out[name] = text.encode()
    del said["each"]
    out["addon.json"] = json.dumps(numbered(said)).encode()
    return out


# ---------------------------------------------------------------- what addons.py asks


def is_res(name):
    return name.startswith("android/res/")


def check_res(addon):
    for name in addon.files:
        if is_res(name):
            found = RES.fullmatch(name.replace("__N__", "0"))
            if not found:
                raise wrong(f"{name}: resources are android/res/KIND/NAME.xml, .png or .webp, for the kinds values, layout, drawable, xml, mipmap and color.")
            if not found[3].startswith(addon.name + "_"):
                raise wrong(f"{name}: its name must begin with \"{addon.name}_\", so that it is nobody else's.")
            if found[1] == "values":
                for given in re.findall(r'\bname="([^"]*)"', addon.files[name].decode("utf-8", "replace")):
                    if not given.startswith((addon.name + "_", "android:")):
                        raise wrong(f"{name}: the name {given!r} must begin with \"{addon.name}_\", so that it is nobody else's.")


def on_main(name, text):
    """An add-on with android/res/xml/NAME_shortcuts.xml: that is what the page of the app says about itself to assistants. Android reads one such file."""
    if not (pathlib.Path("build/addons") / name / f"android/res/xml/{name}_shortcuts.xml").is_file():
        return text
    if '"@xml/bone_icon"' in text:
        return text   # The menu on the app's icon is there already. `res` puts the add-on's part into the same file.
    if "android.app.shortcuts" in text:
        sys.exit(f"{name}: another add-on has shortcuts for Android already, and an app can have only one such list.")
    line = f'<meta-data android:name="android.app.shortcuts" android:resource="@xml/{name}_shortcuts"/>'
    at = text.index("</activity>", text.index('android:name="bone.Main"'))
    return text[:at] + line + "\n    " + text[at:]


def check_closed(addon, table):
    """The receivers in "closed"."""
    list_ = table.get("closed", [])
    if not isinstance(list_, list) or not all(isinstance(c, str) and re.fullmatch(r"[A-Z][A-Za-z0-9]*(__N__)?", c) for c in list_):
        raise wrong('addon.json: android.closed is a list of names such as ["Fence"].')
    if bool(list_) != has(addon, "droid_closed"):
        raise wrong("android.closed and `pub fn Addon.droid_closed` belong together: one names the receivers, the other does their work.")
    return list_


EXTENSION = "ios/extension/"


def is_beside(name):
    """Blood of the extension, which is no part of the app."""
    return name.startswith(EXTENSION) and name.endswith(".blood")


def place_of(out, addon, name):
    return out / f"{addon}_extension" / name[len(EXTENSION):] if is_beside(name) else out / addon / name


def check_extension(addon):
    """Whether the extension is what it may be, before a person is asked. `addon.beside` is its Blood."""
    import addons
    addon.beside, addon.point = "", ""
    mine = [n for n in addon.files if n.startswith(EXTENSION)]
    if not mine:
        return
    space = addon.name + "_extension"
    for name in mine:
        if is_beside(name):
            text = addons.bare(addons.text_of(addon.files, name))
            found = re.findall(r"\bnamespace\s+([\w.]+)", text)
            if "/" in name[len(EXTENSION):] or name.endswith("/package.blood") or not found or any(s.split(".")[0] != space for s in found):
                raise wrong(f"{name}: the Blood of an extension lies in {EXTENSION[:-1]} itself, in `namespace {space}`, and the build writes its package.")
            for given in re.findall(r'@(?:c_fn|export)\(\s*"([^"]*)"', text):
                if not re.fullmatch(addon.name + r"_\w+", given):
                    raise wrong(f"{name}: the name {given!r} for other languages must begin with \"{addon.name}_\".")
            addon.beside += text + "\n"
    kinds = {pathlib.PurePosixPath(n).suffix for n in mine} - {".plist", ".h"}
    if not kinds or addon.beside and not kinds <= {".blood", ".c"} or not addon.beside and kinds != {".swift"}:
        raise wrong(f"{EXTENSION[:-1]} has either Swift, or Blood and C.")
    addon.point = "com.apple.widgetkit-extension"
    if EXTENSION + "Info.plist" in addon.files:
        try:
            said = plistlib.loads(addon.files[EXTENSION + "Info.plist"])
            addon.point = said["NSExtension"]["NSExtensionPointIdentifier"]
            assert isinstance(addon.point, str) and re.fullmatch(r"com\.apple\.[\w.-]+", addon.point)
        except Exception:
            raise wrong(f"{EXTENSION}Info.plist needs NSExtension with an NSExtensionPointIdentifier of Apple's, com.apple.*.")
        title = addon.name[:1].upper() + addon.name[1:]
        for key in said:
            if key != "NSExtension" and not key.startswith(title):
                raise wrong(f"{EXTENSION}Info.plist: {key} does not belong there, only NSExtension and keys that begin with {title}. The build writes the rest.")


def write_package(out, addon):
    """The Blood of an extension is a package with a workspace of its own, so that nothing of the app gets into it."""
    if not getattr(addon, "beside", ""):
        return
    import addons
    names = "".join(f'            "{s}"\n' for s in addons.symbols_of(addon.beside))
    at = out / f"{addon.name}_extension"
    (at / "package.blood").write_bytes(f'Package {{\n    name: "{addon.name}_extension"\n    version: "{addon.version}"\n    ffi: Ffi {{\n        symbols: [\n{names}        ]\n    }}\n}}\n'.encode())
    (at / "workspace.blood").write_bytes(b'Workspace { members: ["."] }\n')


def split_swift(files):
    """What is compiled into the app, and what into the extension."""
    ours = [n for n in files if not n.startswith("ios/extension/")]
    other = [n for n in files if n.startswith(("ios/extension/", "ios/shared/"))]
    return ours, other if len(ours) < len(files) else []


def with_id(value, app_id):
    """Entitlements often name the app: "group.$(id)"."""
    if isinstance(value, str):
        return value.replace("$(id)", app_id)
    if isinstance(value, list):
        return [with_id(v, app_id) for v in value]
    return {k: with_id(v, app_id) for k, v in value.items()} if isinstance(value, dict) else value


def has(addon, what):
    return re.search(rf"^\s*pub\s+fn\s+Addon\.{what}\s*\(", addon.code, re.M) is not None


def door_iphone(addons):
    """What runs when the process of the iPhone's app begins. iOS may begin it without a page, because something happened that an add-on waits for."""
    ours = [a for a in addons if a.iphone and has(a, "phone_start")]
    needs = ", ".join(["bone.Kit", "bone.AddonKit", *(f"{a.name}.{s}" for a in ours for s in a.services)])
    calls = "".join(f"        {a.name}.Addon.phone_start()\n" for a in ours)
    body = f"\n    provide {{ std.Unsafe }} {{ provide {{ {needs} }} {{\n{calls}    }} }}\n" if ours else " "
    return ('\n/// iOS has begun the app, perhaps without a page. See bone/addonmore_phone.blood.\n@c_fn("bone_addon_start")\n'
            f"pub fn start_addons(this: u64, cmd: u64, note: u64) {{{body}}}\n")


def door_android(addons):
    """An intent that comes to the open page, and the receivers that need none."""
    asks = "".join(f"        it.a{i}.droid_intent(bone.AddonDroid {{ d, me: {i} }}, intent)\n" for i, a in enumerate(addons) if a.android and has(a, "droid_intent"))
    out = "\n/// Something outside has called the open page, such as a shortcut.\nfn addons_intent(d: bone.Droid, intent: u64) needs { bone.Vm, std.Unsafe } {"
    if asks:
        out += f"\n    let box = addons_box(d)\n    if std.hot.try_box_take<Addons>(box) is .Some(it) {{\n{asks}        std.hot.box_put<Addons>(box, move it)\n    }}\n}}\n"
    else:
        out += " }\n"
    for i, a in enumerate(addons):
        for name in (a.android or {}).get("closed", []):
            # In such a name Java writes _1 for _.
            out += (f'\n/// Android has news for {a.name}, perhaps while nothing of the app runs.\n@export("Java_{a.name.replace("_", "_1")}_{name}_heard")\n'
                    f"pub fn closed_{i}_{name.lower()}(env: u64, this: u64, context: u64, intent: u64) {{\n    provide {{ std.Unsafe }} {{ provide {{ bone.Vm, Calls }} {{\n"
                    f"        let at = bone.addon_memory(env, context, Calls.heard().raw())\n        if at == 0 {{ return }}\n        let d = bone.Droid {{ env, at }}\n"
                    f'        d.frame()\n        {a.name}.Addon.droid_closed(bone.AddonDroid {{ d, me: {i} }}, "{name}", intent)\n        d.end_frame()\n    }} }}\n}}\n')
    return out


def classes(brought):
    """What tools/classes.blood writes for them."""
    return [f"closed:{a['name']}/{name}" for a in brought if a["android"] for name in a["android"].get("closed", [])]


def brings(addon):
    """More that a person should know before it is added."""
    out = []
    if addon.iphone and any(n.startswith("ios/extension/") for n in addon.files):
        out.append(f"    a program of its own beside the app, PlugIns/{addon.name}.appex, with the id of the app and .{addon.name}, for {addon.point}")
        if addon.beside:
            out.append(f"    in it {addon.beside.count(chr(10))} lines of Blood")
    for name in (addon.android or {}).get("closed", []):
        out.append(f"    Android: {name} runs code of the app also while it is closed")
    return out


# ---------------------------------------------------------------- the iPhone: actions, and a program beside the app


# Which kinds of things Apple's tool looks for.
PROTOCOLS = ["AppIntent", "LiveActivityIntent", "AudioPlaybackIntent", "SystemIntent", "AppEntity", "AppEnum", "EntityQuery", "AppShortcutsProvider", "AppIntentsPackage",
             "DynamicOptionsProvider", "WidgetConfigurationIntent"]


def out_of(*words):
    return subprocess.run(["xcrun", *words], check=True, stdout=subprocess.PIPE, universal_newlines=True).stdout.strip()


def compile_swift(name, files, target, root, more, actions=None, plist=None):
    """Swift for one half. `actions` is the app or the extension that Siri and the like shall know the actions of, for a half that has some."""
    look = pathlib.Path(os.environ["PARTS"]) / ("look-" + name)
    look.mkdir(parents=True, exist_ok=True)
    acts = actions and any(re.search(r"^\s*import\s+AppIntents\b", pathlib.Path(f).read_text("utf-8"), re.M) for f in files)
    if acts:
        if (pathlib.Path(actions) / "Metadata.appintents").exists():
            sys.exit(f"{name}: this app has actions of its own already, from its alarm (BoneAlarm), its ios/build.sh or another add-on. Apple reads only one list of them, so only one can be in an app.")
        (look / "protocols.json").write_text(json.dumps(PROTOCOLS), "utf-8")
        more = [*more, "-emit-const-values-path", str(look / "values.swiftconstvalues"), "-Xfrontend", "-const-gather-protocols-file", "-Xfrontend", str(look / "protocols.json")]
    subprocess.run(["xcrun", "swiftc", "-sdk", root, "-target", target, "-swift-version", "5", "-Osize", "-wmo", "-parse-as-library", "-module-name", name, *files, *more], check=True)
    if not acts:
        return
    (look / "sources").write_text("\n".join(files) + "\n", "utf-8")
    (look / "values").write_text(f"{look / 'values.swiftconstvalues'}\n", "utf-8")
    xcode = subprocess.run(["xcodebuild", "-version"], check=True, stdout=subprocess.PIPE, universal_newlines=True).stdout.split()[-1]
    tools = pathlib.Path(out_of("-f", "swiftc")).resolve().parent.parent.parent
    quiet(["appintentsmetadataprocessor", "--output", str(actions), "--toolchain-dir", str(tools), "--module-name", name, "--sdk-root", root, "--xcode-version", xcode,
           "--platform-family", "iOS", "--deployment-target", re.search(r"ios([\d.]+)", target)[1], "--target-triple", target, "--source-file-list", str(look / "sources"),
           "--swift-const-vals-list", str(look / "values"), "--force"])
    if plist and any("AppShortcutsProvider" in pathlib.Path(f).read_text("utf-8") for f in files):
        info = plistlib.loads(pathlib.Path(plist).read_bytes())
        if not info.get("CFBundleDevelopmentRegion"):
            sys.exit(f"{name}: Siri needs <key>CFBundleDevelopmentRegion</key><string>en</string> in your Info.plist, with the language of your phrases. Without it it hears none, and nobody says so.")
        # What Siri needs to hear the phrases.
        quiet(["appintentsnltrainingprocessor", "--infoplist-path", str(plist), "--temp-dir-path", str(look / "ssu"), "--bundle-id", info["CFBundleIdentifier"],
               "--product-path", str(actions), "--extracted-metadata-path", str(pathlib.Path(actions) / "Metadata.appintents"), "--archive-ssu-assets"])


def quiet(words):
    """Apple's tools say much, and it matters only when they fail."""
    done = subprocess.run(["xcrun", *words], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    if done.returncode:
        sys.exit(f"{words[0]}: {done.stdout[-4000:]}")


def group_rights(rights):
    """Of the entitlements of an add-on, those that its extension has too: what both share."""
    return {k: v for k, v in rights.items() if k in ("com.apple.security.application-groups", "keychain-access-groups")}


def has_extension(addon):
    at = pathlib.Path("build/addons")
    return (at / f"{addon['name']}_extension").is_dir() or (at / addon["name"] / EXTENSION).is_dir()


def title_of(app):
    return str(app.get("CFBundleDisplayName") or app.get("CFBundleName", "App"))


def extension_plist(addon, app):
    """What the add-on's own ios/extension/Info.plist says, for this app: {app} is its name, tables are filled with what the app says under the same key, and
    a share extension learns from BoneReceive what the app takes."""
    file = pathlib.Path("build/addons") / addon["name"] / EXTENSION / "Info.plist"
    if not has_extension(addon) or not file.is_file():
        return {"NSExtension": {"NSExtensionPointIdentifier": "com.apple.widgetkit-extension"}}
    said = plistlib.loads(file.read_bytes())
    for key, table in said.items():
        if key == "NSExtension" or not isinstance(table, dict):
            continue
        own = app.get(key, {})
        if not isinstance(own, dict) or not all(isinstance(v, str) and k in table for k, v in own.items()):
            sys.exit(f"{key} in Info.plist is a dictionary with texts for some of: {', '.join(table)}.")
        said[key] = {k: v.replace("{app}", title_of(app)) if isinstance(v, str) else v for k, v in {**table, **own}.items()}
    if said["NSExtension"]["NSExtensionPointIdentifier"] == "com.apple.share-services":
        takes = app.get("BoneReceive")
        if not isinstance(takes, list) or not takes or not all(t in ("text", "link", "image", "file") for t in takes):
            sys.exit(f"{addon['name']} needs BoneReceive in Info.plist, a list with some of: text, link, image, file.")
        said["BoneReceive"] = takes
        said["NSExtension"].setdefault("NSExtensionAttributes", {})["NSExtensionActivationRule"] = share_rule(takes)
    return said


def share_rule(takes):
    """When iOS offers the app in the share sheet. The numbers are how many of each. Version 2: also when only one of several forms of a thing is among them."""
    most, rule = 20, {"NSExtensionActivationDictionaryVersion": 2}
    if "text" in takes:
        rule["NSExtensionActivationSupportsText"] = True
    if "link" in takes:
        rule["NSExtensionActivationSupportsWebURLWithMaxCount"] = 1
    if "image" in takes or "file" in takes:
        rule["NSExtensionActivationSupportsImageWithMaxCount"] = most
    if "file" in takes:
        rule["NSExtensionActivationSupportsMovieWithMaxCount"] = rule["NSExtensionActivationSupportsFileWithMaxCount"] = most
    return rule


def extension(addon, sources, target, root):
    """PlugIns/NAME.appex. Apple wants the same version and the same kinds of device as the app's."""
    out, name = pathlib.Path(os.environ["OUT"]), addon["name"]
    app = plistlib.loads((pathlib.Path(os.environ["APP"]) / "Info.plist").read_bytes())
    folder = out / "PlugIns" / f"{name}.appex"
    folder.mkdir(parents=True, exist_ok=True)
    program = "Bone" + name[:1].upper() + name[1:]
    title = title_of(app)
    info = {"CFBundleExecutable": program, "CFBundleIdentifier": f"{app['CFBundleIdentifier']}.{name}", "CFBundleName": title, "CFBundleDisplayName": title,
            "CFBundlePackageType": "XPC!", "CFBundleShortVersionString": str(app.get("CFBundleShortVersionString", "1.0")), "CFBundleVersion": str(app.get("CFBundleVersion", "1")),
            "CFBundleDevelopmentRegion": app.get("CFBundleDevelopmentRegion", "en"), "MinimumOSVersion": re.search(r"ios([\d.]+)", target)[1],
            "UIRequiredDeviceCapabilities": ["arm64"], "UIDeviceFamily": app.get("UIDeviceFamily", [1]), **extension_plist(addon, app)}
    (folder / "Info.plist").write_bytes(plistlib.dumps(info))
    rights = with_id(group_rights(addon["iphone"]["rights"]), app["CFBundleIdentifier"])
    paper = pathlib.Path(os.environ["PARTS"]) / f"rights-{name}.plist"
    # The App Store takes no other beginning than Apple's own.
    link = ["-o", str(folder / program), "-Xlinker", "-e", "-Xlinker", "_NSExtensionMain", "-Xlinker", "-dead_strip"]
    if os.environ["KIND"] == "sim":
        # Nobody signs for the simulator: it reads them from the program itself.
        rights["application-identifier"] = info["CFBundleIdentifier"]
        paper.write_bytes(plistlib.dumps(rights))
        for word in ("-sectcreate", "__TEXT", "__entitlements", str(paper)):
            link += ["-Xlinker", word]
    else:
        paper.write_bytes(plistlib.dumps(rights))
        # For tools/testflight.sh, which signs again. Only what is in the app itself reaches it.
        keep = pathlib.Path("build/addons") / name / "extension-rights.plist"
        keep.write_bytes(paper.read_bytes())
    blood = pathlib.Path("build/addons") / f"{name}_extension"
    if blood.is_dir():
        compile_blood(name, blood, sources, target, root, link)
    else:
        compile_swift(program, sources, target, root, ["-application-extension", *link], folder)
    subprocess.run(["strip", "-x", str(folder / program)], check=True)
    sign_one(folder, paper if rights and os.environ["KIND"] != "sim" else None)


def compile_blood(name, folder, sources, target, root, link):
    """An extension in Blood. Its parts lie in a folder of their own, because whatever is in $PARTS itself gets into the app."""
    parts = pathlib.Path(os.environ["PARTS"]).resolve() / f"beside-{name}"
    parts.mkdir(parents=True, exist_ok=True)
    clang = ["xcrun", "clang", "-target", target, "-isysroot", root, "-fapplication-extension"]
    subprocess.run(["blood", "build", ".", "--release", "--opt=z", "--lto=full", "--emit", "staticlib", "--target", "ios-sim-arm64" if os.environ["KIND"] == "sim" else "ios-arm64",
                    "-o", str(parts / "beside.a")], cwd=folder, check=True)
    objects = []
    for i, file in enumerate(s for s in sources if s.endswith(".c")):
        objects.append(str(parts / f"{i}.o"))
        subprocess.run([*clang, "-Os", "-c", file, "-o", objects[-1]], check=True)
    # UIKit is only asked by name while it runs, and it must be loaded before the constructor.
    subprocess.run([*clang, *objects, str(parts / "beside.a"), *link, "-framework", "UIKit", "-framework", "Foundation", "-lobjc"], check=True)


def sign_one(folder, paper):
    subprocess.run(["codesign", "-s", "-", "-f", *(["--entitlements", str(paper)] if paper else []), str(folder)], check=True, stderr=subprocess.DEVNULL)


def sign(app):
    for paper in sorted(pathlib.Path("build/addons").glob("*/extension-rights.plist")):
        folder = pathlib.Path(app) / "PlugIns" / f"{paper.parent.name}.appex"
        if folder.is_dir() and plistlib.loads(paper.read_bytes()):
            sign_one(folder, paper)


def res(to, app_id):
    """Runs from the folder of the framework, after tools/addons.py has looked through them."""
    for file in sorted(pathlib.Path("build/addons").glob("*/android/res/*/*")):
        at = pathlib.Path(to) / file.parent.name / file.name
        at.parent.mkdir(parents=True, exist_ok=True)
        # As in the manifest of an add-on. aapt2 does not know this word.
        at.write_bytes(file.read_bytes().replace(b"${applicationId}", app_id.encode()) if file.suffix == ".xml" else file.read_bytes())
    # Android reads one file of shortcuts, so what an add-on says to assistants goes into that of BoneIconMenu.
    menu = pathlib.Path(to) / "xml/bone_icon.xml"
    for file in sorted((pathlib.Path(to) / "xml").glob("*_shortcuts.xml")) if menu.is_file() else []:
        inner = re.search(r"<shortcuts[^>]*>(.*)</shortcuts>", file.read_text("utf-8"), re.S)
        if inner:
            menu.write_bytes(menu.read_text("utf-8").replace("</shortcuts>", inner[1].strip("\n") + "\n</shortcuts>").encode())

if __name__ == "__main__":
    if (sys.argv[1:2], len(sys.argv)) not in ((["res"], 4), (["sign"], 3)):
        sys.exit(__doc__)
    {"res": res, "sign": sign}[sys.argv[1]](*sys.argv[2:])
