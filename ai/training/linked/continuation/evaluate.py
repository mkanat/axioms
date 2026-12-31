"""Count exact open endings, newly supplied words and prompt interventions."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.linked.continuation.panel import OUT, Prompt, previous
from ai.training.linked.continuation.study import origins
from ai.training.linked.questions import utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.questions import Table, Words

PRIMARY = "start"


class Trial(NamedTuple):
    """A numbered proposal and all matching linked completions."""

    panel: str
    group: int
    source_id: int
    targets: tuple[int, ...]
    query: Prompt
    answers: set[Words]
    guesses: dict[str, Words]
    moves: set[str]
    steps: tuple[tuple[Words, Words, int], ...]
    proposals: set[Words]
    after: str


def read(part: str, k: int, rows: Table) -> Iterator[Trial]:
    """Verify inputs and groups before opening the linked alternatives."""
    used = previous(part, rows)
    seen: set[tuple[str, int]] = set()
    with (
        (OUT / f"{part}-{k}.jsonl").open(encoding="utf-8") as data,
        (OUT / f"{part}-{k}.ids").open(encoding="utf-8") as labels,
    ):
        for line, record in zip(data, labels, strict=True):
            output = json.loads(line)
            panel, g, i, *rest = record.split()
            group, uid = int(g), int(i)
            targets = tuple(map(int, rest))
            a, p = map(tuple, output["input"])
            if group in used or (panel, group) in seen or rows[uid].group != group:
                raise ValueError("Overlapping groups")
            seen.add((panel, group))
            if rows[uid].words != a or len(p) != k or a[:k] == p:
                raise ValueError("Changed input")
            if any(rows[j].words[:k] != p or rows[j].group != group for j in targets):
                raise ValueError("Wrong partner")
            yield Trial(
                panel,
                group,
                uid,
                targets,
                Prompt(a, p),
                {rows[j].words[k:] for j in targets},
                {name: tuple(words) for name, words in output["endings"].items()},
                set(output["moves"]),
                tuple((tuple(x), tuple(y), c) for x, y, _, _, c in output["steps"]),
                set(map(tuple, output["candidates"])),
                output["after"],
            )


def tags(t: Trial, following: Counter[str]) -> Iterator[str]:
    """Classify the requested completion independently of the outcome."""
    a, p = t.query
    yield "all"
    if a[len(p) :] in t.answers:
        yield "same"
    elif any(a[-len(r) :] == r for r in t.answers):
        yield "shifted"
    else:
        yield "not_suffix"
    if any(sorted(a) == sorted(p + r) for r in t.answers):
        yield "reordered"
    if all(any(w[0].isalnum() and w not in a + p for w in r) for r in t.answers):
        yield "new"
        if all("'" not in w for r in t.answers for w in a + p + r):
            yield "no_apostrophe"
        if all(r[0][0].isalnum() and r[0] not in a + p for r in t.answers):
            yield "new_first"
        if all(r[0] not in following for r in t.answers):
            yield "unseen_first"
    if all(len(r) >= 3 for r in t.answers):
        yield "three"
    if all(r[0] not in following for r in t.answers):
        yield "unseen"


def summary(t: Trial) -> Counter[str]:
    """Give no credit for a different ending or an abstention."""
    s: Counter[str] = Counter({"N": 1})
    s["modal"] = int(any(t.after == r[0] for r in t.answers))
    s["proposed"] = int(bool(t.proposals))
    s["available"] = int(bool(t.proposals & t.answers))
    s["several"] = int(len(t.steps) > 1)
    s["moves"] = int(PRIMARY in t.moves)
    s["move_hit"] = int(PRIMARY in t.moves and t.guesses[PRIMARY] in t.answers)
    s["fresh_context_hit"] = int(
        PRIMARY not in t.moves
        and bool(t.steps)
        and not t.steps[-1][2]
        and t.guesses[PRIMARY] in t.answers
    )
    for method, ending in t.guesses.items():
        hit = ending in t.answers
        s[method] = int(hit)
        s[method + "_1"] = int(any(ending[:1] == r[:1] for r in t.answers))
        s[method + "_3"] = int(any(ending[:3] == r[:3] for r in t.answers))
        s[method + "_gain"] = int(hit and t.guesses["align"] not in t.answers)
        s[method + "_loss"] = int(not hit and t.guesses["align"] in t.answers)
        s[method + "_wins"] = int(hit and t.guesses[PRIMARY] not in t.answers)
        s[method + "_losses"] = int(not hit and t.guesses[PRIMARY] in t.answers)
    return s


def pairs(items: list[Trial]) -> Iterator[tuple[Trial, Trial]]:
    """Hold the supplied prefix exactly fixed and require different next words."""
    pool: dict[Words, list[Trial]] = defaultdict(list)
    for t in sorted(items, key=lambda t: number("pair " + str(t.group))):
        if len({r[0] for r in t.answers}) != 1:
            continue
        pending = pool[t.query.prefix]
        for i, u in enumerate(pending):
            if next(iter(t.answers))[0] != next(iter(u.answers))[0]:
                yield pending.pop(i), t
                break
        else:
            pending.append(t)


def contrast(items: list[Trial]) -> Counter[str]:
    """Measure recoveries of both first words, both complete tails and crossings."""
    stats: Counter[str] = Counter()
    for a, b in pairs(items):
        left = next(iter(a.answers))[0]
        right = next(iter(b.answers))[0]
        stats["N"] += 1
        for method in ("copy", "shift", "mass", "count", PRIMARY):
            p, q = a.guesses[method], b.guesses[method]
            stats[method + "_both"] += p[:1] == (left,) and q[:1] == (right,)
            stats[method + "_crossed"] += p[:1] == (right,) and q[:1] == (left,)
            stats[method + "_same"] += p[:1] == q[:1]
            stats[method + "_tails"] += p in a.answers and q in b.answers
    return stats


def report(part: str, widths: list[int]) -> None:
    """Show every outcome by reference type and prefix width."""
    rows = utterances(part)
    cases = {k: list(read(part, k, rows)) for k in widths}
    after = origins({t.query.prefix for values in cases.values() for t in values})
    for k, items in cases.items():
        grouped: dict[tuple[str, str], list[Trial]] = defaultdict(list)
        for t in items:
            for name in tags(t, after[t.query.prefix]):
                grouped[(t.panel, name)].append(t)
        totals = {key: Counter() for key in grouped}
        for key, group in grouped.items():
            for t in group:
                totals[key].update(summary(t))
        output = OUT / f"{part}-{k}.results"
        with output.open("w", encoding="utf-8") as stream:
            for (panel, name), counts in sorted(totals.items()):
                print(
                    panel, name, json.dumps(dict(counts), sort_keys=True), file=stream
                )
                if name in {"new_first", "all"}:
                    print(
                        panel,
                        "pairs_" + name,
                        json.dumps(
                            dict(contrast(grouped[(panel, name)])), sort_keys=True
                        ),
                        file=stream,
                    )
                if name not in {
                    "all",
                    "new",
                    "not_suffix",
                    "no_apostrophe",
                    "reordered",
                }:
                    continue
                print(
                    k,
                    panel,
                    name,
                    {
                        m: counts[m]
                        for m in (
                            "N",
                            "copy",
                            "shift",
                            "mass",
                            "count",
                            "uses",
                            "once",
                            "required",
                            "align",
                            "exact",
                            "position",
                            "start",
                            "width",
                            "modal",
                            "start_1",
                        )
                    },
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    parser.add_argument("widths", type=int, nargs="*", default=[1, 2, 3])
    args = parser.parse_args()
    report(args.part, args.widths)
