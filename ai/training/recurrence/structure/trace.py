"""Display a recorded decision, the contributing introductions and the checks."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.recurrence.demo import text
from ai.training.recurrence.ledger import SOURCE, load, numbers, records, trials
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.structure.audit import candidates
from ai.training.recurrence.structure.collect import WORK, Sites
from ai.training.recurrence.structure.score import Entry

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq, Trial
    from ai.training.recurrence.novel import Exposure
    from ai.training.recurrence.openings import Vocab


def witness(v: Vocab, pool: Sites, number: int) -> None:
    """Show one training site and its original continuation."""
    r, q, w, h = pool.raw[4 * number : 4 * number + 4]
    left = pool.starts[r]
    right = pool.starts[r + 1]
    line = pool.text[left:right]
    label = "no return" if h == 6 else f"return at +{h}"
    print("Site", number, "row", r, "cut", q, label)
    print(
        "    [",
        text(v, tuple(line[:w])),
        "]",
        text(v, tuple(line[w:q])),
        "|",
        text(v, tuple(line[q : q + 6 + w])),
    )


def verify(split: str, row: int, q: int, sites: set[int]) -> None:
    """Report the first matching location or its absence."""
    for d in records(WORK / f"{split}.cases"):
        if (int(d["row"]), int(d["cut"])) != (row, q) or d["method"] != "move":
            continue
        print(
            "Move votes",
            d["sites"],
            "distinct Y",
            d["distinct_x"],
            "smallest span",
            d["width"],
        )
        n = int(d["number"])
        locations = next(
            z for i, z in enumerate(records(WORK / f"{split}.locations")) if i == n
        )
        for key, value in locations.items():
            if numbers(value)[0] >= 0:
                print("  ", key, value)
        if numbers(locations["whole"])[0] < 0:
            print("No complete passage by replacing both occurrences of X.")
        sites.add(int(d["nearest"]))
        break


def display(v: Vocab, choices: dict[str, Seq], answer: Seq) -> None:
    """Show actual replies with one label per decision."""
    for method, words in choices.items():
        print(method.ljust(12), text(v, words))
    print("reference   ", text(v, answer))


def exact_first(
    v: Vocab, split: str, t: Trial, pool: Sites, seen: dict[Seq, Exposure]
) -> set[int]:
    """Show the matched-pool choices and first site of their moving vote."""
    row, q = t.row, t.cut
    records_here = records(WORK / f"{split}.exact.tsv")
    e = next(x for x in records_here if (int(x["row"]), int(x["cut"])) == (row, q))
    print(
        "Exact first",
        e["sites"],
        "sites, matched",
        e["matched"],
        "entire P",
        e["exact"],
    )
    for label in ("literal", "after", "move", "column", "after_step", "step"):
        print("    ", label.ljust(12), text(v, numbers(e[label])))
    value = numbers(e["move"])
    if value in seen:
        print("Exact first reply witness", seen[value].paragraph, seen[value].start)
    print("Exact first winning vote", e["move_vote"])
    first = numbers(e["move_vote"])[2]
    if int(e["sites"]) > 5:
        return {first}
    group = {
        i
        for i, s in candidates(pool, t.data, t.visible)
        if (s[0] == 0 if e["exact"] == "1" else -s[2] == int(e["matched"]))
    }
    if len(group) != int(e["sites"]) or first not in group:
        raise ValueError("Cannot recover all contributors")
    print("All Exact first sites", *sorted(group))
    return group


def run(split: str, row: int, q: int) -> None:
    """Trace one cut in an article opening from the original ledger."""
    v = load(split)
    near = records(WORK / f"{split}.nearest")
    with (WORK / f"{split}.prefix").open(encoding="utf-8") as f:
        for t, candidate, evidence in zip(trials(split, v), near, f, strict=True):
            if (t.row, t.cut) == (row, q):
                m, p = candidate, evidence
                break
        else:
            raise ValueError("No eligible trial here")
    with (SOURCE / f"{split}.ids").open(encoding="utf-8") as f:
        page = next(x.strip() for i, x in enumerate(f) if i == row)
    w, b, c = (int(t.data[k]) for k in ("w", "b", "c"))
    print("Page", page, "article", row, "cut", q)
    print("Prompt", text(v, t.visible))
    print("X", text(v, t.visible[:w]))
    print("B", text(v, t.visible[w : w + b]), "... C", text(v, t.visible[-c:]))
    seen = exposures(split)
    x = seen[t.visible[:w]]
    out = t.replies["move"]
    if 0 not in out:
        print("Move reply witness", seen[out].paragraph, seen[out].start)
    print("X witness", x.paragraph, x.start)
    print("P witness", p.strip())
    display(v, Entry(t, m, numbers(p)[0] < 0, x.paragraph < 0).choices(), t.answer)
    first = t.vote("move").first
    print("First Move site", first)
    print("Closest vote", m["chosen"], "gap", m["gap"], "from", m["count"], "sites")
    pool = Sites()
    sites = {first, int(m["chosen"])} | exact_first(v, split, t, pool, seen)
    verify(split, row, q, sites)
    for i in sorted(sites):
        witness(v, pool, i)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("row", type=int)
    parser.add_argument("cut", type=int)
    args = parser.parse_args()
    run(args.split, args.row, args.cut)
