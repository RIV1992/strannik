#!/usr/bin/env python3
"""Check both packages without executing the bundled calculator."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = {"en": Path("skills/strannik"), "ru": Path("locales/ru/skills/strannik")}
PRIVATE = re.compile(
    r"sandbox:/|/(?:workspace|Users|mnt/data|home/[^/\s]+)/|"
    r"\blibfile[_-]|\bfile_[a-f0-9]{16,}|\bskill-[a-f0-9]{24,}|"
    r"https?://chatgpt\.com/(?:library|space)|\b(?:github_pat_|ghp_)[\w]{20,}"
)
MAX_WORDS = 702


def require(condition, message):
    if not condition:
        raise ValueError(message)


def paths(root):
    listing = json.loads((root / "scripts/manifest.json").read_text(encoding="utf-8"))
    require(isinstance(listing, list) and listing, "Expected a manifest array")
    for item in listing:
        p = Path(item)
        require(not p.is_absolute() and ".." not in p.parts and item == p.as_posix(),
                f"Unsafe package path {item!r}")
    require(len(listing) == len(set(listing)), "Duplicate in manifest")
    return listing


def local_links(file, body, boundary):
    for href in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", body):
        target = urlsplit(href)
        if target.scheme == "https" and target.netloc:
            continue
        require(not target.scheme and not target.netloc, f"{file} unsupported link {href}")
        resolved = (file.parent / unquote(target.path)).resolve()
        require(resolved.is_relative_to(boundary.resolve()) and resolved.exists(),
                f"{file} unresolved or external path {href}")


def read_package(folder, listing):
    require(folder.is_dir() and not folder.is_symlink(), f"Missing or linked root {folder}")
    members = set()
    for path in folder.rglob("*"):
        require(not path.is_symlink(), f"Linked member {path}")
        if path.is_file() and "__pycache__" not in path.relative_to(folder).parts:
            members.add(path.relative_to(folder).as_posix())
    require(members == set(listing), f"Check manifest {folder}: {members ^ set(listing)}")
    files = {}
    for item in listing:
        path = folder / item
        content = path.read_text(encoding="utf-8")
        require(content.strip() and not PRIVATE.search(unquote(content)), f"Review {path}")
        if item.endswith(".md"):
            local_links(path, content, folder)
        files[item] = content
    core = files["SKILL.md"]
    header = re.match(r'^---\nname: strannik\ndescription: (".*")\n---\n', core)
    require(header is not None, f"Bad frontmatter in {folder}")
    description = json.loads(header[1])
    require(isinstance(description, str) and 1 <= len(description) <= 1024, "Bad description")
    require(len(core.split()) <= MAX_WORDS, f"Core word budget exceeded in {folder}")
    require(all(f"({item})" in core for item in listing if item.startswith(("references/", "scripts/"))),
            f"Missing reference in {folder}/SKILL.md")
    require(all(token in core for token in ("DRAFT", "BLOCK", "REVIEW")), "Missing decision")
    interface = files["agents/openai.yaml"].splitlines()
    require(interface[0] == "interface:" and len(interface) == 4, "Bad interface")
    for line, key in zip(interface[1:], ("display_name", "short_description", "default_prompt")):
        prefix = f"  {key}: "
        require(line.startswith(prefix), f"Bad field {key}")
        value = json.loads(line[len(prefix):])
        require(isinstance(value, str) and value.strip(), f"Empty {key}")
        if key == "short_description":
            require(25 <= len(value) <= 64, "Bad blurb length")
        if key == "default_prompt":
            require("$strannik" in value, "Invocation missing")
    return files


def validate(root=ROOT, tag=None):
    version = (root / "VERSION").read_text().strip()
    require(re.fullmatch(r"\d+\.\d+\.\d+", version), "Bad VERSION")
    require(tag in (None, version, f"v{version}"), "Tag differs from VERSION")
    listing = paths(root)
    packages = {}
    for lang, path in FOLDERS.items():
        folder = root / path
        require(folder.resolve() == folder.absolute(), f"Linked package path {folder}")
        packages[lang] = read_package(folder, listing)
    en, ru = packages["en"], packages["ru"]
    license_file = root / "LICENSE"
    require(license_file.is_file() and not license_file.is_symlink(), "Missing or linked LICENSE")
    license_text = license_file.read_text(encoding="utf-8")
    require(license_text.startswith("MIT License\n") and
            license_text == en["LICENSE"] == ru["LICENSE"], "License drift")
    for lang, pkg in packages.items():
        core = pkg["SKILL.md"]
        require(f"**{version} · " in core, f"Core version drift in {lang}")
        require("(CHANGELOG.md)" in core, f"Missing changelog link in {lang}")
        latest = re.search(r"^## (\S+) ", pkg["CHANGELOG.md"], re.MULTILINE)
        require(latest and latest[1] == version, f"Changelog version drift in {lang}")
    for item in listing:
        if item.startswith("scripts/"):
            require(en[item] == ru[item], f"Tool drift in {item}")
        if item.startswith("references/"):
            codes = [sorted(re.findall(r"(?<!\x60)\x60([A-Za-z_][A-Za-z_.0-9]*)\x60", pkg[item]))
                     for pkg in (en, ru)]
            require(codes[0] == codes[1], f"Different technical terms in {item}")
    for name in ("README.md", "README.ru.md", "CHANGELOG.md"):
        require(version in (root / name).read_text(encoding="utf-8"), f"Version in {name}")
    for file in root.rglob("*.md"):
        if any(part in (".git", ".wingbox", "dist", ".venv") for part in file.relative_to(root).parts):
            continue
        text = file.read_text(encoding="utf-8")
        require(not PRIVATE.search(unquote(text)), f"Private reference in {file}")
        local_links(file, text, root)
    return version, listing, packages


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-tag")
    args = parser.parse_args()
    version, listing, data = validate(tag=args.release_tag)
    print(f"v{version} | {len(listing)} files per package")
    for lang, package in data.items():
        print(f"{lang} | {len(package['SKILL.md'].split())} core words")
