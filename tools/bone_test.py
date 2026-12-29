"""Tests of tools/bone.py and tools/doctor.py: python tools/bone_test.py"""
import contextlib, os, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bone, doctor


@contextlib.contextmanager
def inside(folder):
    """contextlib.chdir, which Apple's Python does not have."""
    before = os.getcwd()
    os.chdir(folder)
    try:
        yield
    finally:
        os.chdir(before)


class Bone(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.at = pathlib.Path(folder.name).resolve()

    def app(self, name):
        (self.at / name).mkdir()
        for file in ("package.blood", "Info.plist"):
            (self.at / name / file).write_text("")
        return self.at / name

    def test_which_app(self):
        mine, other = self.app("mine"), self.app("other")
        (mine / "deep").mkdir()
        with inside(mine / "deep"):
            words = ["-k", "a tap"]
            self.assertEqual(bone.take_app(words), mine)
            self.assertEqual(words, ["-k", "a tap"])
            words = ["../../other", "-k"]
            self.assertEqual(bone.take_app(words), other)
            self.assertEqual(words, ["-k"])
            words = ["--no-open", "../../other"]
            self.assertEqual(bone.take_app(words), other)
            self.assertEqual(words, ["--no-open"])
            words = ["-k", "../../other"]
            self.assertEqual(bone.take_app(words), mine)
            self.assertEqual(words, ["-k", "../../other"])
            with self.assertRaises(SystemExit):
                bone.take_app(["../nothing"])
        with inside(self.at), self.assertRaises(SystemExit):
            bone.take_app([])

    def test_framework_stays_as_it_was(self):
        root, bone.ROOT = bone.ROOT, self.at
        self.addCleanup(setattr, bone, "ROOT", root)
        file = self.at / "package.lock"
        file.write_bytes(b"old")

        def work():
            file.write_bytes(b"new")
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            bone.kept(work)
        self.assertEqual(file.read_bytes(), b"old")

    def test_newest(self):
        self.assertIsNone(doctor.newest(self.at / "none"))
        for name in ("9.0.0", "28.2.13676358", "28.0.1", "notes"):
            (self.at / name).mkdir()
        self.assertEqual(doctor.newest(self.at).name, "28.2.13676358")


if __name__ == "__main__":
    unittest.main()
