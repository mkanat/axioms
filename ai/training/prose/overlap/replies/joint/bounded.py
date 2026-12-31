"""Use binary search in the ordered witness file for the joint reply audit."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.collections.audit import confirm
from ai.training.prose.overlap.replies.joint.audit import check
from ai.training.prose.overlap.replies.joint.run import sources
from ai.training.prose.overlap.run import compile_scan


def audit(training: Path, folder: Path) -> None:
    """Keep the original direct position checks and use compact cell lookup."""
    confirm(training, folder)
    with TemporaryDirectory(dir=folder.parent) as temp:
        stage = Path(temp)
        (stage / "replies" / "joint").mkdir(parents=True)
        subprocess.run(
            [compile_scan("replies/joint/bounded", stage), folder], check=True
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    base = ROOT / "prose"
    directory = base / "overlap" / "replies" / "joint" / args.split
    check(
        sources(base, args.split),
        (base / args.split / "letters").read_bytes(),
        directory,
    )
    audit(ROOT / "links" / "index" / "text", directory)
