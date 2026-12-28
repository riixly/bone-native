"""A QR code for the terminal, written from ISO/IEC 18004: bytes only, level L, up to 106 of them (versions 1 to 5, which have a single block).

    python tools/qr.py bone-play:192.168.1.5:8378/ABCDEFGHIJKLMNOP"""
import sys

# For versions 1 to 5 at level L: bytes of data, and bytes that correct mistakes.
SIZES = [(19, 7), (34, 10), (55, 15), (80, 20), (108, 26)]


def times(a, b):
    """In the field of 256 numbers that the standard names."""
    out = 0
    while b:
        out ^= a if b & 1 else 0
        a = a << 1 ^ (0x11D if a & 128 else 0)
        b >>= 1
    return out


def fixes(data, count):
    """The remainder of the data by the generator, whose roots are 1, 2, 4 and so on."""
    by, root = [1], 1
    for _ in range(count):
        by = [a ^ times(b, root) for a, b in zip([*by, 0], [0, *by])]
        root = times(root, 2)
    rest = [*data, *[0] * count]
    for i in range(len(data)):
        head = rest[i]
        for k, x in enumerate(by):
            rest[i + k] ^= times(x, head)
    return rest[len(data):]


def picture(text):
    """Rows of True for dark."""
    raw = text.encode()
    version = next((i + 1 for i, (data, _) in enumerate(SIZES) if len(raw) + 2 <= data), 0)
    if not version:
        raise ValueError("too long for this code")
    room, more = SIZES[version - 1]
    bits = "0100" + f"{len(raw):08b}" + "".join(f"{b:08b}" for b in raw) + "0000"
    bits += "0" * (-len(bits) % 8)
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)][:room]
    data += [(0xEC, 0x11)[i % 2] for i in range(room - len(data))]
    stream = "".join(f"{b:08b}" for b in data + fixes(data, more))
    n = 17 + 4 * version
    dark, fixed = [[False] * n for _ in range(n)], [[False] * n for _ in range(n)]

    def put(y, x, on):
        if 0 <= y < n and 0 <= x < n:
            dark[y][x], fixed[y][x] = bool(on), True

    for y, x in ((3, 3), (3, n - 4), (n - 4, 3)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                put(y + dy, x + dx, max(abs(dy), abs(dx)) not in (2, 4))
    if version > 1:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                put(n - 7 + dy, n - 7 + dx, max(abs(dy), abs(dx)) != 1)
    for i in range(8, n - 8):
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)
    # Where the kind of the code goes, in two copies, the first bit first. With its place taken, the data flows around it.
    first = [(8, i) for i in (0, 1, 2, 3, 4, 5, 7, 8)] + [(i, 8) for i in (7, 5, 4, 3, 2, 1, 0)]
    second = [(n - 1 - i, 8) for i in range(7)] + [(8, n - 8 + i) for i in range(8)]
    for y, x in first + second:
        put(y, x, False)
    put(n - 8, 8, True)
    at, up, x = 0, True, n - 1
    while x > 0:
        x -= x == 6
        for y in (range(n - 1, -1, -1) if up else range(n)):
            for side in (x, x - 1):
                if not fixed[y][side]:
                    dark[y][side] = at < len(stream) and stream[at] == "1"
                    at += 1
        up, x = not up, x - 2

    masks = [lambda y, x: (y + x) % 2, lambda y, x: y % 2, lambda y, x: x % 3, lambda y, x: (y + x) % 3, lambda y, x: (y // 2 + x // 3) % 2,
             lambda y, x: y * x % 2 + y * x % 3, lambda y, x: (y * x % 2 + y * x % 3) % 2, lambda y, x: ((y + x) % 2 + y * x % 3) % 2]

    def whole(kind):
        out = [[dark[y][x] ^ (not fixed[y][x] and masks[kind](y, x) == 0) for x in range(n)] for y in range(n)]
        # Level L is 01.
        code = rest = 1 << 3 | kind
        for _ in range(10):
            rest = rest << 1 ^ (rest >> 9) * 0x537
        code = (code << 10 | rest) ^ 0x5412
        for places in (first, second):
            for i, (y, x) in enumerate(places):
                out[y][x] = bool(code >> (14 - i) & 1)
        return out

    def ugly(rows):
        """How hard it is to read: long lines, blocks, what looks like a corner, and more of one colour than of the other."""
        sum_ = 0
        for lines in (rows, [list(c) for c in zip(*rows)]):
            for line in lines:
                text_ = "".join("1" if d else "0" for d in line)
                run = 1
                for a, b in zip(text_, text_[1:] + "x"):
                    if a == b:
                        run += 1
                    else:
                        sum_ += run - 2 if run >= 5 else 0
                        run = 1
                sum_ += 40 * sum(text_[i:i + 11] in ("10111010000", "00001011101") for i in range(n - 10))
        sum_ += 3 * sum(rows[y][x] == rows[y][x + 1] == rows[y + 1][x] == rows[y + 1][x + 1] for y in range(n - 1) for x in range(n - 1))
        return sum_ + 10 * int(abs(sum(map(sum, rows)) * 100 / n / n - 50) // 5)

    return min((whole(kind) for kind in range(8)), key=ugly)


def draw(text):
    """Two rows in each line, black on white whatever the terminal looks like, with the empty edge that readers want."""
    rows = picture(text)
    edge = [False] * (len(rows) + 8)
    rows = [edge] * 4 + [[False] * 4 + row + [False] * 4 for row in rows] + [edge] * 4
    rows += [edge] * (len(rows) % 2)
    marks = {(False, False): " ", (True, True): "\u2588", (True, False): "\u2580", (False, True): "\u2584"}
    return "\n".join("\x1b[30;107m" + "".join(marks[pair] for pair in zip(a, b)) + "\x1b[0m" for a, b in zip(rows[::2], rows[1::2]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(draw(sys.argv[1]))
