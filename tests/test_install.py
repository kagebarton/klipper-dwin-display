"""install.sh on stand-ins for a Klipper and a Kalico checkout, and for one
switched from either to the other."""
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.engine = pathlib.Path(temp.name)
        self.extras = self.engine / "klippy" / "extras" / "dwin_display"
        self.plugins = self.engine / "klippy" / "plugins" / "dwin_display"
        self.extras.parent.mkdir(parents=True)
        self.marker = self.plugins.parent / "__init__.py"

    def install(self):
        subprocess.run(
            [ROOT / "install.sh", self.engine], check=True, capture_output=True)

    def to_kalico(self):
        self.marker.parent.mkdir(exist_ok=True)
        self.marker.touch()

    def linked(self):
        return [path for path in (self.extras, self.plugins) if path.is_symlink()]

    def test_klipper_then_kalico(self):
        self.install()
        self.assertEqual(self.linked(), [self.extras])
        self.to_kalico()
        self.install()
        self.assertEqual(self.linked(), [self.plugins])

    def test_kalico_then_klipper(self):
        self.to_kalico()
        self.install()
        self.assertEqual(self.linked(), [self.plugins])
        # A switch of branch takes the tracked file and leaves the folder.
        self.marker.unlink()
        self.install()
        self.assertEqual(self.linked(), [self.extras])

    def test_a_folder_in_the_other_place_is_left_alone(self):
        self.to_kalico()
        self.extras.mkdir()
        self.install()
        self.assertTrue(self.extras.is_dir())


if __name__ == "__main__":
    unittest.main()
