"""Check issued replies against their exact input files and visible boundaries."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, TypedDict

from ai.training.inquiries.checks.source import ROOT, fold

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.checks.source import Words


class Truth(TypedDict):
    """Fields needed for verification after writing."""

    article: int
    row: int
    starts: list[int | None]
    answers: list[list[str]]
    plausible: list[list[str]]


class Item(NamedTuple):
    """Original token arrays with all the acceptable and rejected answers."""

    article: int
    row: int
    p: Words
    q: Words
    a: frozenset[Words]
    f: frozenset[Words]
    aligned: bool
    rejected: frozenset[Words]


def check(path: Path, digest: str) -> None:
    """Compare a full-file digest, using a new handle per comparison."""
    with path.open("rb") as f:
        if digest != hashlib.file_digest(f, "sha256").hexdigest():
            raise ValueError(("Changed file", path))


def records(path: Path) -> dict[Path, str]:
    """Disallow repeated entries or ambiguous field separators."""
    with path.open(encoding="utf-8") as f:
        result = {}
        for row in f:
            digest, name = row.rstrip("\n").split("  ", 1)
            p = Path(name)
            if p in result:
                raise ValueError(("Duplicate digest", name))
            result[p] = digest
    return result


def sealed(path: Path) -> None:
    """Verify the published source fingerprint."""
    package = records(path.with_suffix(".sha256"))
    if set(package) != {path}:
        raise ValueError(path)
    check(path, package[path])


def methods(folder: Path, split: str, base: Path = ROOT) -> dict[str, Path]:
    """Reject missing, unsealed and foreign ledgers before opening any answers."""
    table = records(folder / "written.sha256")
    for p in (base / split / "requests.jsonl", base / "train" / "examples.jsonl"):
        sealed(p)
        check(p, table.pop(p))
    result = {}
    for p, digest in table.items():
        if p.parent != folder or p.suffix != ".jsonl":
            raise ValueError(("Outside folder", p))
        check(p, digest)
        result[p.stem] = p
    if not result:
        raise ValueError("Empty ledger")
    return result


def verify_table(folder: Path, split: str, base: Path = ROOT) -> None:
    """Check only the named references and measurements at the scoring stage."""
    p = base / split / "gold.jsonl"
    sealed(p)
    exact = {
        folder / k
        for k in ("outcomes.tsv", "pairs.tsv", "articles.tsv", "written.sha256")
    }
    exact.add(p)
    table = records(folder / "scored.sha256")
    if set(table) != exact:
        raise ValueError(("Different publication", folder))
    for name, digest in table.items():
        check(name, digest)


def visible(path: Path) -> Iterator[tuple[Words, Words]]:
    """Read just the two visible arrays."""
    with path.open(encoding="utf-8") as f:
        for line in f:
            p, q = json.loads(line)
            yield tuple(p), tuple(q)


def items(split: str, base: Path = ROOT) -> list[Item]:
    """Share the exact passage between its own questions only."""
    seen: dict[int, Words] = {}
    cases = []
    request = base / split / "requests.jsonl"
    reference = base / split / "gold.jsonl"
    sealed(reference)
    sealed(request)
    with reference.open(encoding="utf-8") as f:
        for (p, q), line in zip(visible(request), f, strict=True):
            g: Truth = json.loads(line)
            row = g["row"]
            passage = seen.setdefault(row, p)
            if p != passage or len(g["starts"]) != len(g["answers"]):
                raise ValueError("Reference mismatch")
            actual = frozenset(tuple(a) for a in g["answers"])
            cases.append(
                Item(
                    g["article"],
                    row,
                    passage,
                    q,
                    actual,
                    frozenset(map(fold, actual)),
                    any(k is not None for k in g["starts"]),
                    frozenset(tuple(a) for a in g["plausible"]),
                )
            )
    return cases


def output(path: Path) -> Iterator[Words]:
    """Read a sequence of whole nonempty token spellings or an abstention."""
    with path.open(encoding="utf-8") as f:
        for s in f:
            row: list[str] = json.loads(s)
            if not isinstance(row, list) or any(
                not isinstance(x, str) or x.split() != [x] for x in row
            ):
                raise ValueError(("Invalid output", path))
            yield tuple(row)


def repeated(prompts: list[Item]) -> list[list[int]]:
    """Locate repeated requests by the literal, case-preserving pair."""
    rows: dict[tuple[Words, Words], list[int]] = defaultdict(list)
    for i, r in enumerate(prompts):
        rows[(r.p, r.q)].append(i)
    return [slots for slots in rows.values() if len(slots) > 1]


def replies(path: Path, n: int, same: list[list[int]]) -> list[Words]:
    """Check for answers inconsistent with an identical prompt."""
    words = list(output(path))
    if len(words) != n:
        raise ValueError(("Length", path, n, len(words)))
    for subset in same:
        if len({words[i] for i in subset}) != 1:
            raise ValueError(("Inconsistent", path, subset))
    return words
