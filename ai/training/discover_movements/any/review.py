"""Test freely chosen changes and rival placements with separate blinded readers."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.discover_movements.any.transfer import (
    Tables,
    known_rows,
    lexical,
    proposals,
)
from ai.training.discover_movements.concordance import Pairs
from ai.training.discover_movements.mine import OUT
from ai.training.discover_movements.survey import moved

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.discover_movements.any.transfer import Request
    from ai.training.discover_movements.mine import Aligned, Words

WORK = OUT / "any"
VOTES = Path(__file__).with_name("votes.tsv")
STRONG = 10
SOURCES = ("brown", "books")
RULES = ("movement", "adjacent", "given")


def sample(items: Sequence[Request]) -> list[tuple[str, Request]]:
    """Draw 64 ordinary rows, then up to 24 strong and weak matched pairs."""
    chosen = [("ordinary", q) for q in items[:64]]
    unpaired = [q for q in items[64:] if q.proposal.total < STRONG]
    for q in items[64:]:
        if q.proposal.total < STRONG:
            continue
        x = q.proposal
        n = len(x.move.rows()[0])
        low = [
            p
            for p in unpaired
            if p.proposal.blank == x.blank
            and p.proposal.move.order == x.move.order
            and abs(len(p.proposal.move.rows()[0]) - n) <= 1
        ]
        if not low:
            continue
        other = min(low, key=lambda p: abs(len(p.proposal.move.rows()[0]) - n))
        unpaired.remove(other)
        chosen.extend([("high", q), ("low", other)])
        if len(chosen) == 112:
            break
    return chosen


class Reading(NamedTuple):
    """A single reading hiding the origin and every proposed alternative."""

    move: Aligned

    def display(self) -> str:
        """Keep the complete source and the complete proposed order."""
        return "\t".join(" ".join(w) for w in self.move.rows())

    def uid(self) -> str:
        """Fingerprint the displayed text, including the order of the two rows."""
        return sha256(self.display().encode()).hexdigest()[:16]


class Trial(NamedTuple):
    """Keep the query and each response together for matched evaluation."""

    panel: str
    original: Request
    variants: dict[str, Reading]

    def categories(self) -> Iterator[str]:
        """Check how much of the result belongs to one operation."""
        x = self.original.proposal
        yield self.panel
        if self.panel != "ordinary":
            return
        yield self.original.origin
        yield "strong" if x.total >= STRONG else "weak"
        yield "crossing" if x.blank + 1 in moved(x.move.order) else "fixed"
        yield "same width" if x.same_width else "new width"
        edit = (x.move.order.remove, x.move.order.add)
        if (
            edit == (".", "?")
            and x.move.order.before == (1, 2, 3, 0)
            and x.move.order.after == (2, 1, 3, 0)
        ):
            yield "question"
        elif (
            edit == ("?", ".")
            and x.move.order.before == (1, 2, 3, 0)
            and x.move.order.after == (2, 1, 3, 0)
        ):
            yield "inverse"
        else:
            yield "other"
        for method, reading in self.variants.items():
            if reading.uid() != x.uid():
                yield method + " disagrees"


def alternatives(table: Tables, q: Request) -> dict[str, list[Aligned]]:
    """Compare the same observed movements and all cuts given a movement."""
    p = q.proposal
    a = p.move.rows()[0]
    other = [t.move for t in table.alternatives(a) if lexical(t.move)]
    fixed = [m for m in p.other_cuts() if lexical(m)]
    return {
        "movement": [p.move],
        "adjacent": [p.move, *other],
        "given": [p.move, *fixed],
    }


def choose(table: Pairs, movements: Sequence[Aligned]) -> Reading:
    """Resolve equal positional support in favor of the strongest movement."""
    return Reading(max(movements, key=lambda v: table.score(v.rows()[1])))


def study(part: str) -> list[Trial]:
    """Complete selection before consulting any judgments."""
    table = Tables.prepare()
    known = known_rows()
    data = []
    seen: set[Words] = set()
    for source in SOURCES:
        pool = proposals(table, source, part, known)
        unique = [x for x in pool if x.proposal.move.rows()[0] not in seen]
        selected = sample(unique)
        print("selected", source, len(selected), flush=True)
        for k, q in selected:
            seen.add(q.proposal.move.rows()[0])
            choices = (
                alternatives(table, q)
                if k == "ordinary"
                else {"movement": [q.proposal.move]}
            )
            data.append((k, q, choices))
    direct = Pairs(a.rows()[1] for _, _, d in data for v in d.values() for a in v)
    direct.read()
    rows = []
    for k, q, d in data:
        preferred = {mode: choose(direct, moves) for mode, moves in d.items()}
        rows.append(Trial(k, q, preferred))
    print(Counter(c for row in rows for c in row.categories()))
    return rows


def key(text: str) -> bytes:
    """Shuffle requests without revealing their group or labels."""
    return sha256(text.encode()).digest()


def packets(rows: Sequence[Trial]) -> dict[str, list[Reading]]:
    """Give each reader at most one alternative per source and balance assignments."""
    entries: dict[str, list[Reading]] = defaultdict(list)
    for label in ("a", "b"):
        for t in sorted(
            rows, key=lambda r, s=label: key(s + r.original.proposal.uid())
        ):
            group = {q.uid(): q for q in t.variants.values()}
            names = sorted(
                (label + str(i) for i in range(3)), key=lambda j: len(entries[j])
            )
            uids = sorted(group, key=lambda u, seed=label: key(seed + u))
            for name, uid in zip(names[: len(group)], uids, strict=True):
                entries[name].append(group[uid])
    for name, batch in entries.items():
        batch.sort(key=lambda b, z=name: key(z + "/" + b.uid()))
        if len(batch) != len({q.move.rows()[0] for q in batch}):
            raise ValueError("A reader saw more than one answer per request")
    return dict(entries)


def write(rows: Sequence[Trial], destination: Path) -> None:
    """Offer the same revision once per round to two independent readers."""
    destination.mkdir(exist_ok=True, parents=True)
    for name, batch in packets(rows).items():
        print(name, len(batch))
        with (destination / f"{name}.tsv").open("w", encoding="utf-8") as f:
            for q in batch:
                print(q.uid(), q.display(), sep="\t", file=f)


def collect() -> None:
    """Decode saved reader answers and verify that no grades were added or omitted."""
    answers: dict[str, dict[str, str]] = defaultdict(dict)
    for k in ("a", "b"):
        for i in range(3):
            uidlist = (WORK / f"{k}{i}.tsv").read_text(encoding="utf-8").splitlines()
            expected = {s.split("\t")[0] for s in uidlist}
            for line in (
                (WORK / f"{k}{i}.answers").read_text(encoding="utf-8").splitlines()
            ):
                uid, grade = line.split()
                expected.remove(uid)
                if grade not in {"M", "Q", "D", "U", "B"} or k in answers[uid]:
                    raise ValueError("Bad or repeated grade")
                answers[uid][k] = grade
            if expected:
                raise ValueError("Missing grades")
    with VOTES.open("w", encoding="utf-8") as f:
        for uid, v in sorted(answers.items()):
            print(uid, v["a"], v["b"], sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "packets", "collect"))
    option = parser.parse_args().mode
    if option == "collect":
        collect()
    elif option == "pilot":
        write(study("dev"), WORK / "dev")
    else:
        write(study("train"), WORK)
