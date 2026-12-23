#!/usr/bin/env python3
"""Make deterministic single-folder archives from the validated installable files."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from validate import ROOT, validate


def build(destination: Path):
    version, listing, packages = validate()
    destination.mkdir(parents=True, exist_ok=True)
    records = []
    for lang, package in packages.items():
        name = f"strannik-{lang}-v{version}.zip"
        file = destination / name
        entries = {item: package[item].encode("utf-8") for item in listing}
        if (ROOT / "LICENSE").is_file():
            if (ROOT / "LICENSE").is_symlink():
                raise ValueError("Linked license file")
            entries["LICENSE"] = (ROOT / "LICENSE").read_bytes()
        with ZipFile(file, "w") as archive:
            for item, content in sorted(entries.items()):
                entry = ZipInfo(f"strannik/{item}", (1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, content, compress_type=ZIP_DEFLATED, compresslevel=9)
        records.append(f"{sha256(file.read_bytes()).hexdigest()}  {name}\n")
    (destination / "SHA256SUMS").write_bytes("".join(records).encode("ascii"))


if __name__ == "__main__":
    build(ROOT / "dist")
    print((ROOT / "dist/SHA256SUMS").read_text(), end="")
