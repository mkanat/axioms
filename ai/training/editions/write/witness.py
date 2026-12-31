"""Remove a single proposed anchor and observe a different following word."""

from __future__ import annotations

import csv
import io
import subprocess
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import rows
from ai.training.editions.write.checks.audit import compile_check
from ai.training.editions.write.run import OUT, Direction
from ai.training.editions.write.start import starts

if TYPE_CHECKING:
    from ai.training.corpus.editions.lookup import Row
    from ai.training.editions.write.ledger import Record


def evidence(lines: list[str], data: list[Row], *, verbose: bool) -> None:
    """Recount support in each pass on distinct training addresses."""
    counts: dict[tuple[str, str], set[str]] = defaultdict(set)
    for line in lines:
        if line.startswith("link\t"):
            _, p, x, y, n = line.split("\t")
            if x == "fight":
                print("Origin", p, x, "to", y, n)
        if not line.startswith("site\t"):
            continue
        _, p, x, y, _, r, i, j = line.split("\t")
        if x == "fight" and x != y and not y.endswith("[End]"):
            counts[(p, y)].add(r)
        if not verbose or x != "against":
            continue
        row = data[int(r)]
        a, b = int(i), int(j)
        if b < 2:
            continue
        source = tuple(w.casefold() for w in row.text["asv"][a : a + 2])
        prior = tuple(w.casefold() for w in row.text["bbe"][b - 2 : b])
        if source == ("against", "them") and prior == ("make", "war"):
            print("Site", p, *row.ref, a, b, x, "to", y)
    for t in ("0", "1", "2"):
        print(
            "Pass",
            t,
            "make war",
            len(counts[(t, "make war")]),
            "be fighting",
            len(counts[(t, "be fighting")]),
        )


def observed(exe: Path, d: Direction, t: Record, step: int, data: list[Row]) -> None:
    """Start over from the original two renderings in training for each intervention."""
    replay = subprocess.run(
        [
            exe,
            d.folder / "train",
            "--inspect",
            str(step),
            "fight",
            "make war",
            "fight",
            "against",
        ],
        input=" ".join(t.x) + "\t\n",
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    row = next(
        csv.DictReader(
            io.StringIO(replay.stdout), delimiter="\t", quoting=csv.QUOTE_NONE
        )
    )
    print("Withhold at pass", step or "neither")
    if step == 0 and (
        row["ledger"] != t.fields[-1] or tuple(row["strong"].split()) != t.actual
    ):
        raise ValueError("Independent replay or reference differs")
    evidence(replay.stderr.splitlines(), data, verbose=step == 0)
    print("Full decision at source position 11", row["ledger"].split()[11])
    for method in ("seed", "pass", "strong", "old"):
        print(method, row[method])


def run() -> None:
    """Read the selected ASV to BBE test example in Judges 11:32."""
    d = Direction("asv", "bbe")
    key = next(r.row for r in rows("test", (d.a,)) if r.ref == ("JDG", 11, 32))
    t = next(t for t in starts(d, "test") if t.row == key)
    data = list(rows("train", (d.a, d.b)))
    print("Source", " ".join(t.x))
    for step in t.fields[-1].split():
        i, j, _, a, b, _, n, m, depth = map(int, step.split(","))
        x = t.x[i : i + a]
        y = t.strong[j : j + b]
        if x != y and x:
            print(
                "Offer",
                i,
                j,
                " ".join(x),
                "to",
                " ".join(y),
                f"{n}/{m}",
                "depth",
                depth,
            )
    with TemporaryDirectory(dir=OUT) as root:
        exe = compile_check(Path(root))
        for k in range(3):
            observed(exe, d, t, k, data)


if __name__ == "__main__":
    run()
