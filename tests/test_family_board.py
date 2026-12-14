import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "scripts" / "family_board.py"
MARK = ROOT / "examples" / "logo-kit-svg" / "kit" / "concepts" / "a-orbit-shipped.svg"


class FamilyBoardTest(unittest.TestCase):
    def test_board_inlines_marks_and_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "family-board.svg"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(BOARD),
                    str(MARK),
                    str(MARK),
                    "--names",
                    "One",
                    "Two",
                    "--title",
                    "Test Family",
                    "-o",
                    str(out),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            text = out.read_text(encoding="utf-8")
            self.assertNotIn('<image href="', text)
            self.assertIn("Test Family", text)
            self.assertIn(">One<", text)
            self.assertIn(">Two<", text)
            self.assertEqual(text.count("<svg x="), 2)

    def test_missing_mark_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "board.svg"
            proc = subprocess.run(
                [sys.executable, str(BOARD), str(Path(tmp) / "nope.svg"), "-o", str(out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
