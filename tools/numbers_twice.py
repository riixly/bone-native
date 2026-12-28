"""Ends the build when a number is used twice where each has to be alone. The compiler does not see it, and the phone does the wrong thing without a word.

    python tools/numbers_twice.py          looks, and says what is wrong. tools/names.py does this before each build
    python tools/numbers_twice.py free     what is still free among the numbers of Java methods, of news on Android and of the words of the app's memory

What is looked at, in bone/ and droid/, without comments and without tests:

- `at:` of a `Java`: the place of a method that was found. Two with the same call the wrong method.
- `D_...`: a place in the app's memory on Android. One that begins a list says how long it is, at the end of its line: `// 21 words`.
- `EV_`, `OP_`, `P_`, `V_`, `K_`: numbers on the wire. `F_` and `M_`: single bits of one number.
- `ROLE_...`: bits too, of what a view tells a screen reader on Android.
- News on Android: `AT_...`, and what is given to `listener`, `later` or `net_do`. The same for `AT_...` of the iPhone.

Two that are meant to be the same say so at the end of the line of the second one: `// the same as NAME`."""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
# A quotation mark may be a letter: '"'.
IN_CODE = re.compile(r"""//[^\n]*|'(?:\\.|[^'\\\n])'|["{}]""")
IN_TEXT = re.compile(r'\\.|\$\$|\$\{|"', re.S)
WIRE = ("EV_", "OP_", "P_", "V_", "K_")
BITS = ("F_", "M_", "ROLE_")
CONST = re.compile(r"^\s*(?:pub |priv )?const (\w+): (u8|u16|u32|u64|i32) = ([^\n]*?)\s*(?://+ *([^\n]*))?$", re.M)


def without_comments(text):
    """Comments become spaces, so that places and lines stay the same. A `//` inside a text is none, and a text may have code in it, with texts of its own:
    `"${name("a//b")}"`."""
    out, at, depths = [], 0, [0]   # how many braces are open in the code, and None for a text
    while at < len(text):
        found = (IN_TEXT if depths[-1] is None else IN_CODE).search(text, at)
        if not found:
            break
        sign, begin = found[0], at
        at = found.end()
        if depths[-1] is None:
            if sign == '"':
                depths.pop()
            elif sign == "${":
                depths.append(0)
        elif sign == '"':
            depths.append(None)
        elif sign == "{":
            depths[-1] += 1
        elif sign == "}":
            if depths[-1] == 0 and len(depths) > 1:
                depths.pop()
            else:
                depths[-1] -= 1
        elif sign[0] == "/":
            out.append(text[begin:found.start()] + " " * len(sign))
            continue
        out.append(text[begin:at])
    return "".join(out) + text[at:]


class Const:
    def __init__(self, file, line, name, said, note):
        self.file, self.line, self.name, self.said, self.note = file, line, name, said, note or ""
        same = re.search(r"\bthe same as (\w+)", self.note)
        words = re.search(r"\b(\d+) words\b", self.note)
        self.same, self.words, self.value = same and same[1], int(words[1]) if words else None, None

    def where(self):
        return f"{self.name} in {self.file}:{self.line}"


def value(said, known, deep=0):
    """What a number says that is written as a sum, a shift or with other names. None for all else, such as `F_PRESS | F_SCROLL`, which is no number of its own."""
    said = re.sub(r"(?<=[0-9a-fA-F])(?:u8|u16|u32|u64|i32)\b", "", said).replace("_", "\0")
    said = re.sub(r"(?<=[0-9a-fA-F])\0(?=[0-9a-fA-F])", "", said).replace("\0", "_")
    total = 0
    for part in said.split("+"):
        part = part.strip()
        if re.fullmatch(r"0x[0-9a-fA-F]+|\d+", part):
            total += int(part, 0)
        elif shift := re.fullmatch(r"(\d+) << (\d+)", part):
            total += int(shift[1]) << int(shift[2])
        elif part in known and deep < 5:
            more = value(known[part].said, known, deep + 1)
            if more is None:
                return None
            total += more
        else:
            return None
    return total


def read(folder=root):
    consts, methods, code = [], [], {}
    for file in sorted([*(folder / "bone").glob("*.blood"), *(folder / "droid").glob("*.blood")]):
        if file.name.endswith("_tests.blood") or file.name in ("package.blood", "parts.blood", "wordbook.blood"):
            continue
        text, name = file.read_text("utf-8"), file.relative_to(folder).as_posix()
        plain = code[name] = without_comments(text)
        for m in CONST.finditer(text):
            if plain[m.start():m.end()].strip():
                consts.append(Const(name, text[:m.start(1)].count("\n") + 1, m[1], m[3], m[4]))
        for m in re.finditer(r"\bJava *\{\s*at: *([^,\s]+),([^}]*)", plain):
            line = plain[:m.start(1)].count("\n") + 1
            named = re.search(r'\bname: *c"([^"]*)"', m[2])
            one = Const(name, line, named[1] if named else "a method", m[1], text.splitlines()[line - 1].partition(" // ")[2])
            methods.append(one)
    # A private name may stand in one file only, so names are enough.
    known = {c.name: c for c in consts}
    for one in consts + methods:
        one.value = value(one.said, known)
    return consts, methods, code


def groups(consts, methods, code):
    """The numbers of which each may be there once, by what they are for."""
    # Not all have the phone's name in theirs, such as framemap.blood. What they call tells it.
    droid = {file for file, text in code.items() if re.search(r"\b(?:Droid|DroidHost|Vm)\b", text)}
    phone = {file for file, text in code.items() if re.search(r"\b(?:Kit|Host<)", text)} - droid
    said = set()
    for file in droid:
        said |= set(re.findall(r'\.listener\(\s*c"[^"]*",\s*([A-Z]\w+)', code[file])) | set(re.findall(r"\.(?:later|net_do|soon)\(\s*([A-Z]\w+)", code[file]))
    out = {f"{family}...": [c for c in consts if c.name.startswith(family)] for family in WIRE + BITS}
    out["news on Android"] = [c for c in consts if c.file in droid and (c.name.startswith("AT_") or c.name in said)]
    out["news on the iPhone"] = [c for c in consts if c.file in phone and c.name.startswith("AT_")]
    out["at: of a Java method"] = [m for m in methods if m.said != "UNNUMBERED"]
    return out


def clashes(folder=root):
    consts, methods, code = read(folder)
    names = {c.name for c in consts}
    wrong = []

    def again(what, number, one, other):
        if one.same == other.name or other.same == one.name:
            return
        wrong.append(f"{number} is used twice, {what}: {other.where()} and {one.where()}")

    for what, those in groups(consts, methods, code).items():
        seen = {}
        for one in those:
            if one.value is None:
                continue
            if what[:-3] in BITS and (one.value == 0 or one.value & one.value - 1):
                wrong.append(f"{one.where()} is {one.value}, and that is not a single bit")
            for number in [one.value]:
                if number in seen:
                    again(what, number, one, seen[number])
                else:
                    seen[number] = one
    # The app's memory on Android: single words, lists, and the places of the methods.
    places = [c for c in consts if re.match(r"D_[A-Z]", c.name) and c.name not in ("D_WORDS",) and c.value is not None]
    # Only the few lines that add something to such a place.
    all_code = "\n".join(line for text in code.values() for line in text.split("\n") if "+" in line and "D_" in line)
    size = next((c.value for c in consts if c.name == "D_WORDS"), None)
    found = next((c.value for c in consts if c.name == "FOUND"), None)
    homes = next((c.value for c in consts if c.name == "D_HOMES"), None)
    if None in (size, found, homes):
        return wrong + ["D_WORDS, FOUND or D_HOMES is not in bone/java.blood any more, so tools/numbers_twice.py cannot look at the app's memory"]
    taken = {}
    for one in places:
        if one.name == "D_HOMES":
            continue
        # `other + D_ROLES` or `D_ROLES + n` is a place in a list.
        listed = re.search(rf"\b{one.name} *\+(?!\+)|\+ *{one.name}\b|\+ *\((?:[^()\n]|\([^()\n]*\))*\b{one.name}\b", all_code)
        if listed and one.words is None:
            wrong.append(f"{one.where()} begins a list, because something is added to it. Say how long it is, at the end of its line: // 21 words")
        for number in range(one.value, one.value + (one.words or 1)):
            if number >= size:
                wrong.append(f"{one.where()} is at {number}, and the memory ends at {size} (D_WORDS)")
                break
            if number in taken:
                again("as a place in the app's memory", number, one, taken[number])
                break
            taken[number] = one
    for m in methods:
        if m.value is None or m.said == "UNNUMBERED":
            continue
        for number, why in ((found + m.value, "FOUND"), (homes + m.value, "D_HOMES")):
            if number in taken:
                wrong.append(f"{number} is used twice, as a place in the app's memory: {taken[number].where()}, and the method at: {m.value} ({why} + {m.value}), {m.where()}")
            elif number >= size:
                wrong.append(f"at: {m.value} of {m.where()} is too large: with {why} it is behind the end of the memory, {size} (D_WORDS)")
    for one in consts + methods:
        if one.same and one.same not in names and one.same not in {m.name for m in methods}:
            wrong.append(f"{one.where()} says that it is the same as {one.same}, and there is no such name")
    return wrong


def free(numbers, below):
    """The gaps of ten and more, as `3930-3969`."""
    out, at = [], 1
    for number in sorted(n for n in set(numbers) if n < below) + [below]:
        if number - at >= 10:
            out.append(f"{at}-{number - 1}")
        at = number + 1
    return ", ".join(out)


if __name__ == "__main__":
    if sys.argv[1:] == ["free"]:
        consts, methods, code = read()
        places = [c.value for c in consts if c.name.startswith("D_") and c.value is not None]
        base = next(c.value for c in consts if c.name == "FOUND")
        print("at: of a Java method:", free([m.value for m in methods if m.value is not None] + [p - base for p in places if p >= base], 4000))
        print("news on Android:", free([c.value for c in groups(consts, methods, code)["news on Android"] if c.value is not None], 5000))
        print("D_ from 4032 to 4111:", ", ".join(str(n) for n in range(4032, 4112) if n not in {p + i for c in consts if c.name.startswith("D_") and c.value is not None for p in [c.value] for i in range(c.words or 1)}))
        sys.exit()
    wrong = clashes()
    sys.exit("\n".join(["A number is used twice, or is not clear. Take another one: python tools/numbers_twice.py free", *wrong]) if wrong else None)
