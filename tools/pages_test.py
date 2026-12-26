"""Tests of tools/pages.py with made-up libraries: python tools/pages_test.py"""
import io, pathlib, struct, subprocess, sys, tempfile, unittest, zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pages

CODE = (pages.LOAD, 5, 0, 0, 0x500, 0x500, 0x4000)
DATA = (pages.LOAD, 6, 0x500, 0x4500, 0x100, 0x3000, 0x4000)


def elf(*parts, bits=2):
    """Kind, flags, place in the file, place in memory, length in the file, length in memory, alignment."""
    head = b"\x7fELF" + bytes([bits, 1, 1]) + bytes(9)
    head += struct.pack("<HHIQQQIHHHHHH", 3, 183, 1, 0, 64, 0, 0, 64, 56, len(parts), 0, 0, 0)
    return head + b"".join(struct.pack("<IIQQQQQQ", k, f, o, v, v, a, b, c) for k, f, o, v, a, b, c in parts)


def apk(data, at, way=zipfile.ZIP_STORED):
    """An .apk whose library begins at `at`."""
    file, name = io.BytesIO(), "lib/arm64-v8a/libapp.so"
    entry = zipfile.ZipInfo(name)
    entry.compress_type = way
    entry.extra = struct.pack("<HH", 0xD935, at - 30 - len(name) - 4) + bytes(at - 30 - len(name) - 4)
    with zipfile.ZipFile(file, "w") as pack:
        pack.writestr(entry, data)
    return file.getvalue()


class Pages(unittest.TestCase):
    def test_right(self):
        self.assertEqual(pages.library(elf(CODE, DATA)), [])
        self.assertEqual(pages.library(elf(CODE[:-1] + (0x10000,))), [])

    def test_small_pages(self):
        self.assertIn("segment 2 is aligned to 0x1000", pages.library(elf(CODE, DATA[:-1] + (0x1000,)))[0])

    def test_another_place_in_the_page(self):
        self.assertIn("not the same place", pages.library(elf((pages.LOAD, 5, 0x500, 0x5500, 1, 1, 0x4000)))[0])

    def test_read_only_part(self):
        def ends(size):
            return pages.library(elf(CODE, DATA, (pages.RELRO, 4, 0x500, 0x4500, 0x100, size, 1)))
        self.assertIn("ends at 0x5500", ends(0x1000)[0])
        self.assertEqual(ends(0x3000), [])   # all of its segment
        wide = (pages.LOAD, 6, 0x500, 0x4500, 0x100, 0x9000, 0x4000)
        self.assertEqual(pages.library(elf(wide, (pages.RELRO, 4, 0x500, 0x4500, 0x100, 0x3B00, 1))), [])   # to the end of a page

    def test_no_library(self):
        for data in (b"", b"hello", elf(CODE)[:80], elf()):
            self.assertTrue(pages.library(data))
        self.assertIsNone(pages.library(elf(CODE, bits=1)))

    def test_place_in_the_apk(self):
        good = elf(CODE, DATA)
        self.assertEqual(pages.look("a", apk(good, 0x4000))[0][1], [])
        self.assertIn("begins at 0x1000", pages.look("a", apk(good, 0x1000))[0][1][0])
        self.assertIn("compressed", pages.look("a", apk(good, 0x4000, zipfile.ZIP_DEFLATED))[0][1][0])

    def test_program(self):
        with tempfile.TemporaryDirectory() as folder:
            for at, code in ((0x4000, 0), (0x1000, 1)):
                file = pathlib.Path(folder) / f"{at}.apk"
                file.write_bytes(apk(elf(CODE, DATA), at))
                done = subprocess.run([sys.executable, "-I", pages.__file__, file], capture_output=True, text=True)
                self.assertEqual(done.returncode, code, done.stderr)


if __name__ == "__main__":
    unittest.main()
