"""Ask when the next visible word confirms a change instead of disqualifying a row."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.encyclopedia import tokenize
from ai.training.utterances.measure import absent, cases, sources
from ai.training.utterances.observe import DATA, OUT
from ai.training.utterances.run import Openings, spell, tables
from ai.training.utterances.study import panel
from ai.training.utterances.visible import answer, choose, starts

if TYPE_CHECKING:
    from ai.training.utterances.measure import Row
    from ai.training.utterances.study import Trial

type Panel = dict[int, tuple[Trial, Row]]


def pending(prior: Row, prompt: str, base: str, required: str) -> str:
    """Keep a predicted ending only when the revealed word passes the given check."""
    terms = prior["oneway"].split()
    if len(terms) < 3:
        return base
    if required and prior[required].split()[:1] != prompt.split()[-1:]:
        return base
    return " ".join(terms[1:])


def carry(earlier: Panel, current: Panel, visible: dict[int, list[str]]) -> None:
    """Hold the test ID fixed while giving the procedure one additional word."""
    stats: Counter[str] = Counter()
    for uid in earlier.keys() & current.keys():
        previous, first = earlier[uid]
        item, now = current[uid]
        if previous.prompt + " " + previous.target != item.prompt + " " + item.target:
            raise ValueError("Mismatched tests")
        base = now["oneway"]
        hit = base == item.target
        stats["trials"] += 1
        stats["direct"] += hit
        for label, control in (("blind", ""), ("old", "copy"), ("projected", "oneway")):
            kept = pending(first, item.prompt, base, control)
            stats[label + " gained"] += not hit and kept == item.target
            stats[label + " lost"] += hit and kept != item.target
            stats[label + " right"] += kept == item.target
        if first["oneway"] == previous.target and not hit:
            stats["lost by extending"] += 1
            if uid in visible and visible[uid][-1] == item.target:
                stats["restored by alignment"] += 1
                stats["restored same source"] += visible[uid][1] == first["row"]
    print(dict(stats))


def scrutiny(
    current: Panel, visible: dict[int, list[str]], past: set[int], book: Index
) -> None:
    """Distinguish reusing a change from repeating the entire opening or ending."""
    origins = sources(DATA, {int(row[1]) for row in visible.values()})
    stats: Counter[str] = Counter()
    for uid, row in visible.items():
        item, now = current[uid]
        if row[2] != item.prompt or row[3] != now["oneway"]:
            raise ValueError("Mismatched opening")
        source = origins[int(row[1])]
        exact = row[-1] == item.target
        groups = {
            "all": True,
            "different": item.owner != source.owner
            and r"\N" not in {item.owner, source.owner}
            and abs(uid - source.uid) >= 100,
            "unseen ending": absent(book, item.target),
            "unseen opening": absent(book, item.prompt),
            "at least three words": len(item.target.split()) >= 4,
            "new component": item.group not in past,
        }
        for label, eligible in groups.items():
            if eligible:
                stats[label] += 1
                stats[label + " right"] += exact
    print(dict(stats))


def progress() -> None:
    """Check longer visible openings against the prior held-out questions."""
    prior: Panel = {}
    seen: set[int] = set()
    book = Index(OUT / "normalized")
    for width in (4, 5, 6, 7):
        records = cases(OUT, panel("test", width), f"test-{width}", earlier=False)
        items = {q.uid: (q, r) for q, r in records}
        if width >= 6:
            with (OUT / f"test-{width}-visible.tsv").open(encoding="utf-8") as stream:
                visible = {
                    int(values[0]): values
                    for values in (s.rstrip("\n").split("\t") for s in stream)
                }
            scrutiny(items, visible, seen, book)
            carry(prior, items, visible)
        seen.update(q.group for q, _ in items.values())
        prior = items


def explain(prompt: str) -> None:
    """Show the combined choice for one short utterance."""
    book = Index(DATA / "index")
    prefix = tuple(book.encode(tokenize(prompt).split()))
    width = len(prefix)
    if not 3 <= width <= 11 or min(prefix) <= 0:
        print(prompt, "[no matching row]")
        return
    changes = tables()
    candidates = starts(book, width)
    matches = choose(changes, candidates, [prefix], width)[prefix]
    single = changes.select(Openings(book, [prefix], width).rows(prefix))
    if "paired" in matches or (single is None and "separate" in matches):
        rule = "paired" if "paired" in matches else "separate"
        _, n, outputs = next(answer(book, changes, prefix, {rule: matches[rule]}))
        tail = outputs["walk"]
    elif single:
        rule = "oneway"
        n = single.chosen.row
        tail = spell(book, changes.changed_tail(single.chosen))
    else:
        print(prompt, "[no matching row]")
        return
    start, stop = book.starts[n : n + 2]
    origin = sources(DATA, {n})[n]
    print(
        "Tatoeba",
        origin.uid,
        origin.owner,
        spell(book, tuple(book.text[start : stop - 1])),
    )
    print(rule, prompt, "→", tail)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt")
    arg = parser.parse_args().prompt
    if arg:
        explain(arg)
    else:
        progress()
