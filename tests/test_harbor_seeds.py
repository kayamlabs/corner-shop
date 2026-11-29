import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from going_concern import load_firm


class HarborSeedTests(unittest.TestCase):
    def test_generated_tasks(self):
        builder = Path(__file__).resolve().parents[1] / "environments/harbor/build.py"
        cases = [
            ([], list(range(1, 101))),
            (["--seed", "7"], [8]),
            (["--seed", "100"], [1]),
            (["--seed", "7", "--firms", "42"], [42]),
            (["--seed", "7", "--firms"], []),
        ]
        with TemporaryDirectory() as tmp:
            dataset = Path(tmp) / "dataset"
            for args, expected in cases:
                with self.subTest(args=args):
                    subprocess.run([sys.executable, str(builder), "--out", str(dataset), *args],
                                   cwd=tmp, check=True, stdout=subprocess.DEVNULL)
                    names = [f"corner-shop-firm-{firm:03d}" for firm in expected]
                    self.assertEqual(sorted(p.name for p in dataset.iterdir()), names)
                    for name, firm in zip(names, expected):
                        for part in ("environment", "tests"):
                            config = json.loads((dataset / name / part / "firm.json").read_text())
                            self.assertEqual(config, load_firm(firm).to_dict())
