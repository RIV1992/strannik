"""Exercise the examples and distribution boundaries of both language packages."""
import hashlib
import json
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from package import build
from validate import FOLDERS, local_links, paths, read_package, validate


class ReleaseTests(unittest.TestCase):
    def test_examples_are_executable_and_equivalent(self):
        plans = []
        for folder in FOLDERS.values():
            check = runpy.run_path(str(ROOT / folder / "scripts/check_day.py"))["check"]
            text = (ROOT / folder / "references/route.md").read_text(encoding="utf-8")
            sample = json.loads(re.search(r"\x60{3}json\n(.*?)\n\x60{3}", text, re.S)[1])
            plans.append(sample)
            self.assertEqual(check(sample)["end"], "12:40")
            for walk, status in ((35, "FITS"), (36, "MISSED"), (None, "INCOMPLETE")):
                variant = {**sample, "stops": [sample["stops"][0], dict(sample["stops"][1], walk=walk)]}
                self.assertEqual(check(variant)["status"], status)
        self.assertEqual(*plans)

    def test_screening_queue(self):
        plan = json.loads((ROOT / "examples/day.json").read_text())
        for folder in FOLDERS.values():
            check = runpy.run_path(str(ROOT / folder / "scripts/check_day.py"))["check"]
            self.assertEqual(check(plan)["end"], "10:55")
            for delay, expected in ((2, 1), (3, 0), (4, -1), (None, None)):
                with self.subTest(delay=delay, package=str(folder)):
                    variant = {**plan, "stops": [dict(plan["stops"][0], queue=delay)]}
                    result = check(variant)
                    if expected is None:
                        self.assertEqual(result["status"], "INCOMPLETE")
                    else:
                        self.assertEqual(result["rows"][0]["slack_min"]["entry"], expected)
                        self.assertEqual(result["status"], "FITS" if expected >= 0 else "MISSED")
            with self.assertRaises(ValueError):
                check({**plan, "stops": [dict(plan["stops"][0], queue=-1)]})

    def test_package_rejects_unexpected_files_and_bad_links(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "strannik"
            shutil.copytree(ROOT / FOLDERS["en"], folder)
            (folder / "notes.md").write_text("extra file")
            with self.assertRaisesRegex(ValueError, "manifest"):
                read_package(folder, paths(ROOT))
            for link in ("outside", "../strannik/../../outside", "%2e%2e/strannik/../../outside"):
                with self.assertRaises(ValueError):
                    local_links(folder / "SKILL.md", f"[bad]({link})", folder)

    def test_license_must_ship_in_both_languages(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve()
            for item in ("VERSION", "LICENSE"):
                shutil.copyfile(ROOT / item, root / item)
            (root / "scripts").mkdir()
            shutil.copyfile(ROOT / "scripts/manifest.json", root / "scripts/manifest.json")
            for folder in FOLDERS.values():
                shutil.copytree(ROOT / folder, root / folder)
            (root / FOLDERS["ru"] / "LICENSE").write_text("wrong license")
            with self.assertRaisesRegex(ValueError, "License drift"):
                validate(root=root)

    def test_versions(self):
        version = (ROOT / "VERSION").read_text().strip()
        for tag in (version, "v" + version):
            validate(tag=tag)
        for tag in ("v999.999.999", "vv" + version, version + "-rc1", ""):
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError, "Tag"):
                validate(tag=tag)

    def test_archives_are_reproducible_complete_and_portable(self):
        with tempfile.TemporaryDirectory() as temp:
            dist = Path(temp)
            build(dist)
            first = {p.name: p.read_bytes() for p in dist.iterdir()}
            build(dist)
            self.assertEqual(first, {p.name: p.read_bytes() for p in dist.iterdir()})
            version, listing, _ = validate()
            sums = (dist / "SHA256SUMS").read_text().splitlines()
            self.assertEqual(len(sums), 2)
            for lang, folder in FOLDERS.items():
                filename = f"strannik-{lang}-v{version}.zip"
                digest = hashlib.sha256(first[filename]).hexdigest()
                self.assertIn(f"{digest}  {filename}", sums)
                expected = {f"strannik/{f}": ROOT / folder / f for f in listing}
                self.assertIn("strannik/LICENSE", expected)
                expected["strannik/LICENSE"] = ROOT / "LICENSE"
                with ZipFile(dist / filename) as archive:
                    self.assertEqual(archive.namelist(), sorted(expected))
                    for key, file in expected.items():
                        self.assertEqual(archive.read(key), file.read_text(encoding="utf-8").encode())

    def test_extracted_packages_can_review_the_same_cut_offline(self):
        version, listing, _ = validate()
        blocks = (ROOT / "examples/shorten.json").read_bytes()
        with tempfile.TemporaryDirectory() as temp:
            dist = Path(temp)
            build(dist)
            for lang in FOLDERS:
                with self.subTest(lang=lang):
                    with ZipFile(dist / f"strannik-{lang}-v{version}.zip") as archive:
                        self.assertEqual(archive.namelist(), sorted(f"strannik/{f}" for f in listing))
                        archive.extractall(dist / lang)
                    package = dist / lang / "strannik"
                    result = subprocess.run(
                        [sys.executable, "-I", "-B", "scripts/read_guide.py", "route",
                         "--skip", "cross", "--skip", "shed", "--joins", "--nearest"],
                        cwd=package, input=blocks, capture_output=True, timeout=10, check=True,
                    )
                    join, = json.loads(result.stdout)
                    self.assertIsNone(join["before"]["route"])
                    self.assertEqual(join["nearest_before"]["section"], "fork")
                    self.assertIsNone(join["nearest_after"])

    def test_extracted_calculators_stop_at_an_uncertain_ticket(self):
        plan = json.loads((ROOT / "examples/day.json").read_text())
        plan["stops"][0]["fixed"] = "unknown"
        with tempfile.TemporaryDirectory() as temp:
            dist = Path(temp)
            build(dist)
            for lang in FOLDERS:
                with self.subTest(lang=lang):
                    archive, = dist.glob(f"strannik-{lang}-*.zip")
                    with ZipFile(archive) as package:
                        package.extractall(dist / lang)
                    result = subprocess.run(
                        [sys.executable, "-I", "-B", "scripts/check_day.py", "--bounds"],
                        cwd=dist / lang / "strannik", input=json.dumps(plan),
                        capture_output=True, timeout=10, text=True,
                    )
                    self.assertEqual(result.returncode, 1, result.stderr)
                    answer = json.loads(result.stdout)
                    self.assertEqual(answer["status"], "INCOMPLETE")
                    self.assertEqual(answer["rows"][0]["bounds"]["fixed_window"], ["10:29", "10:40"])
                    self.assertNotIn("end", answer)

    def test_artwork_and_relative_paths_in_readmes(self):
        for lang, page in (("ru", "README.ru.md"), ("en", "README.md")):
            body = (ROOT / page).read_text(encoding="utf-8")
            images = re.findall(r'\b(?:src|srcset)="([^"]+)"', body)
            expected = {f"docs/strannik/{lang}/{figure}{layout}.png"
                        for figure in ("cover", "process", "timing")
                        for layout in ("", "-mobile")}
            self.assertEqual(set(images), expected)
            for path in expected:
                asset = ROOT / path
                self.assertTrue(asset.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
                svg = ROOT / "docs/strannik/artwork" / f"{asset.stem}-{lang}.svg"
                self.assertTrue(svg.is_file(), svg)
            for path in re.findall(r"^python3 (\S+\.py)", body, flags=re.M):
                self.assertTrue((ROOT / path).is_file(), path)
            manifesto = "MANIFESTO.ru.md" if lang == "ru" else "MANIFESTO.md"
            self.assertIn(f"({manifesto})", body)
