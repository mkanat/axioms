"""Measure author and writer repetition after the three free panels are sealed."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from time import monotonic

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.natural.cache import publish as publish_cache
from ai.training.prose.free.echo.natural.check import check
from ai.training.prose.free.echo.natural.gather import gather
from ai.training.prose.free.echo.natural.summary import summarize
from ai.training.prose.prepare import DATA, HERE
from ai.training.prose.run import compile_program, home

NAME = "free/echo/natural"
TABLES = (
    "base",
    "repeated",
    "distances",
    "forecasts",
    "matched",
    "panels",
    "support",
)


def target(split: str, *, pilot: bool) -> Path:
    """Reserve a separate working area for the small run."""
    if pilot and split != "dev":
        raise ValueError("Use development only on the pilot")
    return DATA / NAME / ("pilot" if pilot else split)


def run(split: str, *, pilot: bool, publish: bool) -> None:
    """Save the compact count tables and keep the detailed cases local."""
    if pilot and publish:
        raise ValueError("Keep the pilot local")
    folder = target(split, pilot=pilot)
    folder.mkdir(parents=True, exist_ok=True)
    base = home(pilot=pilot)
    executable = compile_program(NAME + "/observe")
    start = monotonic()
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        gather(base, split, stage, pilot=pilot)
        print("Questions ready", round(monotonic() - start, 2), "s", flush=True)
        subprocess.run(
            [
                executable,
                base / "links" / "index",
                stage / "questions",
                stage / "answers",
                stage / "sites",
            ],
            check=True,
        )
        print("Training observed", round(monotonic() - start, 2), "s", flush=True)
        publish_cache(stage, folder / "cache")
        summarize(stage)
        check(stage)
        files = [f.replace(folder / f.name) for f in sorted(stage.iterdir())]
        stamp([*files, folder / "cache" / "cache.sha256"], stage / "results.sha256")
        (stage / "results.sha256").replace(folder / "results.sha256")
    if publish:
        dest = HERE / NAME / split
        dest.mkdir(exist_ok=True)
        tables = [f"{t}.tsv" for t in TABLES] + ["results.sha256"]
        copies = [copyfile(folder / name, dest / name) for name in tables]
        stamp([p.relative_to(Path.cwd()) for p in copies], dest / "counts.sha256")
    print("Counted", folder, round(monotonic() - start, 2), "s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    run(args.split, pilot=args.pilot, publish=args.publish)
