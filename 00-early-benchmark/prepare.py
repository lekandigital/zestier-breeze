#!/usr/bin/env python3
"""Create a clean Aero glass benchmark entry folder."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tarfile
import tempfile
import zlib


THREE_VERSION = "0.180.0"
SOURCE_FILES = {
    "reference.png": "references/reference.png",
    "reference-images/e7-glass-pill-search-bar.png":
        "references/e7-glass-pill-search-bar.png",
    "aero-bg.png": "assets/aero-bg.png",
}
THREE_FILES = ("LICENSE", "build/three.module.js", "build/three.core.js")


def png_chunk(name, content):
    return (struct.pack(">I", len(content)) + name + content +
            struct.pack(">I", zlib.crc32(name + content)))


def checkerboard(path):
    width, height, tile = 1535, 1024, 24
    rows = [b"\0" + bytes(62 if ((x // tile) + parity) % 2 else 213
                         for x in range(width)) for parity in range(2)]
    pixels = b"".join(rows[(y // tile) % 2] for y in range(height))
    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header) +
                     png_chunk(b"IDAT", zlib.compress(pixels, 9)) +
                     png_chunk(b"IEND", b""))


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def prepare(source, starter, supplied_checker):
    for relative in SOURCE_FILES:
        if not (source / relative).is_file():
            raise FileNotFoundError(source / relative)
    if supplied_checker and not supplied_checker.is_file():
        raise FileNotFoundError(supplied_checker)

    with tempfile.TemporaryDirectory(prefix="aero-three-") as package_dir:
        subprocess.run(["npm", "pack", f"three@{THREE_VERSION}", "--silent",
                        "--pack-destination", package_dir], check=True,
                       stdout=subprocess.DEVNULL)
        package_path = Path(package_dir) / f"three-{THREE_VERSION}.tgz"
        with tarfile.open(package_path) as package:
            manifest = json.load(package.extractfile("package/package.json"))
            if manifest["version"] != THREE_VERSION:
                raise ValueError("Unexpected Three.js package version")

            starter.mkdir(parents=True, exist_ok=False)
            for original, relative in SOURCE_FILES.items():
                target = starter / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / original, target)

            checker_path = starter / "assets/checkerboard.png"
            if supplied_checker:
                shutil.copyfile(supplied_checker, checker_path)
            else:
                checkerboard(checker_path)

            vendor = starter / "vendor/three"
            vendor.mkdir(parents=True)
            for relative in THREE_FILES:
                target = vendor / Path(relative).name
                target.write_bytes(package.extractfile(f"package/{relative}").read())

    files = sorted(path for path in starter.rglob("*") if path.is_file())
    return {
        "three": THREE_VERSION,
        "checkerboard": "supplied PNG" if supplied_checker else "generated, 24 px tiles",
        "sha256": {str(path.relative_to(starter)): sha256(path) for path in files},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_public", type=Path)
    parser.add_argument("starter", type=Path)
    parser.add_argument("--checkerboard", type=Path, help="Use a supplied PNG")
    args = parser.parse_args()
    if args.starter.exists():
        parser.error(f"starter already exists: {args.starter}")
    print(json.dumps(prepare(args.source_public, args.starter, args.checkerboard), indent=2))


if __name__ == "__main__":
    main()
