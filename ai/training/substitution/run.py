"""Rewrite a supplied sentence using the position sets of two different Masses."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.substitution.audit import inspect_training, score

if TYPE_CHECKING:
    from collections.abc import Iterator

BASE = Path("tmp/symbols")
OUTPUT = BASE / "substitution"
TEXT = BASE / "wiki" / "train.txt"


@dataclass(frozen=True)
class Request:
    """One proposed place to change a sentence, including the original word."""

    words: tuple[str, ...]
    index: int

    def source(self) -> str:
        """Give the Mass to be replaced."""
        return self.words[self.index]

    def slot(self) -> tuple[str, str]:
        """Give the exact Mass one position before and one position after."""
        return self.words[self.index - 1], self.words[self.index + 1]

    def marked(self) -> str:
        """Make the chosen occurrence unambiguous to the judges."""
        words = list(self.words)
        words[self.index] = f"[{self.source()}]"
        return " ".join(words)


def requests(corpus: str, split: str, lengths: range = range(6, 19)) -> list[Request]:
    """Read short queries in a reproducible order, one word nominated per row."""
    records = (BASE / corpus / f"{split}.tsv").read_text(encoding="utf-8").splitlines()
    result = []
    for row in sorted(records, key=lambda rec: sha256(rec.encode()).digest()):
        _, _, index, text = row.split("\t")
        words = tuple(text.split())
        if len(words) in lengths:
            result.append(Request(words, int(index)))
    return result


@dataclass
class Positions:
    """Observed positions of one Mass relative to one or two origins."""

    signed: set[int] = field(default_factory=set)
    joint: set[int] = field(default_factory=set)


def overlap(a: set[int], b: set[int]) -> float:
    """Measure what fraction of the observed positions the two Masses share."""
    both = len(a & b)
    return both / (len(a) + len(b) - both) if both else 0.0


def paragraphs() -> Iterator[list[str]]:
    """Use paragraph boundaries throughout the training evidence."""
    with TEXT.open(encoding="utf-8") as stream:
        for row in stream:
            yield row.split()


@dataclass
class Index:
    """The candidate vocabulary plus counts for just the requested slots."""

    counts: Counter[str]
    positions: dict[str, Positions]
    slots: dict[tuple[str, str], Counter[str]]


def observe(queries: list[Request]) -> Index:
    """Record each Mass's distinct neighbors and witnessed neighbor pairs."""
    counts: Counter[str] = Counter()
    for row in paragraphs():
        counts.update(row)
    ids = {w: i for i, w in enumerate(counts, 1)}
    width = len(ids) + 1
    positions = {
        w: Positions()
        for w, n in counts.items()
        if n >= 200 and len(w) >= 4 and w.isalpha() and w.islower()
    }
    slots: dict[tuple[str, str], Counter[str]] = {
        q.slot(): Counter() for q in queries if q.source() in positions
    }
    wanted = {
        ids[first] * width + ids[last]: slot
        for (first, last), slot in slots.items()
        if first in ids and last in ids
    }
    for row in paragraphs():
        for j in range(1, len(row) - 1):
            word = row[j]
            place = positions.get(word)
            if place is None:
                continue
            left, right = ids[row[j - 1]], ids[row[j + 1]]
            # Keep signed origins separate. Encode pairs reversibly to save space.
            place.signed.add(left)
            place.signed.add(-right)
            joint = left * width + right
            place.joint.add(joint)
            if joint in wanted:
                wanted[joint][word] += 1
    return Index(counts, positions, slots)


@dataclass(frozen=True)
class Rewrite:
    """Three alternatives with their lead in the joint position comparison."""

    query: Request
    local: str
    signed: str
    joint: str
    lead: float
    tied: tuple[bool, bool, bool]

    def nominated(self) -> bool:
        """Require both comparisons to prefer the same distinct form."""
        source = self.query.source()
        return (
            self.signed == self.joint
            and not any(self.tied[1:])
            and not source.startswith(self.joint)
            and not self.joint.startswith(source)
        )


def propose(index: Index, query: Request) -> Rewrite | None:
    """Compare every alternative observed in the requested slot."""
    word = query.source()
    if word not in index.positions:
        return None
    slot = index.slots.get(query.slot(), Counter())
    source = index.positions[word]
    alternatives = sorted(
        (y for y in slot if word not in y.split()), key=lambda y: (-slot[y], y)
    )
    if len(alternatives) < 2:
        return None
    local = alternatives[0]
    signed = {
        y: overlap(source.signed, index.positions[y].signed) for y in alternatives
    }
    joint = {y: overlap(source.joint, index.positions[y].joint) for y in alternatives}
    a, b = sorted(alternatives, key=signed.__getitem__, reverse=True)[:2]
    c, d = sorted(alternatives, key=joint.__getitem__, reverse=True)[:2]
    ties = (
        slot[local] == slot[alternatives[1]],
        signed[a] == signed[b],
        joint[c] == joint[d],
    )
    return Rewrite(query, local, a, c, joint[c] - joint[d], ties)


def panel(index: Index, rows: list[Request]) -> tuple[list[Rewrite], list[Rewrite]]:
    """Choose at most one opportunity per source word in this corpus."""
    options: dict[str, Rewrite] = {}
    for query in rows:
        word = query.source()
        if word not in options and (rewrite := propose(index, query)) is not None:
            options[word] = rewrite
    matched = [r for r in options.values() if r.nominated()]
    top = sorted(matched, key=lambda r: r.lead, reverse=True)[:24]
    others = [r for r in options.values() if r not in top][:16]
    print(
        len(rows),
        sum(q.source() in index.positions for q in rows),
        len(options),
        len(matched),
    )
    return top, others


def key(query: Request, replacement: str) -> str:
    """Identify a rewrite without revealing which method produced it."""
    return sha256(f"{query.marked()}\t{replacement}".encode()).hexdigest()[:12]


def blind(proposals: set[tuple[Request, str]], filename: str) -> None:
    """Present distinct submissions in reproducible order, with methods hidden."""
    lines = {
        f"{key(query, word)}\t{query.marked()}\t{word}\n" for query, word in proposals
    }
    if len({line[:12] for line in lines}) != len(lines):
        raise RuntimeError("Duplicate question ID")
    OUTPUT.mkdir(exist_ok=True, parents=True)
    (OUTPUT / filename).write_text("".join(sorted(lines)), encoding="utf-8")
    print(len(lines), "distinct rewrites", flush=True)


def main() -> None:
    """Produce the fixed test panel."""
    rows = {name: requests(name, "test") for name in ("brown", "books")}
    index = observe([q for group in rows.values() for q in group])
    print(len(index.positions), "alternative Masses", flush=True)
    print("short rows, in vocabulary, distinct eligible sources, nominations")
    samples = {name: panel(index, group) for name, group in rows.items()}
    cases = [r for top, others in samples.values() for r in top + others]
    blind(
        {(r.query, w) for r in cases for w in (r.local, r.signed, r.joint)}, "blind.tsv"
    )
    evaluate(samples, index)


def evaluate(
    samples: dict[str, tuple[list[Rewrite], list[Rewrite]]], index: Index
) -> None:
    """Split nominated pairs by the rarer Mass's direct use near the other."""
    cases = [r for top, others in samples.values() for r in top + others]
    rates, supported = inspect_training(cases, index.counts, paragraphs())
    groups: dict[str, list[Rewrite]] = {"lower": [], "higher": [], "rest": []}
    report = [
        "corpus\tgroup\tmarked\tlocal\tsigned\tjoint\tlead\tco-use\tsource in slot\tjoint in slot\tsigned overlap\tjoint overlap\n"
    ]
    for name, (top, others) in samples.items():
        ranked = sorted(top, key=rates.__getitem__)
        for group, block in (
            ("lower", ranked[:12]),
            ("higher", ranked[12:]),
            ("rest", others),
        ):
            groups[group].extend(block)
            for r in block:
                slot = index.slots[r.query.slot()]
                source = index.positions[r.query.source()]
                chosen = index.positions[r.joint]
                report.append(
                    f"{name}\t{group}\t{r.query.marked()}\t{r.local}\t{r.signed}\t{r.joint}\t{r.lead:.6f}\t{rates[r]:.6f}\t"
                    f"{slot[r.query.source()]}\t{slot[r.joint]}\t"
                    f"{len(source.signed & chosen.signed)}/{len(source.signed | chosen.signed)}\t"
                    f"{len(source.joint & chosen.joint)}/{len(source.joint | chosen.joint)}\n"
                )
    (OUTPUT / "panel.tsv").write_text("".join(report), encoding="utf-8")
    identifiers = {
        r: (key(r.query, r.local), key(r.query, r.signed), key(r.query, r.joint))
        for r in cases
    }
    score(groups, identifiers, {key(r.query, word) for r, word in supported})


if __name__ == "__main__":
    main()
