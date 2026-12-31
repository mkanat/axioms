"""Check restart scores by directly generating even incorrect continuations."""

from __future__ import annotations

import csv
import io
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.checks.audit import OUT, inputs
from ai.training.editions.write.checks.restart import (
    END,
    WIDTH,
    Results,
    attempt,
    openings,
)

if TYPE_CHECKING:
    from ai.training.editions.write.checks.restart import Text

PAIR = "asv-bsb"
DETAILS = {(296, 22), (1801, 44), (178, 1)}


class Request(NamedTuple):
    """Keep reference words and success flags outside the writer."""

    row: int
    cut: int
    visible: str
    desired: Text
    regular: Text
    six: Results
    whole: Results | None


def samples(split: str) -> tuple[list[Request], list[Request]]:
    """Include all exact-score disagreements and a separate fixed row sample."""
    disagreements: list[Request] = []
    systematic: list[Request] = []
    for row, source, y, path in openings(split, PAIR):
        budget = WIDTH * (len(source.split()) + 1)
        for q in range(len(y) - WIDTH):
            six = attempt(path, y, q, whole=False, budget=budget)
            selected = row % 113 == 0 and q in {0, WIDTH}
            if selected or len(set(six)) > 1:
                visible = source + "\t" + " ".join(y[:q]) + "\n"
                actual = y[q:]
                regular = path[q].output[:WIDTH]
                if selected:
                    whole = attempt(path, y, q, whole=True, budget=budget)
                    systematic.append(
                        Request(row, q, visible, actual, regular, six, whole)
                    )
                if len(set(six)) > 1:
                    disagreements.append(
                        Request(row, q, visible, actual, regular, six, None)
                    )
    return systematic, disagreements


def verify(folder: Path, split: str, group: list[Request], *, full: bool) -> None:
    """Pass only source and prefix, then compare independently written responses."""
    args: list[str | Path] = [folder / "live", folder / "training"]
    if full:
        args.append("--whole")
    written = subprocess.check_output(
        args, input="".join(case.visible for case in group), text=True
    )
    forecasts = csv.DictReader(
        io.StringIO(written), delimiter="\t", quoting=csv.QUOTE_NONE
    )
    scores: Counter[str] = Counter()
    for case, values in zip(group, forecasts, strict=True):
        replies = {method: tuple(s.split()) for method, s in values.items()}
        if replies["normal"] != case.regular:
            raise ValueError("Original reply changed")
        for name, hit in case.six._asdict().items():
            correct = replies[name] == case.desired[:WIDTH]
            if correct != hit:
                raise ValueError(
                    f"Wrong six-position score {case.row} {case.cut} {name}"
                )
            scores[name] += correct
        if case.whole is not None:
            for name, hit in (("each", case.whole.each), ("units", case.whole.units)):
                longer = replies[name + "_full"]
                if longer[:WIDTH] != replies[name] or (longer == case.desired) != hit:
                    raise ValueError(f"Changed full-length score {case.row} {name}")
                scores[name + "_full"] += longer == case.desired
                scores[name + "_end"] += longer[-1] == END
        if split == "dev" and not full and (case.row, case.cut) in DETAILS:
            print("example", case.row, case.cut, *values.values(), sep="\t")
    columns = [*Results._fields]
    if full:
        columns.extend(("each_full", "units_full", "each_end", "units_end"))
    print("split group n", *columns)
    label = "systematic" if full else "disagreement"
    print(split, label, len(group), *(scores[name] for name in columns), flush=True)


def build(folder: Path) -> Path:
    """Compile the standalone writer."""
    source = Path(__file__).with_suffix(".cpp")
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            source,
            "-o",
            folder / "live",
        ],
        check=True,
    )
    return folder / "live"


def run(folder: Path) -> None:
    """Check the independent online procedures on the original ASV to BSB split."""
    build(folder)
    for split in ("dev", "test"):
        inputs(PAIR, split, folder, complete=False)
        regular, changed = samples(split)
        verify(folder, split, regular, full=True)
        verify(folder, split, changed, full=False)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=OUT) as work:
        run(Path(work))
