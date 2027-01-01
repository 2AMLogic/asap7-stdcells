"""Supply ERC replay and layout drift controls. Run under klt's interpreter.

    python3 -I verification/erc/test_erc.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from klayout import db

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from klt_helper import save_opts
from regression_cases import LIBRARY_TOP

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def instances(path, top):
    lay = db.Layout()
    lay.read(str(path))
    return {inst.cell.name for inst in lay.cell(top).each_inst()}


def check(root):
    return subprocess.run([sys.executable, "-I", "verification/erc/run_erc.py", "--check"],
                          cwd=root, capture_output=True, text=True, check=False)


class SupplyERC(unittest.TestCase):
    def test_checked_top_covers_item_2(self):
        library = HERE.parent / "library" / f"{LIBRARY_TOP}.gds"
        self.assertEqual(instances(HERE / "erc.gds", "ERC_STRUCTURE"), instances(library, LIBRARY_TOP))

    def test_rebuild_and_replay_all_four_reports(self):
        result = check(REPO)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_m1_drift_with_unchanged_erc_input_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            verification = root / "verification"
            shutil.copytree(HERE, verification / "erc")
            for name in ("cells.json", "regression_cases.py", "klt_interp.py", "klt_helper.py"):
                shutil.copy2(HERE.parent / name, verification)
            shutil.copytree(REPO / "layout", root / "layout")

            # Shorten the scan flop's bottom M1 rail by one DBU in a private copy.
            cell = Path("layout/SDFHQNx1_A7S_75t_R.gds")
            lay = db.Layout()
            lay.read(str(root / cell))
            rail = next(s for s in lay.top_cell().shapes(lay.layer(19, 0)).each() if s.bbox().bottom < 0)
            box = rail.box
            box.right -= 1
            rail.box = box
            opt = save_opts()
            opt.gds2_libname = lay.top_cell().name
            lay.write(str(root / cell), opt)

            result = check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("erc.gds differs from the rebuild", result.stderr)
            for name in ("erc.gds", "erc.json"):
                self.assertEqual((verification / "erc" / name).read_bytes(), (HERE / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
