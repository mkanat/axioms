"""Score next-name completions, six-part sentences and missing-state trials."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.regions.generate import (
    OUTPUT,
    PANELS,
    Extension,
    Initial,
    Start,
    compose,
    expected,
)
from ai.training.paragraph_facts.transfer.clauses import leaders
from ai.training.paragraph_facts.transfer.discover import PANEL
from ai.training.paragraph_facts.transfer.evaluate import Facts, keys
from ai.training.paragraph_facts.transfer.returning import middle

if TYPE_CHECKING:
    from collections.abc import Iterator

DIGESTS = {
    "states.tsv": "16724762bfa00a6b93e07166e29991765fa9fe3a746209b923b247d1d0de4caa",
    "extra-states.tsv": "0de1c33feb9371290ac34f3dbbd1d728c268dd9944127e2b672c089af06a147e",
    "extra-answers.tsv": "44eb68980ae27fe3394eae947d78d8e5f88df1cd79b2e1719cafedeca366062b",
}
type Pair = tuple[str, str]
type Metrics = Counter[str]


def raw(name: str) -> Iterator[list[str]]:
    """Read only the fixed reference projections."""
    data = (PANEL / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError("Changed reference file")
    for line in data.decode().splitlines():
        yield line.split("\t")


def folded(text: str) -> str:
    """Score whole strings case-insensitively under the corpus tokenizer."""
    return tokenize(text).casefold()


def state(country: str, value: str) -> str:
    """Limit the task to US events with a standard full name available."""
    return folded(value) if country == "USA" and value and value != "<unmapped>" else ""


def labels() -> dict[str, tuple[Facts, Pair]]:
    """Require the same keys and order as the two complete rosters."""
    facts = keys("baseball")
    for code, a, b, x, y in raw("extra-answers.tsv"):
        if code in facts:
            raise ValueError("Duplicate key")
        facts[code] = Facts((folded(x), folded(y)), (a, b))
    results = {}
    for file in ("states.tsv", "extra-states.tsv"):
        for code, c, d, _, _, a, b in raw(file):
            results[code] = facts[code], (state(c, a), state(d, b))
    if list(results) != [code for _, code, _ in expected()]:
        raise ValueError("Mismatched records")
    return results


class Trial(NamedTuple):
    """An unaltered saved sentence and its separate targets."""

    initial: Initial
    proposals: tuple[Extension, Extension]
    sentence: str
    cities: Facts
    states: Pair


def trials() -> Iterator[Trial]:
    """Check order and every assembled string before computing any totals."""
    refs = labels()
    shape = leaders()["01"][0]
    with middle("clause").open(encoding="utf-8") as stream:
        connector = next(stream).split("\t")[0]
    with OUTPUT.open(encoding="utf-8") as stream:
        for row, line in zip(expected(), stream, strict=True):
            (part, key, name, p, x, y), (a, b), text = json.loads(line)
            if tuple(row) != (part, key, name):
                raise ValueError("Unexpected subject")
            start = Initial(part, key, name, p, Start(*x), Start(*y))
            pair = Extension(*a), Extension(*b)
            if compose(shape, connector, start, pair) != text:
                raise ValueError("Sentence mismatch")
            yield Trial(start, pair, text, *refs[key])


def offers(point: Start, ext: Extension, other: Extension) -> dict[str, str]:
    """Keep U fixed while changing how to continue it."""
    return {
        "combined": ext.chosen(),
        "strict": ext.chosen() if point.strict else "",
        "local": ext.local,
        "anywhere": ext.anywhere,
        "shared": ext.shared,
        "shifted": ext.shifted,
        "popular": ext.popular,
        "copy": point.name,
        "combined_shifted": ext.local or ext.shifted,
        "combined_popular": ext.local or ext.popular,
        "combined_copy": ext.local or point.name,
        "combined_other": ext.local or (other.shared if point.name else ""),
        "combined_repeated": ext.local or ext.repeated,
    }


def four(q: Trial, counts: Metrics) -> None:
    """Keep the earlier four-field test distinct from US state scoring."""
    first, last = q.initial.first, q.initial.last
    counts["all"] += 1
    counts["headings"] += bool(q.initial.page)
    current = Facts(
        (first.name.casefold(), last.name.casefold()), (first.year, last.year)
    )
    lead = Facts(
        (first.lead.casefold(), last.lead.casefold()), (first.opening, last.opening)
    )
    old = Facts((first.before.casefold(), last.before.casefold()), current.years)
    for method, answer in (("current", current), ("lead", lead), ("old", old)):
        counts[method + "_given"] += answer.complete
        counts[method + "_cities"] += answer.place == q.cities.place
        counts[method + "_four"] += answer == q.cities
        counts[method + "_gained"] += current == q.cities and answer != q.cities
        counts[method + "_lost"] += current != q.cities and answer == q.cities
    if first.strict and last.strict:
        counts["strict_given"] += current.complete
        counts["strict_four"] += current == q.cities


def score(
    q: Trial, i: int, seen: str, counts: Metrics, methods: dict[str, Metrics]
) -> dict[str, bool]:
    """Separate available letters, inferred positions and article-absent cases."""
    s = (q.initial.first, q.initial.last)[i]
    ext = q.proposals[i]
    target = q.states[i]
    if not target:
        return {}
    city = s.name.casefold() == q.cities.place[i]
    missing = bool(q.initial.page) and f" {target} " not in seen
    test = city and not ext.local
    counts["events"] += 1
    counts["city"] += city
    counts["city_absent"] += city and missing
    counts["missing_any"] += missing
    counts["city_without_local"] += test
    counts["city_missing_entire"] += test and missing
    forecast = offers(s, ext, q.proposals[1 - i])
    right = {}
    for method, value in forecast.items():
        r = methods[method]
        ok = value.casefold() == target
        right[method] = ok
        r["offered"] += bool(value)
        r["state"] += ok
        r["both"] += ok and city
        r["three"] += ok and city and s.year == q.cities.years[i]
        r["nonlocal_offered"] += test and bool(value)
        r["nonlocal_hit"] += test and ok
        r["absent_offered"] += test and missing and bool(value)
        r["absent_hit"] += test and missing and ok
    if ext.local:
        for check, confirmed in (
            ("intact", ext.corroborated),
            ("rotated", ext.displaced),
        ):
            counts[check + "_given"] += confirmed
            counts[check + "_exact"] += confirmed and city and right["local"]
    if test:
        counts["inferred_gain"] += right["shared"] and not right["shifted"]
        counts["inferred_loss"] += right["shifted"] and not right["shared"]
    return right


def both(
    q: Trial,
    correct: list[dict[str, bool]],
    counts: Metrics,
    methods: dict[str, Metrics],
) -> None:
    """Compare complete, same-state and different-state cases on fixed people."""
    if not all(q.states):
        return
    x, y = q.initial.first, q.initial.last
    distinct = q.states[0] != q.states[1]
    counts["people"] += 1
    counts["matched"] += bool(q.initial.page)
    counts["different"] += distinct
    names = x.name.casefold(), y.name.casefold()
    whole = Facts(names, (x.year, y.year)) == q.cities
    counts["four"] += whole
    counts["distinct_city"] += q.cities.place[0] != q.cities.place[1]
    first, last = correct
    candidates = offers(x, *q.proposals)
    second = offers(y, *reversed(q.proposals))
    for method in first:
        r = methods[method]
        complete = all((x.year, y.year, candidates[method], second[method]))
        if method == "combined" and complete != bool(q.sentence):
            raise ValueError("Missing full continuation")
        ok = first[method] and last[method] and whole
        r["complete"] += complete
        r["states"] += first[method] and last[method]
        r["six"] += ok
        r["different"] += ok and distinct
        r["different_city"] += ok and names[0] != names[1]
        r["up"] += first["combined"] and last["combined"] and whole and not ok
        r["down"] += ok and not (first["combined"] and last["combined"])


def report() -> None:
    """Print each cohort separately on all eligible records."""
    columns = [
        "offered",
        "state",
        "both",
        "three",
        "nonlocal_offered",
        "nonlocal_hit",
        "absent_offered",
        "absent_hit",
        "complete",
        "states",
        "six",
        "different",
        "different_city",
        "up",
        "down",
    ]
    books = Articles("train")
    group = {part: Counter[str]() for part in PANELS}
    table: dict[str, dict[str, Metrics]] = {p: defaultdict(Counter) for p in PANELS}
    for q in trials():
        part = q.initial.cohort
        record = group[part]
        results = table[part]
        four(q, record)
        source = ""
        if q.initial.page:
            rows = books.paragraphs(books.by_id(q.initial.page))
            source = "\n".join(" " + v.casefold() + " " for v in rows)
        correct = [score(q, i, source, record, results) for i in range(2)]
        both(q, correct, record, results)
    for part in PANELS:
        print(part, dict(group[part]))
        print("method", *columns)
        for name, row in table[part].items():
            print(name, *(row[c] for c in columns))


if __name__ == "__main__":
    report()
