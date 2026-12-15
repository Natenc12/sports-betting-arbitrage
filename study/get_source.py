"""Optional public download. Only this command uses the network. No account required."""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from study.archive import REVISION, inventory, sha256

BASE = f"https://huggingface.co/datasets/SmartStake/mlb-mainlines/resolve/{REVISION}"


def fetch(folder, records):
    """Reuse verified shards. Never replace a pre-existing, mismatched file."""
    for count, item in enumerate(records, 1):
        name = item["path"]
        target = folder / name
        print(f"{count:02d}/{len(records)} {name}", flush=True)
        if target.exists():
            if sha256(target) != item["sha256"]:
                raise ValueError(f"Existing file differs. Use a new directory: {target}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent) as temp:
            staging = Path(temp) / "part"
            subprocess.run(
                [
                    "curl",
                    "--fail",
                    "--location",
                    "--proto",
                    "=https",
                    "--proto-redir",
                    "=https",
                    "--retry",
                    "2",
                    "--max-time",
                    "180",
                    "--silent",
                    "--show-error",
                    "--output",
                    str(staging),
                    f"{BASE}/{name}",
                ],
                check=True,
            )
            if staging.stat().st_size != int(item["bytes"]) or sha256(staging) != item["sha256"]:
                raise ValueError(f"Download failed verification: {name}")
            with target.open("xb") as out:
                out.write(staging.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Local folder for 496 MB of historical data")
    args = parser.parse_args()
    fetch(args.directory, inventory())
