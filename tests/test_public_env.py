import subprocess
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from going_concern import load_firm


class PublicEnvironmentTests(unittest.TestCase):
    @unittest.skipUnless(find_spec("hatchling"), "wheel build requires Hatchling")
    def test_wheel_contains_public_firms(self):
        project = Path(__file__).resolve().parents[1]
        expected = {f"firms/corner_shop_{i:02d}.json" for i in range(1, 101)}
        with TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-build-isolation",
                            "--no-deps", "--no-index", "--no-cache-dir", "--wheel-dir", tmp,
                            str(project)], cwd=tmp, check=True, capture_output=True)
            wheel, = Path(tmp).glob("*.whl")
            with ZipFile(wheel) as archive:
                self.assertEqual({p for p in archive.namelist() if p.startswith("firms/")}, expected)

    def test_public_firms(self):
        firms = [load_firm(i) for i in range(1, 101)]
        self.assertEqual({firm.tier for firm in firms}, {1})
        self.assertEqual(len({firm.seed for firm in firms}), 100)
