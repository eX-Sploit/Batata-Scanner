"""Build an installable Batata Scanner ZIP from the addon manifest."""

import argparse
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[2]
ADDON_NAME = "Batata Scanner"
MANIFEST = f"{ADDON_NAME}.toc"
EXTRA_FILES = (
    "Assets/batata-scanner-icon.png",
    "LICENSE",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()

    manifest_text = (ROOT / MANIFEST).read_text(encoding="utf-8-sig")
    version = re.search(r"^## Version: ([0-9]+\.[0-9]+\.[0-9]+)$", manifest_text, re.MULTILINE)
    if version is None:
        parser.exit(1, f"{MANIFEST} must declare a major.minor.patch release version.\n")

    runtime_files = [
        line.replace("\\", "/")
        for line in map(str.strip, manifest_text.splitlines())
        if line and not line.startswith("#")
    ]
    release_files = dict.fromkeys((MANIFEST, *runtime_files, *EXTRA_FILES))
    for filename in release_files:
        source = ROOT / filename
        if Path(filename).is_absolute() or ".." in Path(filename).parts:
            parser.exit(1, f"Release file must use an addon-relative path: {filename}\n")
        if not source.resolve().is_relative_to(ROOT) or not source.is_file():
            parser.exit(1, f"Release file is missing or outside the addon: {filename}\n")

    args.output_directory.mkdir(parents=True, exist_ok=True)
    archive_path = args.output_directory / f"Batata-Scanner-v{version[1]}.zip"
    with ZipFile(archive_path, "w", compression=ZIP_DEFLATED) as archive:
        for filename in release_files:
            archive.write(ROOT / filename, f"{ADDON_NAME}/{filename}")
    print(archive_path.resolve())


if __name__ == "__main__":
    main()
