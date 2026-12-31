"""Seal comparisons and two independent reader orders ahead of all scoring."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import file_digest
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.checks import variants
from ai.training.descriptions.meaning.checks.comparisons import (
    FIELDS,
    HERE,
    ROOT,
    Test,
    crosses,
    edges,
    order,
    prepare,
    reading,
    trim,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.descriptions.meaning.checks.comparisons import (
        Counts,
        Edge,
        Pair,
    )

SIZE = 32
ROLES = ("a", "b")


def digest(path: Path) -> str:
    """Compute a checksum incrementally."""
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def table(path: Path, header: str, rows: Iterable[tuple[str, ...]]) -> None:
    """Write UTF-8 tab-separated rows without quoting or escaping."""
    with path.open("w", encoding="utf-8", newline="") as f:
        print(header.replace(" ", "\t"), file=f)
        for fields in rows:
            if any("\t" in w or "\n" in w for w in fields):
                raise ValueError("Invalid field")
            print(*fields, sep="\t", file=f)


class Match(NamedTuple):
    """One retained comparison and its study memberships."""

    test: Test
    separate: bool
    read: bool

    def fields(self) -> tuple[str, ...]:
        """Preserve enough information to verify the assignment later."""
        c = self.test
        return (
            c.code,
            c.role,
            *c.first.key,
            *c.second.key,
            str(int(self.separate)),
            str(int(self.read)),
        )


class Item(NamedTuple):
    """One anonymous display of one pair."""

    tag: str
    test: str
    side: str
    slot: int
    x: str
    y: str
    pile: int

    @property
    def key(self) -> Pair:
        """Displayed order of the lexical pair."""
        return self.x, self.y

    def fields(self) -> tuple[str, ...]:
        """Private record for decoding shuffled reader responses."""
        return tuple(map(str, self))


def items(tests: Iterable[Test]) -> Iterator[Item]:
    """Put opposite assignments in different piles for each group."""
    for c in tests:
        pile = order("assignment", c.code)[0] % 2
        for side in ("P", "R"):
            for i, (x, y) in enumerate(c.pairs(proposed=side == "P")):
                key = order("display", c.code, side, str(i)).hex()[:12]
                yield Item(key, c.code, side, i, x, y, pile)
            pile = 1 - pile


def packets(questions: Sequence[Item]) -> Iterator[tuple[str, list[Item]]]:
    """Separate postings even across packets read by different agents."""
    for pile in (0, 1):
        assigned = [q for q in questions if q.pile == pile]
        words = [
            w for q in assigned for term in q.key for w in set(term.casefold().split())
        ]
        if len(words) != len(set(words)):
            raise ValueError("Repeated word within a reader pile")
        for stream in ROLES:
            ranked = sorted(
                assigned, key=lambda q, s=stream: order("scramble", s, q.tag)
            )
            for i in range(0, len(ranked), SIZE):
                name = f"{stream}{pile}{i // SIZE:02d}"
                yield name, ranked[i : i + SIZE]


def comparisons(chosen: list[Edge], rivals: list[Test], counts: Counts) -> list[Match]:
    """Retain every comparison, including those outside the reading sample."""
    swaps = list(crosses(chosen))
    unique = trim(t for t in rivals if t.role == "rival")
    joint = trim(t for t in rivals if t.role == "joint")
    read = set(reading(unique, swaps))
    special = trim(t for t in rivals if t.role == "disputed")
    separate = set(unique) | set(swaps) | set(joint) | set(special)
    trials = rivals + swaps
    if len({c.code for c in trials}) != len(trials):
        raise ValueError("Duplicate trial identifier")
    for c in trials:
        n = c.first.step
        counts[(c.role, n)] += 1
        if c.apart:
            counts[(c.role + "_strict", n)] += 1
        if c in separate:
            counts[(c.role + "_disjoint", n)] += 1
        if c in read:
            counts[(c.role + "_reading", n)] += 1
    return [Match(c, c in separate, c in read) for c in trials]


def save(root: Path, matches: Sequence[Match]) -> list[Path]:
    """Write a private key and only the displays assigned to each reader."""
    tests = [m.test for m in matches if m.read]
    questions = list(items(tests))
    if len({q.tag for q in questions}) != len(questions):
        raise ValueError("Repeated item ID")
    root.mkdir(exist_ok=True, parents=True)
    table(
        root / "comparisons.tsv",
        "code task x y r z disjoint read",
        (m.fields() for m in matches),
    )
    table(
        root / "key.tsv", "tag test arm slot x y pile", (q.fields() for q in questions)
    )
    folder = root / "packets"
    folder.mkdir(exist_ok=True)
    outputs = []
    for name, packet in packets(questions):
        path = folder / f"{name}.txt"
        path.write_text(
            "".join(f"{q.tag}\t{q.x}\t{q.y}\n" for q in packet), encoding="utf-8"
        )
        outputs.append(path)
    return outputs


def generate(ledger: Path, root: Path, controls: Path | None = None) -> None:
    """Read the external ledger once for rivals and once for the crossed edges."""
    counts: Counts = Counter()
    before = digest(ledger)
    chosen, rivals = prepare(ledger, counts)
    matches = comparisons(chosen, rivals, counts)
    retained = {a.key: a for a in chosen}
    if len(retained) != len(chosen):
        raise ValueError("Repeated chosen pair")
    retained.update((c.second.key, c.second) for c in rivals)
    wanted = {
        k
        for m in matches
        if m.test.role == "cross"
        for k in m.test.pairs(proposed=False)
    }
    for e in edges(ledger):
        if e.key in wanted:
            if e.step:
                raise ValueError("Crossed edge also chosen")
            retained[e.key] = e
    if before != digest(ledger):
        raise ValueError("Discovery ledger changed")
    paths = save(root, matches)
    table(
        root / "proposals.tsv",
        " ".join(FIELDS),
        (e.fields() for e in sorted(retained.values())),
    )
    table(
        root / "counts.tsv",
        "subset pass n",
        ((name, str(n), str(v)) for (name, n), v in sorted(counts.items())),
    )
    paths.extend(
        root / s for s in ("counts.tsv", "proposals.tsv", "key.tsv", "comparisons.tsv")
    )
    if controls is not None:
        output = root / "variants.tsv"
        table(output, "rule source target", variants.read(controls))
        elections = variants.load(output)
        if set(elections["p3.fraction"]) != {a.key for a in chosen}:
            raise ValueError("Inconsistent final election")
        paths.extend(
            [output, controls / "words", *(controls / name for name in variants.NAMES)]
        )
    elif (root / "variants.tsv").exists():
        raise ValueError("Unexpected old variant file")
    with (root / "sample.sha256").open("w", encoding="utf-8") as f:
        for path in (
            ledger,
            HERE / "plan.md",
            HERE / "rubric.md",
            HERE / "holdout.md",
            HERE / "alternatives.md",
            HERE / "context.md",
            HERE / "passage.md",
            HERE / "inventory.md",
            HERE / "named.md",
            *sorted(paths),
        ):
            record = (
                path.relative_to(Path.cwd())
                if path.is_relative_to(Path.cwd())
                else path
            )
            print(digest(path), record, sep="  ", file=f)
    print(
        len(chosen),
        "chosen,",
        len(rivals),
        "rivals,",
        len(matches) - len(rivals),
        "exchanges,",
        sum(m.read for m in matches),
        "groups to read",
    )


def verify(root: Path) -> None:
    """Reject changes after selection, including to the displayed words."""
    lines = (root / "sample.sha256").read_text(encoding="utf-8").splitlines()
    needed: tuple[str, ...]
    if (root / "requests.tsv").exists():
        needed = ("requests.tsv", "paragraphs.sha256", "key.tsv")
    elif (root / "draws.tsv").exists():
        needed = ("draws.tsv", "pool.tsv", "key.tsv")
    else:
        needed = ("comparisons.tsv", "key.tsv", "counts.tsv", "proposals.tsv")
    actual = {Path(line.split("  ", 1)[1]).resolve() for line in lines}
    if len(actual) != len(lines) or any(
        (root / name).resolve() not in actual for name in needed
    ):
        raise ValueError("Missing sample records")
    if (root / "variants.tsv").exists() and not any(
        Path(line.split("  ", 1)[1]).resolve() == (root / "variants.tsv").resolve()
        for line in lines
    ):
        raise ValueError("Unsealed variants")
    for line in lines:
        expected, path = line.split("  ", 1)
        if expected != digest(Path(path)):
            raise ValueError(f"Sample changed in {path}")


def rows(root: Path, proposals: dict[Pair, Edge]) -> Iterator[Match]:
    """Replay assignment fields by exact spelling from a sealed sample."""
    with (root / "comparisons.tsv").open(encoding="utf-8") as f:
        next(f)
        for line in f:
            code, role, x, y, r, z, separate, read = line.strip("\n").split("\t")
            c = Test(role, proposals[(x, y)], proposals[(r, z)])
            if c.code != code:
                raise ValueError(f"Invalid trial ID {code}")
            yield Match(c, separate == "1", read == "1")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT)
    parser.add_argument(
        "--controls", type=Path, help="folder with equally eligible election files"
    )
    args = parser.parse_args()
    generate(args.ledger, args.out, args.controls)
