"""Choose extra matched omissions from the separate training reserve."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from operator import itemgetter
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import DEST, Descriptions, Introductions
from ai.training.descriptions.order.delete.pairs import Reference, choose
from ai.training.descriptions.order.delete.prepare import DIRECTORY, SEED, prompt
from ai.training.descriptions.order.prepare import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.order.delete.pairs import Link


OUT = DIRECTORY / "contrast"
SETTINGS = ("both", "once", "both_first_words", "once_first_words")


class Draw(NamedTuple):
    """One omission from a short row with distinct spellings."""

    ordinal: int
    given: str
    hidden: str
    target: str
    position: int


def draws(folder: Path, counts: Counter[str]) -> Iterator[Draw]:
    """Exclude earlier matched articles before drawing any missing words."""
    with (folder / "reserve.paired.gold").open(encoding="utf-8") as used:
        exclude = {int(line.split("\t", 1)[0]) for line in used}
    generator = Random(SEED)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    last = -1
    with (folder / "reserved").open(encoding="utf-8") as source:
        for line in source:
            raw, target, positions = line.split("\t")
            i = int(raw)
            if i <= last:
                raise ValueError("Expected increasing ordinals")
            last = i
            counts["reserve"] += 1
            if i in exclude:
                exclude.remove(i)
                counts["already_matched"] += 1
                continue
            words = tuple(target.split())
            if len(set(words)) != len(words):
                counts["repeated"] += 1
                continue
            counts["eligible"] += 1
            remaining, chosen = prompt(words, generator)
            position = int(positions.split()[2 * words.index(chosen)])
            if position:
                counts["in_own_paragraph"] += 1
                yield Draw(i, " ".join(remaining), chosen, target, position)
    if exclude:
        raise ValueError("Earlier matched ordinal missing from the reserve")


def candidates(folder: Path, counts: Counter[str]) -> dict[str, set[str]]:
    """Keep only remainders with two or more different earlier omissions."""
    observed: dict[str, str | None] = {}
    for d in draws(folder, counts):
        if d.given not in observed:
            observed[d.given] = d.hidden
        elif observed[d.given] != d.hidden:
            observed[d.given] = None
    counts["different_remainders"] = len(observed)
    varying = {key: set[str]() for key, value in observed.items() if value is None}
    del observed
    for d in draws(folder, Counter()):
        if d.given in varying:
            varying[d.given].add(d.hidden)
    counts["varying_remainders"] = len(varying)
    return varying


def opportunities(
    folder: Path, source: Path, counts: Counter[str]
) -> dict[str, list[Reference]]:
    """Read all original paragraphs sequentially, retaining only potential rivals."""
    varying = candidates(folder, counts)
    possible: dict[str, list[Reference]] = defaultdict(list)
    stream = draws(folder, Counter())
    current = next(stream, None)
    with (source / "train.first.txt").open(encoding="utf-8") as paragraphs:
        for ordinal, line in enumerate(paragraphs):
            if current is None or current.ordinal != ordinal:
                continue
            d = current
            current = next(stream, None)
            if d.given not in varying:
                continue
            prose = line.casefold().split()
            if prose[d.position - 1] != d.hidden:
                raise ValueError("Incorrect occurrence in the original article")
            pool = varying[d.given]
            relevant = [word for word in prose if word in pool]
            if len(set(relevant)) >= 2:
                possible[d.given].append(
                    Reference(ordinal, d.hidden, " ".join(relevant))
                )
                counts["potential_articles"] += 1
    if current is not None:
        raise ValueError("Missing source paragraphs")
    return possible


def check_pair(items: list[Reference], *, unique: bool) -> Link | None:
    """Independently identify earliest contributors for each ordered pair."""
    earliest: dict[tuple[str, str], int] = {}
    for item in items:
        p = Counter(item.paragraph.split())
        for other, n in p.items():
            if other != item.word and (not unique or n == p[item.word] == 1):
                earliest.setdefault((item.word, other), item.ordinal)
    candidates = [
        (j, i)
        for (a, b), i in earliest.items()
        if (j := earliest.get((b, a))) is not None and j > i
    ]
    if not candidates:
        return None
    j, i = min(candidates)
    return i, j


def selected(opportunities: dict[str, list[Reference]]) -> dict[str, list[Link]]:
    """Retain both main comparisons and a sensitivity to repeated missing words."""
    result = {key: list[tuple[int, int]]() for key in SETTINGS}
    for unique, name in ((False, "both"), (True, "once")):
        labels: dict[Link, tuple[str, str]] = {}
        for support in opportunities.values():
            pair = choose(support, both=True, unique=unique)
            if pair != check_pair(support, unique=unique):
                raise ValueError("Different earliest matched pair")
            if pair:
                x, y = sorted(item.word for item in support if item.ordinal in pair)
                labels[pair] = (x, y)
        seen: set[tuple[str, str]] = set()
        for link in sorted(labels, key=itemgetter(1, 0)):
            result[name].append(link)
            key = labels[link]
            if key not in seen:
                result[name + "_first_words"].append(link)
                seen.add(key)
    return result


def publish(
    links: dict[str, list[Link]], stage: Path, folder: Path, source: Path
) -> int:
    """Issue one ordinary question per selected article across all comparisons."""
    needed = {i for matches in links.values() for pair in matches for i in pair}
    total = len(needed)
    with (
        Introductions("train", source) as long,
        Descriptions("train", source) as short,
        (stage / "reserve.asks").open("w", encoding="utf-8") as queries,
        (stage / "reserve.gold").open("w", encoding="utf-8") as labels,
    ):
        for d in draws(folder, Counter()):
            if d.ordinal not in needed:
                continue
            prose = long.text(d.ordinal).casefold()
            if (
                d.target != short.text(d.ordinal).casefold()
                or prose.split().index(d.hidden) + 1 != d.position
            ):
                raise ValueError("Changed response or paragraph position")
            needed.remove(d.ordinal)
            print(d.given, prose, sep="\t", file=queries)
            print(d.ordinal, d.hidden, d.target, sep="\t", file=labels)
    if needed:
        raise ValueError("Missing selected articles")
    with (stage / "reserve.links").open("w", encoding="utf-8") as stream:
        for name, matched in links.items():
            for a, b in matched:
                print(name, a, b, sep="\t", file=stream)
    return total


def prepare(folder: Path = WORK, source: Path = DEST, out: Path = OUT) -> None:
    """Finish selection from the original inputs before running any writer."""
    counts: Counter[str] = Counter()
    links = selected(opportunities(folder, source, counts))
    counts.update({name: len(rows) for name, rows in links.items()})
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        counts["questions"] = publish(links, stage, folder, source)
        text = json.dumps(dict(counts), sort_keys=True, indent=2)
        (stage / "reserve.json").write_text(text + "\n", encoding="utf-8")
        for file in stage.iterdir():
            file.replace(out / file.name)
        print(text)


if __name__ == "__main__":
    prepare()
