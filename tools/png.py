"""Reads, shrinks and writes PNG files with nothing but Python itself, so that a build needs no program for pictures.

A picture is a `Png`: width, height, and one bytearray per row with red, green, blue and alpha."""
import hashlib, itertools, pathlib, struct, sys, zlib

SIGN = b"\x89PNG\r\n\x1a\n"
# What the colours mean goes along.
COLORS = (b"iCCP", b"sRGB", b"gAMA", b"cHRM")


class Png:
    def __init__(self, width, height, rows, notes=()):
        self.width, self.height, self.rows, self.notes = width, height, rows, list(notes)


def undo(kind, row, above, step):
    """Takes the filter off one row."""
    if kind == 0:
        return row
    if kind == 2:
        return bytearray((a + b) & 255 for a, b in zip(row, above))
    for i in range(len(row)):
        left = row[i - step] if i >= step else 0
        up = above[i]
        if kind == 1:
            row[i] = (row[i] + left) & 255
        elif kind == 3:
            row[i] = (row[i] + (left + up) // 2) & 255
        else:
            corner = above[i - step] if i >= step else 0
            a, b, c = abs(up - corner), abs(left - corner), abs(left + up - 2 * corner)
            row[i] = (row[i] + (left if a <= b and a <= c else up if b <= c else corner)) & 255
    return row


def read(path):
    path = pathlib.Path(path)
    data = path.read_bytes()
    if data[:8] != SIGN:
        sys.exit(f"{path} is no PNG file")
    at, body, palette, clear, notes, head = 8, b"", b"", b"", [], None
    while at + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        part = data[at + 8:at + 8 + size]
        at += 12 + size
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", part)
        elif kind == b"PLTE":
            palette = part
        elif kind == b"tRNS":
            clear = part
        elif kind == b"IDAT":
            body += part
        elif kind in COLORS:
            notes.append((kind, part))
    if not head:
        sys.exit(f"{path} is damaged")
    width, height, bits, color, _, _, laced = head
    if laced:
        sys.exit(f"{path} is an interlaced PNG. Please save it without that")
    parts = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color]
    step, line = max(1, parts * bits // 8), (width * parts * bits + 7) // 8
    try:
        raw = zlib.decompress(body)
    except zlib.error:
        raw = b""
    if len(raw) < (line + 1) * height:
        sys.exit(f"{path} is damaged")
    rows, above = [], bytearray(line)
    for y in range(height):
        start = y * (line + 1)
        above = undo(raw[start], bytearray(raw[start + 1:start + 1 + line]), above, step)
        row = above
        if bits == 16:
            row = row[::2]
        elif bits < 8:
            most = (1 << bits) - 1
            one = [b >> shift & most for b in row for shift in range(8 - bits, -1, -bits)][:width]
            row = bytearray(one if color == 3 else [v * 255 // most for v in one])
        rows.append(wide(row, color, width, palette, clear, bits))
    if color in (0, 4):
        # Such a profile is for grey, and what comes out has three colours.
        notes = [n for n in notes if n[0] != b"iCCP"]
    return Png(width, height, rows, notes)


def wide(row, color, width, palette, clear, bits):
    if color == 6:
        return bytearray(row)
    out = bytearray(b"\xff") * (width * 4)
    if color == 2:
        for c in range(3):
            out[c::4] = row[c::3]
        if len(clear) == 6 and bits == 8:
            gone = (clear[1], clear[3], clear[5])
            for x in range(width):
                if tuple(out[x * 4:x * 4 + 3]) == gone:
                    out[x * 4 + 3] = 0
    elif color == 3:
        for c in range(3):
            table = bytes(palette[c::3]).ljust(256, b"\0")
            out[c::4] = row.translate(table)
        out[3::4] = row.translate(bytes(clear).ljust(256, b"\xff"))
    else:
        grey = row if color == 0 else row[::2]
        for c in range(3):
            out[c::4] = grey
        if color == 4:
            out[3::4] = row[1::2]
        elif len(clear) == 2 and bits == 8:
            out[3::4] = bytearray(0 if g == clear[1] else 255 for g in grey)
    return out


def places(size, to):
    """For each dot of the small picture: from where to where it reaches in the large one."""
    return [(i * size / to, (i + 1) * size / to) for i in range(to)]


def shrink(p, width, height):
    """Each new dot is the mean of what lies under it. Never makes a picture larger."""
    width, height = min(width, p.width), min(height, p.height)
    if (width, height) == (p.width, p.height):
        return p
    spans = [(int(a), a - int(a), min(int(b), p.width), b - int(b)) for a, b in places(p.width, width)]
    lines = []
    for row in p.rows:
        alpha = row[3::4]
        line = []
        for c in range(4):
            # Colours count as much as they are seen, or a clear edge would darken.
            one = alpha if c == 3 else [v * a for v, a in zip(row[c::4], alpha)]
            sums = [0, *itertools.accumulate(one), 0]
            one = [*one, 0]
            line.append([sums[b] + fb * one[b] - sums[a] - fa * one[a] for a, fa, b, fb in spans])
        lines.append(line)
    rows, across = [], p.width / width
    for a, b in places(p.height, height):
        total = None
        y = int(a)
        while y < b - 1e-9 and y < p.height:
            part = min(b, y + 1) - max(a, y)
            line = lines[y]
            total = [[v * part for v in c] for c in line] if total is None else [[t + v * part for t, v in zip(tc, c)] for tc, c in zip(total, line)]
            y += 1
        area = across * (b - a)
        out = bytearray(width * 4)
        for c in range(3):
            out[c::4] = bytes(min(255, int(v / s + 0.5)) if s > 1e-6 else 0 for v, s in zip(total[c], total[3]))
        out[3::4] = bytes(min(255, int(s / area + 0.5)) for s in total[3])
        rows.append(out)
    return Png(width, height, rows, p.notes)


def write(p, path):
    solid = all(min(row[3::4]) == 255 for row in p.rows)
    step, body, above = 3 if solid else 4, bytearray(), None
    for whole in p.rows:
        row = whole
        if solid:
            row = bytearray(p.width * 3)
            for c in range(3):
                row[c::3] = whole[c::4]
        above = above or bytearray(len(row))
        left = bytes(step) + row[:-step]
        ways = [(1, bytes((v - l) & 255 for v, l in zip(row, left))), (2, bytes((v - u) & 255 for v, u in zip(row, above)))]
        kind, best = min(ways, key=lambda way: sum(min(v, 256 - v) for v in way[1]))
        body += bytes([kind]) + best
        above = row

    def part(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(SIGN + part(b"IHDR", struct.pack(">IIBBBBB", p.width, p.height, 8, 2 if solid else 6, 0, 0, 0)) + b"".join(part(k, d) for k, d in p.notes)
                     + part(b"IDAT", zlib.compress(bytes(body), 9)) + part(b"IEND", b""))


def small(path, width, height, keep):
    """The picture at most so large. Shrinking takes some seconds, so the result stays in the folder `keep`."""
    path = pathlib.Path(path)
    kept = pathlib.Path(keep) / f"{hashlib.sha256(path.read_bytes()).hexdigest()[:20]}-{width}x{height}.png"
    if not kept.is_file():
        write(shrink(read(path), width, height), kept)
    return read(kept)
