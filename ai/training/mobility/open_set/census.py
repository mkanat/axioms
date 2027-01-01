"""Census of bounded whole-window sets after the concentration check."""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from typing import NamedTuple

from .generate import HERE, WORK, digest, gaps
from .review import collect, table
from .sample import LABELS, display
from .score import percent


class SetRow(NamedTuple):
    """Selections are nested by whole-set width."""

    label: str
    gap: int
    word: str
    width: int
    key: str


def cases() -> list[SetRow]:
    """Do not select members within a qualifying set."""
    result = []
    for label in LABELS:
        groups: dict[int, list[str]] = defaultdict(list)
        for line in (WORK / (label + ".tsv")).read_text().splitlines():
            k, w, _, _, f = line.split()
            if f == "1":
                groups[int(k)].append(w)
        for i, words in groups.items():
            if len(words) > 50:
                continue
            q = gaps()[i]
            for w in words:
                key = (
                    "exact"
                    if w == q.tokens[q.i].casefold()
                    else digest(display(i, w))[:16]
                )
                result.append(SetRow(label, i, w, len(words), key))
    return result


def prepare() -> None:
    """Hide widths, prior votes and test labels."""
    known = {r["id"] for r in table("votes.tsv")}
    pool = sorted(
        {
            display(r.gap, r.word)
            for r in cases()
            if r.key != "exact" and r.key not in known
        },
        key=digest,
    )
    for j in range(3):
        rows = pool[j::3]
        print(j, len(rows))
        (WORK / f"c{j}.blind").write_text(
            "".join(f"{i // 10:03}.{i % 10} {s}\n" for i, s in enumerate(rows))
        )


def report() -> None:
    """Summarize the full set without estimating any unobserved labels."""
    votes = {
        r["id"]: r["final"]
        for filename in ("votes.tsv", "cvotes.tsv")
        for r in table(filename)
    }
    votes["exact"] = "E"
    rows = cases()
    with (HERE / "members.tsv").open("w", encoding="utf-8") as f:
        print("size", "gap", "word", "width", "id", "grade", sep="\t", file=f)
        for r in rows:
            print(*r, votes[r.key], sep="\t", file=f)
    with (HERE / "census.tsv").open("w", encoding="utf-8") as f:
        print(
            *[
                "size",
                "half",
                "cap",
                "gaps",
                "docs",
                "all_pass",
                "candidates",
                "exact",
                "P",
                "F",
                "U",
                "rate",
                "alternative",
            ],
            sep="\t",
            file=f,
        )
        for label in LABELS:
            for half in ("a", "b", "ab"):
                for cap in (1, 5, 10, 20, 50):
                    selection = [
                        r
                        for r in rows
                        if r.label == label
                        and gaps()[r.gap].half in half
                        and r.width <= cap
                    ]
                    print(
                        label, half, cap, *summary(selection, votes), sep="\t", file=f
                    )


def summary(rows: list[SetRow], votes: dict[str, str]) -> list[int | str]:
    """Count candidate and set outcomes separately."""
    c = Counter(votes[r.key] for r in rows)
    ids = {r.gap for r in rows}
    failed = {r.gap for r in rows if votes[r.key] not in {"P", "E"}}
    return [
        len(ids),
        len({gaps()[k].doc for k in ids}),
        len(ids - failed),
        len(rows),
        c["E"],
        c["P"],
        c["F"],
        c["U"],
        percent(c["E"] + c["P"], len(rows)),
        percent(c["P"], len(rows) - c["E"]),
    ]


if __name__ == "__main__":
    if "collect" in sys.argv:
        collect("c")
    elif "report" in sys.argv:
        report()
    else:
        prepare()
