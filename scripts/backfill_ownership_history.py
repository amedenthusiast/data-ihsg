"""Restore monthly ownership history from already validated snapshot commits."""
import gzip
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_data import load_snapshot, store_snapshot
from ownership_history import remember_classification, remember_shareholders, remember_types


def main(snapshot):
    collectors = {
        "dashboard.json.gz": remember_shareholders,
        "details.json.gz": remember_classification,
        "summary.json.gz": remember_types,
    }
    for name, collect in collectors.items():
        target = snapshot / name
        current = load_snapshot(target, {})
        versions = subprocess.check_output(
            ["git", "log", "--reverse", "--format=%H", "--", name], cwd=snapshot, text=True,
        ).splitlines()
        for sha in versions:
            blob = subprocess.check_output(["git", "show", f"{sha}:{name}"], cwd=snapshot)
            collect(json.loads(gzip.decompress(blob)), current)
        collect(current)
        store_snapshot(target, current)
        print(f"{name}: restored history from {len(versions)} validated versions")
        for source, history in current.get("ownershipHistory", {}).items():
            print(f"  {source}: {', '.join(sorted(history))}")
        for source in ("typeHistory", "investorHistory"):
            if source in current:
                print(f"  {source}: {', '.join(sorted(current[source]))}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
