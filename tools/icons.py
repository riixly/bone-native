"""The icon and the start screen of an app, from pictures in its folder and keys in its Info.plist.

    python tools/icons.py android APP RES MANIFEST     writes both as Android wants them
    python tools/icons.py iphone APP XCASSETS PLIST    writes a catalog for Apple's actool, and prints `icon` when there is an icon in it

The icon:
    icon.png          1024 by 1024, without round corners. Enough for both phones
    icon-192.png      the icon for Android 9, which else gets the new one too
    icon-front.png    Android: what stands in front, 1024 by 1024 with a clear background. Only the middle two thirds are sure to be seen
    icon-back.png     Android: what lies behind it, or BoneIconColor in Info.plist, such as #102030
    icon-mono.png     Android 13: the shape for icons in the colours of the person. Only how solid it is counts, not its colour
    icon-dark.png     iPhone: for the dark look, with a clear background
    icon-tinted.png   iPhone: for the look in one colour, in greys

The start screen, in Info.plist:
    BoneStartColor          the background, such as #FFFFFF. Without it nothing changes
    BoneStartColorDark      the same for a dark phone. Without it both have the first
    BoneStartLogo           a PNG in the app's folder, in the middle of the screen
    BoneStartLogoDark       another one for a dark phone
    BoneStartLogoWidth      how wide it is, 128 without this. Android 12 and later cut off what does not fit into a circle of 192"""
import json, math, pathlib, plistlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import png

KEEP = pathlib.Path(__file__).resolve().parent.parent / "build/pictures"
XML = '<?xml version="1.0" encoding="utf-8"?>\n'
SPACE = 'xmlns:android="http://schemas.android.com/apk/res/android"'


def note(text):
    print(text, file=sys.stderr)


def color(info, key):
    """(red, green, blue), or None when the key is not there."""
    said = info.get(key)
    if said is None:
        return None
    if not isinstance(said, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", said):
        sys.exit(f"{key} in Info.plist is a color such as #102030, and not {said}")
    return tuple(int(said[i:i + 2], 16) for i in (1, 3, 5))


def hexed(rgb):
    return "#%02X%02X%02X" % rgb


class Start:
    """The start screen as Info.plist has it. `light` is None when the app wants none."""
    def __init__(self, app, info):
        self.light = color(info, "BoneStartColor")
        self.dark = color(info, "BoneStartColorDark") or self.light
        self.logo = self.file(app, info, "BoneStartLogo")
        self.logo_dark = self.file(app, info, "BoneStartLogoDark")
        self.width = info.get("BoneStartLogoWidth", 128)
        if self.light is None:
            if any(k.startswith("BoneStart") for k in info):
                sys.exit("The start screen needs a background: BoneStartColor in Info.plist, such as #FFFFFF")
            return
        if self.logo_dark and not self.logo:
            sys.exit("BoneStartLogoDark in Info.plist needs BoneStartLogo beside it")
        if isinstance(self.width, bool) or not isinstance(self.width, int) or not 16 <= self.width <= 400:
            sys.exit("BoneStartLogoWidth in Info.plist is a whole number from 16 to 400")

    @staticmethod
    def file(app, info, key):
        if key not in info:
            return None
        path = app / str(info[key])
        if not path.is_file():
            sys.exit(f"{key} in Info.plist names {info[key]}, which is not in the app's folder")
        return path

    def blood(self):
        """For bone/parts.blood."""
        def word(rgb):
            return "0xFF%02X%02X%02X" % rgb if rgb else "0"
        return ["/// The colors behind the first page, see start.blood.", f"pub const START_SCREEN: bool = {'true' if self.light else 'false'}",
                f"pub const START_LIGHT: u32 = {word(self.light)}", f"pub const START_DARK: u32 = {word(self.dark)}"]

    def picture(self, path, times):
        """The logo for screens with so many dots to a point, and its height in points."""
        whole = png.read(path) if (path not in self.sizes) else None
        if whole:
            self.sizes[path] = (whole.width, whole.height)
        wide, high = self.sizes[path]
        height = self.width * high / wide
        if wide < self.width * times and times == 3:
            note(f"{path.name} is only {wide} dots wide, and would be sharper with {self.width * 4}")
        return png.small(path, self.width * times, max(1, round(height * times)), KEEP), height

    sizes = {}


def edge(p):
    """The color around a picture, and whether it is the same everywhere. None when the edge is clear."""
    dots = [bytes(row[x * 4:x * 4 + 4]) for row in p.rows for x in (0, p.width - 1)] + [bytes(row[x:x + 4]) for row in (p.rows[0], p.rows[-1]) for x in range(0, p.width * 4, 4)]
    if sum(d[3] for d in dots) < 32 * len(dots):
        return None, True
    seen = [d for d in dots if d[3] > 127] or dots
    middle = tuple(sorted(d[c] for d in seen)[len(seen) // 2] for c in range(3))
    # A few dots may differ, such as those of round corners.
    far = sum(1 for d in dots if d[3] < 128 or max(abs(d[c] - middle[c]) for c in range(3)) > 12)
    return middle, far * 50 <= len(dots)


def shape(p, around):
    """A white shape: what is clear or has the color of the edge goes away."""
    if around is None:
        alphas = [bytes(row[3::4]) for row in p.rows]
    else:
        alphas = [bytes(max(abs(r - around[0]), abs(g - around[1]), abs(b - around[2])) * a // 255 for r, g, b, a in zip(row[0::4], row[1::4], row[2::4], row[3::4])) for row in p.rows]
        most = max(max(row) for row in alphas)
        if most < 24:
            return None
        table = bytes(min(255, v * 400 // most) if v * 20 > most else 0 for v in range(256))
        alphas = [row.translate(table) for row in alphas]
    rows = []
    for one in alphas:
        row = bytearray(b"\xff") * (p.width * 4)
        row[3::4] = one
        rows.append(row)
    return png.Png(p.width, p.height, rows)


def android_icon(app, info, res):
    whole, front, back, mono, old = (app / f"icon{n}.png" for n in ("", "-front", "-back", "-mono", "-192"))
    if old.is_file():
        put(res / "mipmap-xxxhdpi/icon.png", old.read_bytes())
    if not whole.is_file() and not front.is_file():
        return old.is_file()
    behind = color(info, "BoneIconColor")
    drawn = res / "drawable-xxxhdpi"
    if front.is_file():
        # Android's own measure: 108 points, of which it may cut off a sixth on each side.
        p = png.small(front, 432, 432, KEEP)
        png.write(p, drawn / "bone_icon_front.png")
        ahead = '<foreground android:drawable="@drawable/bone_icon_front"/>'
        if not behind and whole.is_file():
            behind = edge(png.small(whole, 288, 288, KEEP))[0]
        one = shape(p, None)
        if all(min(row[3::4]) > 250 for row in p.rows):
            sys.exit("icon-front.png has no clear background, so nothing of icon-back.png or BoneIconColor would be seen")
        inset = ""
    else:
        p = png.small(whole, 288, 288, KEEP)
        png.write(p, drawn / "bone_icon_front.png")
        # The whole icon fits into what every phone shows. Phones move the layers a little, so what lies outside has the color of its edge.
        inset = ' android:inset="16.67%"'
        ahead = f'<foreground><inset android:drawable="@drawable/bone_icon_front"{inset}/></foreground>'
        around, even = edge(p)
        behind = behind or around
        one = shape(p, around) if even else None
        if one is None and not mono.is_file():
            note("icon.png has no single color at its edge, so there is no shape for Android's icons in one color. An icon-mono.png would be one")
    if back.is_file():
        png.write(png.small(back, 432, 432, KEEP), drawn / "bone_icon_back.png")
        ground = "@drawable/bone_icon_back"
    else:
        put(res / "values/bone_icon.xml", f'{XML}<resources><color name="bone_icon_back">{hexed(behind or (255, 255, 255))}</color></resources>\n'.encode())
        ground = "@color/bone_icon_back"
    if mono.is_file():
        one, inset = png.small(mono, 432, 432, KEEP), ""
        if all(min(row[3::4]) > 250 for row in one.rows):
            sys.exit("icon-mono.png has no clear background. Only how solid its dots are counts, so it would be a plain square")
    single = ""
    if one:
        png.write(one, drawn / "bone_icon_mono.png")
        single = f'\n  <monochrome><inset android:drawable="@drawable/bone_icon_mono"{inset}/></monochrome>' if inset else '\n  <monochrome android:drawable="@drawable/bone_icon_mono"/>'
    # An app with an icon for Android 9 keeps it there.
    since = "v29" if old.is_file() else "v26"
    put(res / f"mipmap-anydpi-{since}/icon.xml", f'{XML}<adaptive-icon {SPACE}>\n  <background android:drawable="{ground}"/>\n  {ahead}{single}\n</adaptive-icon>\n'.encode())
    return True


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def android_start(s, res):
    def bright(rgb):
        return "true" if rgb[0] * 0.299 + rgb[1] * 0.587 + rgb[2] * 0.114 > 150 else "false"
    logo, icon, later = "", "", ""
    if s.logo:
        p, height = s.picture(s.logo, 4)
        png.write(p, res / "drawable-xxxhdpi/bone_start_logo.png")
        if s.logo_dark:
            p, _ = s.picture(s.logo_dark, 4)
            png.write(p, res / "drawable-night-xxxhdpi/bone_start_logo.png")
        if math.hypot(s.width, height) > 193:
            note(f"The logo of the start screen is {s.width} by {height:.0f} points. Android 12 and later show only a circle of 192, so its corners may be cut off there")
        logo = f'\n  <item android:gravity="center" android:width="{s.width}dp" android:height="{height:.1f}dp" android:drawable="@drawable/bone_start_logo"/>'
        put(res / "drawable/bone_start_icon.xml", f"{XML}<layer-list {SPACE}>{logo}\n</layer-list>\n".encode())
        icon = '\n    <item name="android:windowSplashScreenAnimatedIcon">@drawable/bone_start_icon</item>'
    put(res / "drawable/bone_start.xml", f'{XML}<layer-list {SPACE}>\n  <item android:drawable="@color/bone_start"/>{logo}\n</layer-list>\n'.encode())
    for folder, rgb in (("values", s.light), ("values-night", s.dark)):
        put(res / folder / "bone_start.xml", f'{XML}<resources>\n  <color name="bone_start">{hexed(rgb)}</color>\n  <bool name="bone_start_bright">{bright(rgb)}</bool>\n</resources>\n'.encode())
    for folder in ("values", "values-v31"):
        if folder == "values-v31":
            later = f'\n    <item name="android:windowSplashScreenBackground">@color/bone_start</item>{icon}'
        put(res / folder / "bone_start_style.xml", f"""{XML}<resources>
  <style name="BoneStart" parent="@android:style/Theme.DeviceDefault.NoActionBar">
    <item name="android:windowBackground">@drawable/bone_start</item>
    <item name="android:windowDrawsSystemBarBackgrounds">true</item>
    <item name="android:statusBarColor">@android:color/transparent</item>
    <item name="android:navigationBarColor">@android:color/transparent</item>
    <item name="android:windowLightStatusBar">@bool/bone_start_bright</item>
    <item name="android:windowLightNavigationBar">@bool/bone_start_bright</item>{later}
  </style>
</resources>
""".encode())


def android(app, info, res, manifest):
    text = manifest.read_text("utf-8")
    if android_icon(app, info, res):
        text = text.replace("<application ", '<application android:icon="@mipmap/icon" ', 1)
    s = Start(app, info)
    if s.light:
        android_start(s, res)
        text = re.sub(r'(<application [^>]*?android:theme=")[^"]*', r"\1@style/BoneStart", text, count=1)
    manifest.write_bytes(text.encode())


DARK = [{"appearance": "luminosity", "value": "dark"}]


def catalog(folder, key, list_):
    put(folder / "Contents.json", json.dumps({key: list_, "info": {"author": "xcode", "version": 1}}, indent=1).encode())


def iphone(app, info, assets, plist):
    if (app / "icon.png").is_file():
        list_ = []
        for name, look in (("icon", None), ("icon-dark", "dark"), ("icon-tinted", "tinted")):
            if not (app / f"{name}.png").is_file():
                continue
            data = (app / f"{name}.png").read_bytes()
            if data[16:24] != b"\0\0\4\0" * 2:
                sys.exit(f"{name}.png must be 1024 by 1024 dots for the iPhone")
            put(assets / f"AppIcon.appiconset/{name}.png", data)
            one = {"filename": f"{name}.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}
            if look:
                one["appearances"] = [{"appearance": "luminosity", "value": look}]
            list_.append(one)
        catalog(assets / "AppIcon.appiconset", "images", list_)
        print("icon")
    s = Start(app, info)
    if not s.light:
        return
    if "UILaunchStoryboardName" in info:
        sys.exit("Info.plist has BoneStartColor and also a UILaunchStoryboardName. iOS shows only one of them, so take one out")

    def tone(rgb):
        return {"color-space": "srgb", "components": {**{n: "0x%02X" % v for n, v in zip(("red", "green", "blue"), rgb)}, "alpha": "1.000"}}
    catalog(assets / "BoneStart.colorset", "colors", [{"idiom": "universal", "color": tone(s.light)}, {"idiom": "universal", "appearances": DARK, "color": tone(s.dark)}])
    screen = {**info.get("UILaunchScreen", {}), "UIColorName": "BoneStart"}
    if s.logo:
        list_ = []
        for path, end, more in ((s.logo, "", {}), (s.logo_dark, "-dark", {"appearances": DARK})):
            for times in (2, 3) if path else ():
                p, _ = s.picture(path, times)
                png.write(p, assets / f"BoneStartLogo.imageset/logo{end}-{times}.png")
                list_.append({"idiom": "universal", "scale": f"{times}x", "filename": f"logo{end}-{times}.png", **more})
        catalog(assets / "BoneStartLogo.imageset", "images", list_)
        screen.update(UIImageName="BoneStartLogo", UIImageRespectsSafeAreaInsets=False)
    built = plistlib.loads(plist.read_bytes())
    built["UILaunchScreen"] = screen
    plist.write_bytes(plistlib.dumps(built, sort_keys=False))


if __name__ == "__main__":
    app = pathlib.Path(sys.argv[2])
    info = plistlib.loads((app / "Info.plist").read_bytes())
    {"android": android, "iphone": iphone}[sys.argv[1]](app, info, pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4]))
