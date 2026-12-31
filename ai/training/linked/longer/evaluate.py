"""Score complete endings and check the effect of exposing two more words."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.linked.continuation.audit import change
from ai.training.linked.continuation.movement import difference
from ai.training.linked.continuation.panel import Prompt
from ai.training.linked.longer.collect import OUT
from ai.training.linked.longer.index import FORMS
from ai.training.linked.longer.panel import links, old_groups
from ai.training.linked.longer.study import Witness
from ai.training.linked.questions import utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.questions import Table, Words

PRIMARY = "wide"


class Key(NamedTuple):
    """One prompt and every accepted answer ID."""

    panel: str
    group: int
    source: int
    targets: tuple[int, ...]


class Trial(NamedTuple):
    """A prediction together with its independently held-out references."""

    ids: Key
    prompt: Prompt
    answers: set[Words]
    guesses: dict[str, Words]
    chosen: dict[str, Witness]
    possible: set[str]
    fallback: bool
    reverse: dict[str, Words]

    def new(self, ending: Words) -> Words:
        """Find positions whose Masses are absent from the entire given prompt."""
        given = self.prompt.source + self.prompt.prefix
        return tuple(w for w in ending if w[0].isalnum() and w not in given)

    def required(self) -> int:
        """Take the smallest number of new positions required by any reference."""
        return min(len(self.new(r)) for r in self.answers)


def keys(part: str, rows: Table) -> Iterator[Key]:
    """Verify links and disjointness at the level used for sampling."""
    previous = old_groups(part, rows)
    seen: set[tuple[str, int]] = set()
    edges = {name: set(e) for name, e in links(part).items()}
    with (OUT / f"{part}.ids").open(encoding="utf-8") as data:
        for line in data:
            name, g, uid, *bs = line.split()
            record = Key(name, int(g), int(uid), tuple(map(int, bs)))
            if record.group in previous or (name, record.group) in seen:
                raise ValueError("Reused group")
            seen.add((name, record.group))
            if not bs or rows[record.source].group != record.group:
                raise ValueError("Wrong source")
            for b in record.targets:
                pair = (min(record.source, b), max(record.source, b))
                if rows[b].group != record.group or pair not in edges[name]:
                    raise ValueError("Wrong reference")
            yield record


def forms() -> list[Words]:
    """Look up the Masses needed to decode any exchange."""
    with FORMS.open(encoding="utf-8") as data:
        return [
            tuple(map(sys.intern, s.split())) for s, _ in (s.split("\t") for s in data)
        ]


def possible(
    offered: dict[str, list[list[int]]],
    targets: set[tuple[int, Words]],
    vocabulary: list[Words],
) -> set[str]:
    """Find the references reachable under any offered exchange."""
    hits: set[str] = set()
    direct: set[tuple[int, int]] = set()
    for name in ("direct", "common", "mix"):
        for n, y in offered.get(name, ()):
            if (n, vocabulary[y]) not in targets:
                continue
            hits.add(name)
            if name == "direct":
                direct.add((n, y))
                if n <= 3 and len(vocabulary[y]) <= 3:
                    hits.add("short")
            elif (n, y) not in direct:
                hits.add(name + "_new")
    return hits


def decode(
    text: str, keys: Key, rows: Table, vocabulary: list[Words]
) -> Iterator[Trial]:
    """Check each supplied prefix against every linked alternative before scoring."""
    for step, item in enumerate(json.loads(text)):
        if item is None:
            continue
        a, p = map(tuple, item["given"])
        if a != rows[keys.source].words or len(p) != difference(a, p) + 1 + 2 * step:
            raise ValueError("Wrong question")
        if any(rows[i].words[: len(p)] != p for i in keys.targets):
            raise ValueError("Prefix does not match reference")
        actual = {rows[i].words[len(p) :] for i in keys.targets}
        target = {(len(x), y) for x, y in (change(a, p + r) for r in actual)}
        reachable = possible(item["offers"], target, vocabulary)
        predictions = {k: tuple(v) for k, v in item["endings"].items()}
        chosen = {k: Witness(*v) for k, v in item["applied"].items()}
        if (
            predictions["wide"] in actual
            and "wide" in chosen
            and "direct" not in reachable
        ):
            raise ValueError("Chosen exchange absent from offers")
        yield Trial(
            keys,
            Prompt(a, p),
            actual,
            predictions,
            chosen,
            reachable,
            not item["protected"] and item["prior"] == "0",
            {k: tuple(v) for k, v in item.get("reverse", {}).items()},
        )


def read(part: str, rows: Table) -> Iterator[tuple[Trial, Trial | None]]:
    """Verify all initial questions and their optional extra clues."""
    vocabulary = forms()
    with (OUT / f"{part}.jsonl").open(encoding="utf-8") as saved:
        for line, k in zip(saved, keys(part, rows), strict=True):
            records = decode(line, k, rows, vocabulary)
            first = next(records)
            extra = next(records, None)
            r = next(iter(first.answers))
            expected = (
                len(first.answers) == 1
                and all(w[0].isalnum() for w in r[:2])
                and any(w[0].isalnum() for w in r[2:])
            )
            if expected != (extra is not None):
                raise ValueError("Missing paired comparison")
            yield first, extra


def tags(t: Trial, rows: Table) -> Iterator[str]:
    """Define subsets by what the prompt or reference demands."""
    yield "all"
    if t.fallback:
        yield "no_prior"
    n = t.required()
    if n == 0:
        return
    yield "new"
    yield "need_" + str(min(n, 3))
    if min(len(set(t.new(r))) for r in t.answers) >= 3:
        yield "distinct_3"
    if all(rows[i].owner != "CK" for i in (t.ids.source, *t.ids.targets)):
        yield "new_no_ck"
    if all(
        "'" not in w for r in t.answers for w in t.prompt.source + t.prompt.prefix + r
    ):
        yield "new_no_apostrophe"


def score(t: Trial) -> Counter[str]:
    """Credit exact endings and next tokens. Empty answers receive zero."""
    s: Counter[str] = Counter(N=1)
    base = t.guesses["base"] in t.answers
    short = t.guesses["short"] in t.answers
    for method in t.possible:
        s["possible_" + method] += 1
    for name, ending in t.guesses.items():
        ok = ending in t.answers
        new = len(t.new(ending))
        s[name] += ok
        s[name + "_next"] += any(ending[:1] == r[:1] for r in t.answers)
        s[name + "_given"] += bool(ending)
        s[name + "_applied"] += name in t.chosen
        s[name + "_changes"] += ending != t.guesses["base"]
        s[name + "_adds"] += ok and not base
        s[name + "_loses"] += base and not ok
        s[name + "_extends"] += ok and not short
        s[name + "_breaks"] += short and not ok
        s[name + "_supplied_3"] += new >= 3
        s[name + "_exact_3"] += new >= 3 and ok
    for method in ("common", "common_new"):
        other = method.replace("common", "mix")
        if t.guesses[method] and t.guesses[other]:
            genuine = t.guesses[method] in t.answers
            shuffled = t.guesses[other] in t.answers
            s[method + "_paired"] += 1
            s[method + "_only"] += genuine and not shuffled
            s[method + "_both"] += genuine and shuffled
            s[other + "_only"] += shuffled and not genuine
    return s


def paired(a: Trial, b: Trial) -> Counter[str]:
    """Judge the same remaining suffix whether the two intervening words are given or inferred."""
    stats: Counter[str] = Counter(N=1)
    for k, later in b.guesses.items():
        early = a.guesses[k]
        exact = early in a.answers
        tail = early[2:] in b.answers
        extended = later in b.answers
        stats[k + "_whole"] += exact
        stats[k + "_tail"] += tail
        stats[k + "_extra"] += extended
        stats[k + "_gain"] += extended and not tail
        stats[k + "_loss"] += tail and not extended
        reverse = b.reverse[k] in b.answers
        stats[k + "_reverse"] += reverse
        stats[k + "_order_gain"] += extended and not reverse
        stats[k + "_order_loss"] += reverse and not extended
    return stats


def report(part: str) -> None:
    """Write all controls and cohorts, keeping the types of link separate."""
    rows = utterances(part)
    groups: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for a, b in read(part, rows):
        panel = a.ids.panel
        counts = score(a)
        for cohort in tags(a, rows):
            groups[(panel, cohort)].update(counts)
        if b:
            both = paired(a, b)
            groups[(panel, "paired")].update(both)
            if a.required() >= 3:
                groups[(panel, "paired_3")].update(both)
    with (OUT / f"{part}.results").open("w", encoding="utf-8") as out:
        for (name, section), s in sorted(groups.items()):
            print(name, section, json.dumps(dict(s), sort_keys=True), file=out)
            if section in {"all", "new", "need_3", "no_prior"}:
                print(
                    name,
                    section,
                    *[
                        s[x]
                        for x in [
                            "N",
                            "shift",
                            "base",
                            "short",
                            "wide",
                            "wide_adds",
                            "wide_loses",
                            "wide_supplied_3",
                            "wide_exact_3",
                        ]
                    ],
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    report(parser.parse_args().part)
