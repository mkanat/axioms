"""Find complete proposed titles as sequences of inferred training units."""

from __future__ import annotations

import subprocess
from pathlib import Path

from ai.training.unspaced_titles.run import OUT, SOURCE
from ai.training.unspaced_titles.score import letters, predictions


def scan(source: Path, queries: set[str], work: Path) -> None:
    """Keep only observed divisions of spellings proposed before evaluation."""
    executable = work / "witness"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-O3",
            Path(__file__).with_suffix(".cpp"),
            "-o",
            executable,
        ],
        check=True,
    )
    names = work / "requests"
    names.write_text(
        "".join(name + "\n" for name in sorted(queries) if name), encoding="ascii"
    )
    subprocess.run([executable, names, source, work / "forms.tsv"], check=True)


if __name__ == "__main__":
    names = {
        letters(row["raw"])
        for part in ("dev", "test")
        for row in predictions(part, "inferred")
    }
    scan(SOURCE / "train.txt", names, OUT)
