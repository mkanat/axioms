"""Check whether frequent edits or cross-component copies explain the scores."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import words
from ai.training.rephrase.exchanges import DATA, OUT, TRAIN
from ai.training.rephrase.score import categories, rows, trim
from ai.training.rephrase.summary import decode, read

if TYPE_CHECKING:
    from ai.training.rephrase.exchanges import Words
    from ai.training.rephrase.score import Row


def balance(
    source: dict[int, Row],
    outputs: dict[int, dict[str, Words]],
    *,
    direct: bool,
    method: str,
) -> None:
    """Weight each eligible pair, each spelling change and each component equally."""
    per_pair: Counter[int] = Counter()
    by_change: dict[tuple[Words, Words], list[float]] = defaultdict(list)
    by_group: dict[int, list[float]] = defaultdict(list)
    nonmodal: dict[int, set[Words]] = defaultdict(set)
    owners: dict[int, set[Words]] = defaultdict(set)
    with (DATA / "test.links").open(encoding="utf-8") as links:
        for line in links:
            i, j, eng, shared = map(int, line.split())
            if bool(eng) != direct or (not eng and shared < 2):
                continue
            a, b = source[i], source[j]
            if a.plain == b.plain:
                continue
            if a.owner != b.owner and r"\N" not in {a.owner, b.owner}:
                owners[i].add(b.text)
                owners[j].add(a.text)
            edit = trim(a.text, b.text)
            labels = set(categories(edit))
            if "that" not in labels:
                nonmodal[i].add(b.text)
                nonmodal[j].add(a.text)
            if "exchange" not in labels:
                continue
            hit = int(outputs[i].get(method) == b.text) + int(
                outputs[j].get(method) == a.text
            )
            per_pair[hit] += 1
            slot = min(edit.old, edit.new), max(edit.old, edit.new)
            by_change[slot].append(hit / 2)
            by_group[a.group].append(hit / 2)
    print(
        "direct" if direct else "indirect",
        method,
        per_pair.total(),
        "pairs",
        dict(per_pair),
    )
    print(
        "by direction", sum(k * n for k, n in per_pair.items()) / (2 * per_pair.total())
    )
    print(
        "changes",
        len(by_change),
        sum(any(v) for v in by_change.values()),
        mean(map(mean, by_change.values())),
    )
    print("groups", len(by_group), mean(map(mean, by_group.values())))
    for tag, chosen in (("without that", nonmodal), ("different owners", owners)):
        print(
            tag,
            len(chosen),
            {
                name: sum(outputs[i].get(name) in goals for i, goals in chosen.items())
                for name in ("free", "dominant", "either")
            },
        )


def reviewed(
    source: dict[int, Row],
) -> tuple[dict[str, tuple[str, str]], dict[str, bool], set[tuple[int, str]], set[str]]:
    """Find the reviewed forms already in training and the actual reference list."""
    folder = OUT / "test-review"
    display: dict[str, tuple[str, str]] = {}
    for n in range(6):
        for line in (folder / f"read{n}.tsv").read_text(encoding="utf-8").splitlines():
            uid, original, new = line.split("\t")
            display[uid] = original, new
    ratings: dict[str, bool] = {}
    for line in (
        Path(__file__).with_name("ratings.tsv").read_text(encoding="utf-8").splitlines()
    ):
        uid, x, y = line.split("\t")
        ratings[uid] = x == y == "3"
    linked: set[tuple[int, str]] = set()
    with (DATA / "test.links").open(encoding="utf-8") as links:
        for line in links:
            i, j, d, shared = map(int, line.split())
            if d or shared >= 2:
                linked.add((i, " ".join(source[j].text)))
                linked.add((j, " ".join(source[i].text)))
    wanted = {words(new) for _, new in display.values()}
    with TRAIN.open(encoding="utf-8") as f:
        old = {text for line in f if (text := words(line)) in wanted}
    return display, ratings, linked, old


def checks(source: dict[int, Row]) -> None:
    """Count copied outputs and the actual changes represented in each sample."""
    display, ratings, linked, old = reviewed(source)
    status: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    types: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for line in (OUT / "test-review/key.tsv").read_text(encoding="utf-8").splitlines():
        tag, rule, s, uid, _, change = line.split("\t")
        if uid == "-":
            continue
        original, new = display[uid]
        if " ".join(source[int(s)].text) != original:
            raise ValueError("Changed input")
        count = status[(tag, rule)]
        count["all"] += 1
        count["old"] += words(new) in old
        count["linked"] += (int(s), new) in linked
        count["free successes"] += (
            ratings[uid] and words(new) not in old and (int(s), new) not in linked
        )
        types[(tag, rule)][" ↔ ".join(sorted(change.split(" / ")))] += 1
    for k, values in sorted(types.items()):
        print(*k, dict(status[k]), len(values), values.most_common(3))


def main() -> None:
    """Run diagnostic checks after the fixed evaluations."""
    source = {r.uid: r for r in rows("test")}
    eligible: set[int] = set()
    with (DATA / "test.links").open(encoding="utf-8") as links:
        for line in links:
            i, j, d, shared = map(int, line.split())
            if d or shared >= 2:
                eligible.update((i, j))
    outputs = {
        r.uid: decode(r, fields)
        for r, fields in read("test", source)
        if r.uid in eligible
    }
    for direct in (True, False):
        for method in ("free", "free_count"):
            balance(source, outputs, direct=direct, method=method)
    checks(source)


if __name__ == "__main__":
    main()
