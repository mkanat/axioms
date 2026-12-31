"""Check, compile and seal the scaled study."""

from __future__ import annotations

import subprocess
from pathlib import Path

from ai.training.allpairs.condition.run import read, sha

from .prepare import HOME, SIZES, TMP


def compile_engine() -> None:
    """Build for the local CPU with three query workers."""
    TMP.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-O3",
            "-march=native",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-fopenmp",
            HOME / "scale.cpp",
            "-o",
            TMP / "scale",
        ],
        check=True,
    )


def seal() -> str:
    """Bind the reports to forecasts and rules."""
    paths = [
        *(
            HOME / name
            for name in ("plan.md", "prepare.py", "run.py", "scale.cpp", "score.py")
        ),
        *(HOME.parent / "condition" / name for name in ("run.py", "score.py")),
        *(TMP / name for name in ("train.bin", "sizes", "prompts", "gold", *SIZES)),
    ]
    return "".join(
        f"{sha(path)}  {path.relative_to(Path.cwd()) if path.is_absolute() else path}\n"
        for path in paths
    )


def run() -> None:
    """Make all predictions before scoring either group."""
    compile_engine()
    for name, line in zip(SIZES, read(TMP / "sizes"), strict=True):
        _, tokens, _, vocab = line.split()
        print(name, flush=True)
        with (TMP / "prompts").open("rb") as prompts, (TMP / name).open("wb") as out:
            subprocess.run(
                [TMP / "scale", TMP / "train.bin", tokens, vocab],
                stdin=prompts,
                stdout=out,
                check=True,
            )
    record = HOME / "forecast.sha256"
    stamp = seal()
    if record.exists() and record.read_text() != stamp:
        raise ValueError("Changed forecasts")
    record.write_text(stamp)


if __name__ == "__main__":
    run()
