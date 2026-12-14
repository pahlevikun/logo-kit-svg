import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "scripts" / "family_audit.py"

ICON = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
    '<rect width="512" height="512" fill="#14110d"/>'
    '<circle cx="256" cy="256" r="96" fill="#B2A994"/></svg>'
)


def _make_repo(base: Path, name: str) -> Path:
    repo = base / name
    (repo / "assets").mkdir(parents=True)
    (repo / "README.md").write_text(f"# {name}\n", encoding="utf-8")
    (repo / "assets" / "icon-only-light.svg").write_text(ICON, encoding="utf-8")
    (repo / "assets" / "brand-tokens.json").write_text(
        '{"bg": "#14110d", "accent": "#98585C"}', encoding="utf-8"
    )
    return repo


class FamilyAuditTest(unittest.TestCase):
    def test_reports_local_remote_and_lockup_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = _make_repo(tmp_path, "demo")
            site_icon = tmp_path / "site.svg"
            site_icon.write_text(ICON, encoding="utf-8")
            roster = {
                "family": "Test Family",
                "products": [
                    {"id": "demo", "name": "Demo", "repo": str(repo), "site_icon": str(site_icon)},
                    {"id": "remote", "name": "Remote", "repo": "git@github.com:org/remote.git"},
                    {"id": "gone", "name": "Gone", "repo": str(tmp_path / "nope")},
                ],
            }
            roster_path = tmp_path / "roster.json"
            roster_path.write_text(json.dumps(roster), encoding="utf-8")
            out_md = tmp_path / "audit.md"
            out_json = tmp_path / "audit.json"

            proc = subprocess.run(
                [sys.executable, str(AUDIT), "--roster", str(roster_path),
                 "--out-md", str(out_md), "--out-json", str(out_json)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)

            report = json.loads(out_json.read_text(encoding="utf-8"))
            by_id = {p["id"]: p for p in report["products"]}
            self.assertEqual(by_id["demo"]["status"], "local")
            self.assertEqual(by_id["demo"]["readme_title"], "demo")
            self.assertEqual(by_id["demo"]["token_colors"]["bg"], "#14110d")
            self.assertEqual(by_id["demo"]["lockup_coverage"], 1)
            self.assertIn("wordmark-dark.svg", by_id["demo"]["lockup_missing"])
            self.assertIn("#14110d", by_id["demo"]["site_icon_palette"])
            self.assertEqual(by_id["remote"]["status"], "remote_only")
            self.assertEqual(by_id["gone"]["status"], "missing")
            self.assertIn("remote", proc.stderr)

            md = out_md.read_text(encoding="utf-8")
            self.assertIn("1/24", md)
            self.assertIn("remote-only", md)


if __name__ == "__main__":
    unittest.main()
