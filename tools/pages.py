#!/usr/bin/env python3
"""Checks that phones with memory pages of 16 KB can load the native libraries.

    python tools/pages.py FILE...     a .so file, or an .apk or .aab with such files in it

In every library each part that is loaded must be aligned to 16 KB, and what becomes read-only must not share a page with what is written later.
In an .apk the libraries must also lie unpacked at a multiple of 16 KB. In an .aab they need not: Google Play makes the .apk files from it.
Libraries for 32-bit phones are passed over, because those phones have pages of 4 KB."""
import io, pathlib, struct, sys, zipfile

PAGE = 0x4000
LOAD, RELRO, WRITE = 1, 0x6474E552, 2


def library(data):
    """What is wrong with a library, as a list of sentences. None for one of 32 bits."""
    if data[:4] != b"\x7fELF" or len(data) < 64:
        return ["it is no ELF file"]
    if data[4] == 1:
        return None
    if data[5] != 1:
        return ["its numbers are big-endian, which no phone reads"]
    start, = struct.unpack_from("<Q", data, 32)
    size, count = struct.unpack_from("<HH", data, 54)
    if size < 56 or start + size * count > len(data):
        return ["its list of parts is cut off"]
    # Each part: kind, flags, place in the file, place in memory, (physical), length in the file, length in memory, alignment.
    parts = [struct.unpack_from("<IIQQQQQQ", data, start + i * size) for i in range(count)]
    loads = [p for p in parts if p[0] == LOAD]
    wrong = [] if loads else ["nothing in it is loaded"]
    for n, (_, _, offset, place, _, _, _, align) in enumerate(loads, 1):
        if align < PAGE or align % PAGE:
            wrong.append(f"load segment {n} is aligned to {align:#x}, not to {PAGE:#x}")
        elif (place - offset) % PAGE:
            wrong.append(f"load segment {n} lies at {offset:#x} in the file and at {place:#x} in memory, which is not the same place in a page")
    for kind, _, _, place, _, _, length, _ in parts:
        end = place + length
        if kind == RELRO and end % PAGE and any(p[1] & WRITE and p[3] <= place and end < p[3] + p[6] for p in loads):
            wrong.append(f"its read-only part ends at {end:#x}, within a page that is written later")
    return wrong


def begins(pack, entry):
    """Where the bytes of an entry begin. Only the entry's own header knows the length of its extra field."""
    pack.fp.seek(entry.header_offset)
    head = pack.fp.read(30)
    names, extra = struct.unpack_from("<HH", head, 26)
    return entry.header_offset + 30 + names + extra


def look(name, data):
    """All libraries in a file: pairs of a name and what is wrong with it."""
    if not zipfile.is_zipfile(io.BytesIO(data)):
        return [(name, library(data))]
    found = []
    with zipfile.ZipFile(io.BytesIO(data)) as pack:
        for entry in pack.infolist():
            if entry.filename.endswith(".so"):
                wrong = library(pack.read(entry))
                if wrong is not None and not name.endswith(".aab"):
                    if entry.compress_type != zipfile.ZIP_STORED:
                        wrong.append("it is compressed, so Android cannot load it from the .apk")
                    elif begins(pack, entry) % PAGE:
                        wrong.append(f"it begins at {begins(pack, entry):#x} in the .apk, which is no multiple of {PAGE:#x}")
                found.append((f"{name}: {entry.filename}", wrong))
    return found


def main(files):
    if not files:
        sys.exit(__doc__)
    found = [one for file in files for one in look(pathlib.Path(file).name, pathlib.Path(file).read_bytes())]
    bad = [(name, wrong) for name, wrong in found if wrong]
    for name, wrong in bad:
        print(f"{name}\n  " + "\n  ".join(wrong), file=sys.stderr)
    if bad:
        sys.exit("Phones with memory pages of 16 KB cannot load this. A library of your own needs the linker's\n"
                 "-Wl,-z,max-page-size=16384. One of someone else needs a newer version.")
    if not found:
        sys.exit("There is no native library in " + ", ".join(pathlib.Path(f).name for f in files))
    print(f"16 KB pages: {len(found)} {'library is' if len(found) == 1 else 'libraries are'} right")


if __name__ == "__main__":
    main(sys.argv[1:])
