"""The languages of an app: the files in its folder `words`. bone/words.blood says how they are written and used.

    python tools/words.py check APP                    looks for mistakes, without building
    python tools/words.py iphone APP NAME.app          names the languages in its Info.plist, with the app's name and its questions in each of them
    python tools/words.py android APP RES MANIFEST     the same for Android: a list for the phone's settings, and the app's name

tools/names.py calls `book`, which writes bone/wordbook.blood.

Two kinds of names are for the phone and not for the app's code, so they are left out of the book: CFBundleDisplayName, the name below the icon, and
NSCameraUsageDescription and its like, with which the iPhone asks for something."""
import pathlib, plistlib, re, sys
from xml.sax.saxutils import escape

FORMS = ("zero", "one", "two", "few", "many", "other")
# Which plurals a language has for whole numbers, as `plural_form` in bone/words.blood gives them. `many?` is only for whole millions, so it may be left out.
PLURALS = {
    "other": "ja zh yue ko vi th id ms lo my km jv",
    "one many? other": "es it ca fr pt",
    "one few many": "ru uk be pl",
    "one few other": "sr hr bs cs sk lt ro",
    "zero one other": "lv",
    "one two few other": "sl",
    "one two other": "he",
    "zero one two few many other": "ar cy",
    "one two few many other": "ga mt",
    "one other": "en de nl sv nb da fi et el hu bg tr az eu gl ka kk ky uz sq sw ta te ml mr ne mn ur af fo eo ps sd ug ku ckb so tk ha is mk hi bn fa gu kn pa am hy si zu fil lb fy yi dv or",
}
HAS = {language: forms.split() for forms, languages in PLURALS.items() for language in languages.split()}
ALIAS = {"iw": "he", "in": "id", "ji": "yi", "no": "nb", "nn": "nb", "tl": "fil"}
FOR_PHONE = re.compile(r"CFBundleDisplayName|NS\w+UsageDescription")
TAG = re.compile(r"([a-z]{2,3})(?:-([a-z]{4}))?(?:-([a-z]{2}|\d{3}))?")


def plain(tag):
    return tag.strip().lower().replace("_", "-")


def written(tag):
    """As the phones write it: pt-BR, zh-Hant."""
    language, script, region = TAG.fullmatch(tag).groups()
    return "-".join(p for p in (ALIAS.get(language, language), script and script.capitalize(), region and region.upper()) if p)


def split(text):
    """The parts between the commas of a call or a list, up to its end. `text` begins behind the opening bracket."""
    parts, from_, deep, i = [], 0, 0, 0
    while i < len(text):
        c = text[i]
        if c == '"':
            i += 1
            while i < len(text) and text[i] != '"':
                i += 2 if text[i] == "\\" else 1
        elif c in "([{":
            deep += 1
        elif c in ")]}":
            if not deep:
                break
            deep -= 1
        elif c == "," and not deep:
            parts.append(text[from_:i].strip())
            from_ = i + 1
        i += 1
    return [p for p in [*parts, text[from_:i].strip()] if p]


def holes(text):
    return set(re.findall(r"\{([^{}]*)\}", text))


class Book:
    def __init__(self, app):
        self.app, self.wrong, self.notes = pathlib.Path(app), [], []
        self.words, self.phone, self.lines = {}, {}, {}
        info = plistlib.loads((self.app / "Info.plist").read_bytes()) if (self.app / "Info.plist").is_file() else {}
        self.name = str(info.get("CFBundleDisplayName") or info.get("CFBundleName") or "")
        self.info = info
        for file in sorted((self.app / "words").glob("*.txt")) if (self.app / "words").is_dir() else []:
            self.read(file)
        tags = list(self.words)
        self.main = None
        if tags:
            said = plain(str(info.get("CFBundleDevelopmentRegion", "")))
            if said and said != "$(development_language)":
                near = [t for t in tags if t == said] or [t for t in tags if t.split("-")[0] == said.split("-")[0]]
                if near:
                    self.main = near[0]
                else:
                    self.wrong.append(f"Info.plist says that {said} is the main language (CFBundleDevelopmentRegion), but there is no words/{said}.txt")
            self.main = self.main or next((t for t in tags if t.split("-")[0] == "en"), tags[0])
            self.tags = [self.main] + [t for t in tags if t != self.main]
            self.compare()
        else:
            self.tags = []

    def read(self, file):
        tag = plain(file.stem)
        if not TAG.fullmatch(tag) or len(tag) > 8:
            self.wrong.append(f"words/{file.name}: the name must be that of a language, such as en.txt, pt-br.txt or zh-hant.txt")
            return
        if tag in self.words:
            self.wrong.append(f"words/{file.name}: this language is there twice")
            return
        words, phone, lines = {}, {}, {}
        try:
            text = file.read_text("utf-8-sig")
        except UnicodeDecodeError:
            self.wrong.append(f"words/{file.name} is not written in UTF-8")
            text = ""
        for number, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            where = f"words/{file.name}, line {number}"
            name, sign, said = (part.strip() for part in line.partition("="))
            if not sign:
                self.wrong.append(f"{where}: there is no = in it")
            elif not re.fullmatch(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*", name):
                self.wrong.append(f"{where}: `{name}` is no name. It has letters, digits, _ and -, and dots between its parts")
            elif name in lines:
                self.wrong.append(f"{where}: `{name}` is in line {lines[name]} already")
            else:
                lines[name] = number
                # What has no text yet is to be translated.
                if said:
                    (phone if FOR_PHONE.fullmatch(name) else words)[name] = said.replace("\\n", "\n")
        self.words[tag], self.phone[tag], self.lines[tag] = words, phone, lines
        if ALIAS.get(tag.split("-")[0], tag.split("-")[0]) not in HAS:
            self.notes.append(f"words/{file.name}: the plurals of this language are not known here, so it gets those of English")

    def families(self, tag):
        """The names with plurals, and which of them are there: {"items": {"one", "other"}}."""
        out = {}
        for name in self.words[tag]:
            stem, _, form = name.rpartition(".")
            if stem and form in FORMS:
                out.setdefault(stem, set()).add(form)
        return out

    def single(self, name):
        """Whether a name of the main language has no plurals."""
        stem, _, form = name.rpartition(".")
        return not (stem in self.many and form in FORMS)

    def compare(self):
        main, many = self.words[self.main], self.families(self.main)
        self.many = many
        for stem in many:
            if stem in main:
                self.wrong.append(f"words/{self.main}.txt: `{stem}` is there with plurals and without")
        for tag in self.tags:
            words, language = self.words[tag], tag.split("-")[0]
            has = HAS.get(ALIAS.get(language, language), ["one", "other"])
            mine, file = self.families(tag), f"words/{tag}.txt"
            for name in words:
                stem, _, form = name.rpartition(".")
                where = f"{file}, line {self.lines[tag][name]}"
                if stem in mine and form in FORMS:
                    if form != "other" and form not in has and form + "?" not in has:
                        self.wrong.append(f"{where}: this language has no plural `{form}`, only {', '.join(h.rstrip('?') for h in has)}")
                    known = set().union(*(holes(main[f"{stem}.{f}"]) for f in many.get(stem, ()))) | {"n"}
                    if tag != self.main and stem not in many:
                        self.wrong.append(f"{where}: `{stem}` is not in words/{self.main}.txt, or has no plurals there")
                        continue
                elif tag != self.main and name not in main:
                    self.wrong.append(f"{where}: `{name}` is not in words/{self.main}.txt. Is it misspelled?")
                    continue
                else:
                    known = holes(main[name])
                for hole in sorted(holes(words[name]) - known) if tag != self.main else ():
                    self.wrong.append(f"{where}: {{{hole}}} is not in the text of words/{self.main}.txt")
            for stem, forms in sorted(mine.items()):
                lacks = [f for f in has if not f.endswith("?") and f not in forms]
                if lacks:
                    self.wrong.append(f"{file}: `{stem}` lacks {', '.join(stem + '.' + f for f in lacks)}, which this language needs")
            missing = sorted({n for n in main if self.single(n) and n not in words} | {s for s in many if s not in mine})
            if missing:
                more = f" and {len(missing) - 8} more" if len(missing) > 8 else ""
                self.notes.append(f"{file} still lacks {', '.join(missing[:8])}{more}. The app shows {self.main} there")
            if len(self.tags) > 1 and "language" not in words and "language" not in missing:
                self.notes.append(f"{file}: a line `language = ` with its own name of the language is good for a list to choose from")

    def look(self, folders):
        """Looks at each `w.say("name")` of the code, where w came from `.words()`."""
        used = False
        for folder in folders:
            for file in sorted(folder.rglob("*.blood")):
                text = "\n".join("" if line.lstrip().startswith("//") else line for line in file.read_text("utf-8").split("\n"))
                names = set(re.findall(r"\b(\w+)\s*=\s*[\w.]+\.words\(\)", text)) | set(re.findall(r"\b(\w+):\s*(?:mut\s+)?bone\.Words\b", text))
                used = used or ".words()" in text
                from_ = "|".join([r"\.words\(\)"] + [rf"\b{re.escape(n)}" for n in sorted(names)])
                for call in re.finditer(rf"(?:{from_})\.(say|say_with|count)\(", text):
                    where = f"{file.relative_to(folder).as_posix()}, line {text.count(chr(10), 0, call.start()) + 1}"
                    self.call(where, call[1], text[call.end():])
        if used and not self.tags:
            self.wrong.append("The code asks for `.words()`, but the app has no folder `words` with a file for each language, such as words/en.txt")

    def call(self, where, kind, rest):
        parts = split(rest)
        first = re.fullmatch(r'"((?:[^"\\]|\\.)*)"', parts[0]) if parts else None
        if not first:
            # One of several: if a { "x" } else { "y" }
            for name in re.findall(r'(?:\{|=>)\s*"([\w.-]+)"', parts[0]) if parts and re.match(r"(?:if|match)\b", parts[0]) else ():
                self.known(where, kind, name)
            return
        name = first[1]
        if not self.known(where, kind, name) or "$" in name or kind == "say":
            return
        # The names that are filled in, when they stand there.
        if parts[-1].startswith("[") and len(parts) > 1:
            found = [re.match(r'\(\s*"(\w+)"\s*,', p) for p in split(parts[-1][1:])]
            if not all(found):
                return
            pairs = {f[1] for f in found}
        elif kind == "count" and len(parts) == 2:
            pairs = set()
        else:
            return
        if kind == "count":
            wants = holes(" ".join(self.words[self.main][f"{name}.{f}"] for f in self.many[name])) - {"n"}
        else:
            wants = holes(self.words[self.main][name])
        for hole in sorted(wants - pairs):
            self.wrong.append(f"{where}: `{name}` has {{{hole}}} in it, which is not filled in")
        for hole in sorted(pairs - wants - {"n"}):
            self.wrong.append(f"{where}: `{name}` has no {{{hole}}} to fill in")

    def known(self, where, kind, name):
        if not self.tags:
            return False
        have = set(self.many) if kind == "count" else {n for n in self.words[self.main] if self.single(n)}
        if "$" in name:
            # A part of the name comes from the code: at least one must fit.
            form = "".join(".+" if part.startswith("$") else re.escape(part) for part in re.split(r"(\$\{[^}]*\}|\$\w+)", name))
            fits = any(re.fullmatch(form, n) for n in have)
        else:
            fits = name in have
        if fits:
            return True
        if name in self.many:
            self.wrong.append(f"{where}: `{name}` has plurals, so it is `count` and not `{kind}`")
        elif kind == "count" and name in self.words[self.main]:
            self.wrong.append(f"{where}: `{name}` has no plurals such as {name}.other in words/{self.main}.txt")
        else:
            self.wrong.append(f"{where}: `{name}` is not in words/{self.main}.txt")
        return False

    def tell(self):
        """Ends here when something is wrong."""
        if self.wrong:
            sys.exit("The words of the app:\n  " + "\n  ".join(self.wrong))
        for note in self.notes:
            print(note, file=sys.stderr)

    def blood(self):
        """bone/wordbook.blood: all names in order, and for each language one long text with the places where each name begins."""
        def quoted(text):
            return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("$", "$$").replace("\n", "\\n").replace("\t", "\\t") + '"'
        names = sorted({n for words in self.words.values() for n in words}, key=lambda n: n.encode())
        places, books = [], []
        for tag in self.tags:
            text, at = "", 0
            for name in names:
                places.append(at)
                part = self.words[tag].get(name, "")
                text += part
                at += len(part.encode())
            places.append(at)
            books.append(text)
        rows = [", ".join(map(str, places[i:i + 20])) for i in range(0, len(places), 20)]
        tags = self.tags or [""]
        lines = ["/// The words of the app in all its languages, see words.blood. Written by tools/names.py from the folder `words`.", "namespace bone", "",
                 f"pub const HAS_WORDS: bool = {'true' if self.tags else 'false'}",
                 f"pub const WORD_TAGS: [str; {len(tags)}] = [{', '.join(quoted(t) for t in tags)}]",
                 f"pub const WORD_NAMES: [str; {max(len(names), 1)}] = [", *(f"    {quoted(n)}" for n in names or [""]), "]",
                 f"pub const WORD_PLACES: [u32; {max(len(places), 2)}] = [", *(f"    {row}" for row in rows or ["0, 0"]), "]", "",
                 "pub fn word_book(at: u64) -> view str {", "    match at {", *(f"        {i} => {quoted(b)}" for i, b in enumerate(books)), '        _ => ""', "    }", "}"]
        return "\n".join(lines) + "\n"


def book(app, folders):
    b = Book(app)
    b.look(folders)
    b.tell()
    return b


def strings_of(b, tag):
    """What the phone says itself in this language, or else in the main one."""
    return {**b.phone[b.main], **b.phone[tag]}


def iphone(b, out):
    file = out / "Info.plist"
    info = plistlib.loads(file.read_bytes())
    info["CFBundleDevelopmentRegion"] = written(b.main)
    info["CFBundleLocalizations"] = [written(t) for t in b.tags]
    names = {n for words in b.phone.values() for n in words}
    # iOS translates only what Info.plist itself has too.
    for n in names:
        info.setdefault(n, b.phone[b.main].get(n, b.name))
    file.write_bytes(plistlib.dumps(info, sort_keys=False))
    if not names:
        return
    for tag in b.tags:
        said = {**{n: str(info[n]) for n in names if n in info}, **strings_of(b, tag)}
        folder = out / f"{written(tag)}.lproj"
        folder.mkdir(exist_ok=True)
        lines = ('"%s" = "%s";\n' % (n, t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")) for n, t in sorted(said.items()))
        (folder / "InfoPlist.strings").write_bytes("".join(lines).encode())


def android(b, res, manifest):
    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(('<?xml version="1.0" encoding="utf-8"?>\n' + text).encode())

    def value(text):
        text = re.sub(r"([\\'\"])", r"\\\1", text).replace("\n", "\\n")
        return escape("\\" + text if text[:1] in "@?" else text)

    # Every language gets the name, also when it is the same one. Android puts the languages for which an app has texts of its own before the others,
    # and would otherwise tell the app a wrong order.
    for tag in b.tags:
        language, script, region = TAG.fullmatch(tag).groups()
        # Android's files still have the old short names of three languages.
        old = {"he": "iw", "id": "in", "yi": "ji"}
        language = ALIAS.get(language, language)
        folder = "values-b+" + "+".join(p for p in (old.get(language, language), script and script.capitalize(), region and region.upper()) if p)
        text = f'<resources><string name="bone_name">{value(strings_of(b, tag).get("CFBundleDisplayName", b.name))}</string></resources>\n'
        write(res / folder / "words.xml", text)
        if tag == b.main:
            write(res / "values/words.xml", text)
    list_ = "".join(f'\n  <locale android:name="{written(t)}"/>' for t in b.tags)
    write(res / "xml/bone_languages.xml", f'<locale-config xmlns:android="http://schemas.android.com/apk/res/android">{list_}\n</locale-config>\n')
    text = manifest.read_text("utf-8")
    text = re.sub(r'(<application [^>]*?)android:label="[^"]*"', r'\1android:label="@string/bone_name" android:localeConfig="@xml/bone_languages"', text, count=1)
    # The page hears of another language itself, instead of being made anew.
    text = text.replace('android:configChanges="', 'android:configChanges="locale|layoutDirection|', 1)
    manifest.write_bytes(text.encode())


if __name__ == "__main__":
    what, b = sys.argv[1], Book(sys.argv[2])
    if what == "check":
        b.look([b.app])
        b.tell()
        print(f"{len(b.tags)} languages, {len(b.words[b.main]) if b.tags else 0} texts")
    elif b.tags and what == "iphone":
        iphone(b, pathlib.Path(sys.argv[3]))
    elif b.tags and what == "android":
        android(b, pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4]))
