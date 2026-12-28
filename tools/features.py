"""What an app may use, from its Info.plist.

    python tools/features.py android INFO.plist MANIFEST.xml   takes out of the manifest what the app does not ask for, and puts its links in
    python tools/features.py iphone INFO.plist                 prints the frameworks to link
    python tools/features.py plist INFO.plist BUILT.plist      writes into the iPhone app's own Info.plist what Apple wants for some of our keys
    python tools/features.py classes INFO.plist                prints which Java classes tools/classes.blood should write
    python tools/features.py libs INFO.plist                   prints for what tools/libs.sh should fetch Google's libraries, or nothing
    python tools/features.py rights INFO.plist production     prints the entitlements with which the iPhone app must be signed, or nothing;
                                                              `development` is for apps that do not come from TestFlight or the App Store

An app asks with a key that is true: BoneCamera, BoneLocation, BoneFace, BoneMaps, BoneVideo, BoneWeb, BoneShop, BonePush, BoneApple, BoneBackground, BoneOnline, BoneAudio, BoneMic, BoneRefresh. Links that open the
app are its CFBundleURLTypes, as on every iPhone app, and BoneDomain for one of its web site."""
import pathlib, plistlib, re, sys

import addons

SECTIONS = {"BoneCamera": "camera", "BoneLocation": "location", "BoneFace": "face", "BoneShop": "shop", "BonePush": "push", "BoneBackground": "later", "BoneOnline": "online", "BoneMic": "mic", "BoneRefresh": "refresh"}
FRAMES = {"BoneCamera": ["PhotosUI", "UniformTypeIdentifiers", "AVFoundation"], "BoneLocation": ["CoreLocation"], "BoneFace": ["LocalAuthentication"], "BoneMaps": ["MapKit", "CoreLocation"],
          "BoneVideo": ["AVKit", "AVFoundation", "CoreMedia"], "BoneWeb": ["WebKit"], "BoneShop": ["StoreKit"], "BonePush": ["UserNotifications"],
          "BoneApple": ["AuthenticationServices"], "BoneOnline": ["Network"], "BoneRefresh": ["BackgroundTasks"]}

CLASSES = {"BoneAlarm": "alarm", "BoneNotify": "notes", "BoneFace": "face", "BoneCamera": "camera", "BoneWeb": "web", "BonePush": "push", "BoneBackground": "later", "BoneOnline": "online", "BoneRefresh": "later"}
LIBS = {"BoneShop": "shop", "BonePush": "push"}

phone, info = sys.argv[1], plistlib.loads(pathlib.Path(sys.argv[2]).read_bytes())
if phone == "iphone":
    names = sorted({f for key, list_ in FRAMES.items() if info.get(key) for f in list_})
    print(" ".join(f"-framework {n}" for n in names))
    sys.exit()

if phone == "plist":
    to = pathlib.Path(sys.argv[3])
    built = plistlib.loads(to.read_bytes())
    modes = built.get("UIBackgroundModes", [])
    more = [mode for key, mode in (("BoneAudio", "audio"), ("BoneRefresh", "fetch")) if info.get(key) and mode not in modes]
    if more:
        built["UIBackgroundModes"] = modes + more
    if info.get("BoneRefresh"):
        # See refresh_task_name in bone/refresh_phone.blood.
        tasks = built.setdefault("BGTaskSchedulerPermittedIdentifiers", [])
        if (name := info["CFBundleIdentifier"] + ".bone.refresh") not in tasks:
            tasks.append(name)
    if more or info.get("BoneRefresh"):
        to.write_bytes(plistlib.dumps(built))
    sys.exit()

if phone == "rights":
    # An App ID at Apple must have the same rights switched on, or the signing fails.
    rights = {}
    if info.get("BonePush"):
        rights["aps-environment"] = "production" if sys.argv[3] == "production" else "development"
    if info.get("BoneApple"):
        rights["com.apple.developer.applesignin"] = ["Default"]
    if info.get("BoneDomain"):
        rights["com.apple.developer.associated-domains"] = [f"applinks:{info['BoneDomain']}"]
    # What the add-ons ask for, see tools/addons.py. Two may want the same list, such as the groups of apps.
    for addon in addons.brought():
        for key, value in (addon["iphone"] or {}).get("rights", {}).items():
            old = rights.get(key)
            if old is not None and old != value and not (isinstance(old, list) and isinstance(value, list)):
                sys.exit(f"{addon['name']} wants the entitlement {key} as {value}, but this app has it as {old}.")
            rights[key] = old + [v for v in value if v not in old] if isinstance(old, list) else value
    if sys.argv[3] == "simulator":
        # Nobody signs for the simulator. Without a name of its own an app has no keychain there, and could keep no secret.
        rights["application-identifier"] = info["CFBundleIdentifier"]
        rights["keychain-access-groups"] = [info["CFBundleIdentifier"]]
    if rights:
        sys.stdout.write(plistlib.dumps(rights).decode())
    sys.exit()

if phone in ("classes", "libs"):
    print(" ".join(name for key, name in (CLASSES if phone == "classes" else LIBS).items() if info.get(key)))
    sys.exit()

path = pathlib.Path(sys.argv[3])
text = path.read_text("utf-8")
for key, name in [*SECTIONS.items(), ("BoneBackground" if info.get("BoneBackground") else "BoneRefresh", "worker")]:
    if not info.get(key):
        text = re.sub(rf"[ \t]*<!-- {name}:.*?<!-- end of {name} -->\n", "", text, flags=re.S)


def link(data, sure=""):
    return (f'      <intent-filter{sure}><action android:name="android.intent.action.VIEW"/><category android:name="android.intent.category.DEFAULT"/>'
            f'<category android:name="android.intent.category.BROWSABLE"/>{data}</intent-filter>\n')


links = "".join(link(f'<data android:scheme="{s}"/>') for kind in info.get("CFBundleURLTypes", []) for s in kind.get("CFBundleURLSchemes", []))
if info.get("BoneDomain"):
    links += link(f'<data android:scheme="https" android:host="{info["BoneDomain"]}"/>', ' android:autoVerify="true"')
text = text.replace("      <!-- links -->\n", links)
path.write_bytes(text.encode())
