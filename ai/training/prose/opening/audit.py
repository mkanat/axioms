"""Cross-check the common and local counters, then replay sampled visible inputs."""

from __future__ import annotations

import argparse
import csv
import subprocess
from bisect import bisect_right
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.opening.ledger import (
    CODE,
    DATA,
    PILOT,
    RECORD,
    Matrix,
    Text,
    decisions,
    numbers,
)
from ai.training.prose.opening.run import compile_cpp

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.ledger import Decision, Tokens

type Counts = dict[str, int]
type Reports = dict[tuple[str, ...], Counts]
HORIZONS = ("first", "two", "three", "six", "through")
COMMON = ("1", "2", "3", "6", "_full")


def columns(path: Path, labels: tuple[str, ...]) -> Reports:
    """Read a numeric report with the requested row key."""
    result: Reports = {}
    with path.open(encoding="ascii") as f:
        for row in csv.DictReader(f, delimiter=" "):
            key = tuple(row.pop(label) for label in labels)
            if key in result:
                raise ValueError(("Duplicate row", key))
            result[key] = {k: int(v) for k, v in row.items()}
    return result


def same(a: Counts, b: Counts, labels: tuple[tuple[str, str], ...]) -> None:
    """Join on the actual names of the fields rather than column number."""
    for x, y in labels:
        if a[x] != b[y]:
            raise ValueError(("Score mismatch", x, y, a[x], b[y]))


def compare(out: Path, split: str) -> None:
    """Require identical results from the direct decisions and the common scorer."""
    full = columns(out / f"{split}.total", ("rule", "baseline", "group"))
    pairs = columns(out / f"{split}.paired", ("panel", "basis", "rule"))
    placement = columns(out / f"{split}.placement", ("panel",))
    same_paired = (
        ("changes", "diff6"),
        ("wins", "win6"),
        ("losses", "lose6"),
        ("up", "pages_up"),
        ("down", "pages_down"),
    )
    for method, baseline in (("primary", "one"), ("column", "one_col")):
        a = full[(method, baseline, "all")]
        b = pairs[("eligible", baseline, method)]
        same(b, a, same_paired)
        for i, j in zip(HORIZONS, COMMON, strict=True):
            if (
                a["trial" + j] - a["base" + j]
                != b[i] - pairs[("eligible", baseline, baseline)][i]
            ):
                raise ValueError(("Disagreement outside eligible openings", method, i))
    for ours, theirs in (
        ("selected", "issued"),
        ("clear", "issued_clear"),
        ("new_six", "issued_new"),
        ("first_switch", "first_page"),
    ):
        if (ours, "one", "primary") not in pairs and (
            "primary",
            "one",
            theirs,
        ) not in full:
            continue
        base, chosen = pairs[(ours, "one", "one")], pairs[(ours, "one", "primary")]
        a = full[("primary", "one", theirs)]
        same(chosen, a, tuple((i, i) for i in ("n", "n2", "n3", "n6", "pages")))
        same(chosen, a, same_paired)
        for i, j in zip(HORIZONS, COMMON, strict=True):
            same(base, a, ((i, "base" + j),))
            same(chosen, a, ((i, "trial" + j),))
    if ("complete", "one", "primary") in pairs:
        same(
            pairs[("complete", "one", "primary")],
            placement[("all",)],
            (("n6", "n"), ("six", "exact_six")),
        )
    print("Common and local paired counts agree")


def queries(out: Path, split: str) -> Iterator[Decision]:
    """Keep a reproducible sample of decisions for direct replay."""
    matrix = Matrix(out)
    path = out / f"{split}.votes"
    n = path.stat().st_size // RECORD.size
    keep = {i * n // 512 for i in range(512)}
    first_returns = 0
    first_ties = 0
    for i, d in enumerate(decisions(path)):
        if first_returns < 128 and matrix.site(d.move.index).step < 6:
            first_returns += 1
            yield d
        elif first_ties < 128 and d.move.tie:
            first_ties += 1
            yield d
        elif i in keep:
            yield d


def expected(x: Decision, w: int, m: Matrix, train: Text, p: Tokens) -> Tokens:
    """Read the donor at each saved address and reconstruct the reply."""
    result: list[int] = []
    for i, vote in enumerate((x.move, x.step)):
        donor = m.site(vote.index)
        result.append(int(x.length > w or donor.step < 6))
        if not i:
            result.extend((x.length, x.width, x.left, x.right))
        at = train.starts[donor.row] + donor.cut - 1
        answer = donor.answer(train, p, x.width)
        result.extend((donor.step, vote.votes, vote.tie, at, donor.width, *answer))
        result.extend([0] * (6 - len(answer)))
    return tuple(result)


def sample(out: Path, split: str, n: int) -> dict[int, Decision | None]:
    """Sample all cuts and eligible cuts at regular intervals."""
    jobs: dict[int, Decision | None] = {d.number: d for d in queries(out, split)}
    for i in range(1024):
        jobs.setdefault(i * n // 1024, None)
    for d in decisions(out / f"{split}.votes"):
        if d.number in jobs:
            jobs[d.number] = d
    return jobs


def replay(source: Path, out: Path, lines: list[str]) -> str:
    """Give the live program only the prompt, never the full source paragraph."""
    with TemporaryDirectory(dir=out) as temp:
        exe = compile_cpp(CODE / "live.cpp", Path(temp))
        return subprocess.check_output(
            [exe, source, out], input="\n".join(lines) + "\n", text=True
        )


def live(source: Path, out: Path, split: str) -> None:
    """Check both eligible and rejected cuts using the independent live path."""
    m = Matrix(out)
    train = Text(source / "links" / "index")
    dev = Text(source / "prose" / split)
    one = numbers(source / "prose" / "literal" / f"{split}.one")
    alpha = (out / f"{split}.letters").read_bytes()
    jobs = sample(out, split, len(one) // 8)
    prefixes = [p - r - 2 for r, p in enumerate(dev.starts)]
    lines: list[str] = []
    answers: list[Tokens] = []
    for i, d in jobs.items():
        r = bisect_right(prefixes, i) - 1
        p = tuple(dev.row(r, i - prefixes[r] + 1))
        flags = "".join(str(alpha[a]) for a in p[:5])
        w = one[i * 8]
        lines.append(" ".join(map(str, (w, len(p), flags, *p))))
        answers.append(expected(d, w, m, train, p) if d else (0,))
    result = replay(source, out, lines)
    for pos, line, a in zip(jobs, result.splitlines(), answers, strict=True):
        if tuple(map(int, line.split())) != a:
            raise ValueError(("Live mismatch", pos, line, a))
    positive = sum(v is not None for v in jobs.values())
    print(
        "Replayed", positive, "eligible and", len(jobs) - positive, "unavailable frames"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot has only development pages")
    chosen = DATA / "pilot" if args.pilot else DATA
    compare(chosen, args.split)
    live(PILOT if args.pilot else ROOT, chosen, args.split)
