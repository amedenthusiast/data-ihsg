"""Assemble the GitHub Pages site from the validated IDX snapshot branch."""
import gzip
import json
import os
from pathlib import Path
import shutil
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / ".pages-snapshot"
SNAPSHOT_FILES = (
    "dashboard.json.gz",
    "details.json.gz",
    "market.json",
    "summary.json.gz",
    "workbook-screener.json.gz",
)


def main():
    output = ROOT / "site"
    if output.exists():
        raise SystemExit("The site directory already exists. Use a fresh checkout.")

    with tempfile.TemporaryDirectory(prefix=".pages-", dir=ROOT) as scratch:
        staged = Path(scratch) / "site"
        staged.mkdir()
        for name in ("index.html", "presets.json"):
            shutil.copyfile(ROOT / name, staged / name)
        for name in SNAPSHOT_FILES:
            source = SNAPSHOT / name
            if not source.is_file() or source.is_symlink():
                raise SystemExit(f"Missing or invalid snapshot file: {name}")
            path = staged / name
            shutil.copyfile(source, path)
            opener = gzip.open if path.suffix == ".gz" else open
            with opener(path, "rt", encoding="utf-8") as stream:
                json.load(stream)
        (staged / "ai-config.json").write_text(
            json.dumps({"endpoint": os.environ.get("ASSESSMENT_ENDPOINT", "")}) + "\n",
            encoding="utf-8",
        )
        staged.rename(output)
    print("Assembled GitHub Pages from idx-data-snapshots.")


if __name__ == "__main__":
    main()
