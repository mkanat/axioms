"""Generate signed-position replies in isolation from the scoring stage."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.write.prepare import PARTS, WORK
from ai.training.simple.write.run import digest, path

HERE = Path(__file__).parent
OUT = WORK / "direction"
FILES = ("directions", "words", "labels")


def issue(splits: list[str]) -> None:
    """Keep each spelling inventory separate even when sharing observations."""
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        tmp = Path(folder)
        executable = tmp / "issue"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / "issue.cpp",
                "-o",
                executable,
            ],
            check=True,
        )
        source = WORK / "ordinary.pairs"
        requests = []
        for split in splits:
            requests.extend([WORK / f"{split}.questions", tmp / split])
        subprocess.run([executable, source, *requests], check=True)
        for split in splits:
            prefix = OUT / split
            for kind in FILES:
                path(tmp / split, kind).replace(path(prefix, kind))
            with path(prefix, "sha256").open("w", encoding="utf-8") as f:
                for item in (
                    source,
                    WORK / f"{split}.questions",
                    *(path(prefix, key) for key in FILES),
                ):
                    print(digest(item), item, sep="  ", file=f)


def main() -> None:
    """Compile once and generate the listed ledgers."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=PARTS)
    args = parser.parse_args()
    issue(args.parts)


if __name__ == "__main__":
    main()
