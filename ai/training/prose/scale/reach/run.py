"""Count observed placements at every size after all training arms have issued replies."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.run import compile_program, home
from ai.training.prose.scale.reach import contrast, exposure
from ai.training.prose.scale.reach.panels import load
from ai.training.prose.scale.reach.questions import prepare, verify, work
from ai.training.prose.scale.shared import TAGS, folder, sample
from ai.training.prose.scale.write.ledger import fingerprint, root

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.prose.scale.reach.exposure import Series

STEPS = ("prepare", "pairs", "segments", "score")
REPORTS = (
    exposure.conditions,
    exposure.usages,
    exposure.pools,
    exposure.final_pool,
    exposure.changes,
    contrast.exchange,
    contrast.transitions,
    contrast.opposite,
    contrast.issued,
    contrast.emitted,
)


def signatures(paths: Iterable[Path]) -> str:
    """Identify every projection without rereading the multibillion-position text."""
    return "".join(f"{fingerprint(p)}  {p}\n" for p in paths)


def inputs(base: Path, split: str) -> list[Path]:
    """Use the exact sealed writer manifests, prompt ledger and article assignment."""
    return [
        *(root(base, split) / tag / "issued.sha256" for tag in TAGS),
        *(sample(base, split, part) for part in ("", "dense", "wide")),
        folder(base) / "groups",
        *(
            base / "prose" / split / name
            for name in ("starts", "pages", "text", "letters")
        ),
        *(base / "prose" / "overlap" / f"{split}.{name}" for name in ("rows", "six")),
        work(base, split) / "probes",
    ]


def check(base: Path, split: str, path: Path, *, scanned: bool = False) -> None:
    """Reject drift in requests, identifiers, references or observations."""
    if signatures(inputs(base, split)) != (path / "inputs.sha256").read_text(
        encoding="ascii"
    ):
        raise ValueError("Changed original questions")
    if scanned:
        verify(base, split)
        for name in ("pairs", "segments"):
            if signatures([path / "inputs.sha256", path / name]) != (
                path / f"{name}.sha256"
            ).read_text(encoding="ascii"):
                raise ValueError(("Changed observation file", name))


def publish(path: Path, series: Iterable[Series]) -> None:
    """Keep a single header per table, in the same order at +1 and six."""
    first = None
    with path.open("w", encoding="ascii", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        for table in series:
            header = next(table)
            if len(set(header)) != len(header):
                raise ValueError((path, "Ambiguous column headings"))
            if first is None:
                first = header
                out.writerow(first)
            elif header != first:
                raise ValueError((path, "Header mismatch"))
            for row in table:
                if len(row) != len(header):
                    raise ValueError((path, "Bad row", row))
                out.writerow(row)


def run(base: Path, split: str, steps: tuple[str, ...], chunk: int) -> None:
    """Prepare inputs atomically and use at most two training scans."""
    path = work(base, split)
    path.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path) as tmp:
        stage = Path(tmp)
        if "prepare" in steps:
            prepare(base, split, stage / "probes")
            (stage / "probes").replace(path / "probes")
            (stage / "inputs.sha256").write_text(
                signatures(inputs(base, split)), encoding="ascii"
            )
            (stage / "inputs.sha256").replace(path / "inputs.sha256")
        if "pairs" in steps or "segments" in steps:
            check(base, split, path)
            (stage / "probes").hardlink_to(path / "probes")
            exe = compile_program("scale/reach/observe", base)
            for method in ("pairs", "segments"):
                if method in steps:
                    subprocess.run(
                        [exe, base, split, stage, method, str(chunk)], check=True
                    )
                    (stage / method).replace(path / method)
                    identity = signatures([path / "inputs.sha256", path / method])
                    stamp = stage / f"{method}.sha256"
                    stamp.write_text(identity, encoding="ascii")
                    stamp.replace(path / stamp.name)
        if "score" in steps:
            check(base, split, path, scanned=True)
            panels = load(base, split, path)
            for report in REPORTS:
                publish(stage / (report.__name__ + ".tsv"), (report(p) for p in panels))
                print(report.__name__, flush=True)
            saved = [
                item.replace(path / item.name) for item in sorted(stage.glob("*.tsv"))
            ]
            (stage / "tables.sha256").write_text(signatures(saved), encoding="ascii")
            (stage / "tables.sha256").replace(path / "tables.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--step", choices=STEPS, action="append")
    parser.add_argument("--chunk", type=int, default=1048576)
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev for pilot")
    if args.chunk < 1:
        parser.error("Chunk size must be positive")
    run(home(pilot=args.pilot), args.split, tuple(args.step or STEPS), args.chunk)
