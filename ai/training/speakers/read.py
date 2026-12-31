"""Prepare and audit masked reading packets for two independent passes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.speech.prepare import turns

from .observe import ENTER, OUT, RETURN, SIDES, STEPS, windows

if TYPE_CHECKING:
    from .observe import Row, Words

CASES = 96
BLOCKS = 4
SOURCES = ("pooled", "ordered", "actual")
READINGS = Path(__file__).with_name("readings.tsv")


class Item(NamedTuple):
    """The hidden source and the only text available to the reader."""

    case: int
    method: str
    text: str


type Votes = dict[tuple[int, str], list[str]]


def salt(*fields: object) -> str:
    """Use a fixed order independent of Python's hash seed."""
    return sha256("|".join(map(str, fields)).encode()).hexdigest()


def distance(pair: tuple[Row, Row]) -> tuple[int, str]:
    """Prefer appearances as close in time as possible, breaking ties by hash."""
    a, b = pair
    days = abs((date.fromisoformat(a.date) - date.fromisoformat(b.date)).days)
    return days, salt("turns", a.row, b.row)


def pairs(rows: list[Row]) -> list[tuple[Row, Row]]:
    """Choose one pair per person without consulting their words or endings."""
    by_person: dict[str, dict[str, list[Row]]] = {}
    for r in rows:
        by_person.setdefault(r.person, {RETURN: [], ENTER: []})[r.pattern].append(r)
    sample: list[tuple[Row, Row]] = []
    for person in sorted(by_person, key=lambda p: salt("person", p)):
        sides = by_person[person]
        choices = [
            (a, b)
            for a, b in product(sides[RETURN], sides[ENTER])
            if a.chamber == b.chamber
        ]
        if choices:
            sample.append(min(choices, key=distance))
        if len(sample) == CASES:
            return sample
    raise ValueError("Too few speakers with both positions")


def mask(words: Words) -> str:
    """Hide terminal punctuation, replacing other question marks by periods."""
    if words and words[-1] in {"?", "!", "."}:
        words = words[:-1]
    if len(words) > 180:
        words = (*words[:90], "[…]", *words[-90:])
    return " ".join(words).replace("?", ".").replace("!", ".") or "[empty]"


def roles(part: str, rows: list[Row]) -> list[list[Item]]:
    """Prepare separate judgments of two turns from each selected speaker."""
    chosen = pairs(rows)
    needed = {r.row for pair in chosen for r in pair}
    texts = {t.row: mask(t.words) for t in turns(part) if t.row in needed}
    print("Pairs per house", Counter(a.chamber for a, _ in chosen))
    print("Same day", sum(distance(p)[0] == 0 for p in chosen))
    return [
        [Item(i, r.pattern, texts[r.row]) for r in pair]
        for i, pair in enumerate(chosen)
    ]


def writing(part: str, rows: list[Row]) -> list[list[Item]]:
    """Choose differing outputs before checking the authentic six positions."""
    index = {r.row: r for r in rows}
    groups: list[list[Item]] = []
    used: set[int] = set()
    for at in (5, 12):
        proposals: dict[int, tuple[str, str]] = {}
        with (OUT / f"{part}-{at}.tsv").open(encoding="utf-8") as stream:
            for line in stream:
                cells = line.rstrip("\n").split("\t")
                if cells[-3] != cells[-2]:
                    proposals[int(cells[0])] = cells[-3], cells[-2]
        seen: set[Words] = set()
        for key in sorted(proposals, key=lambda k: salt("compose", at, k)):
            source = index[key]
            words = source.words[:at]
            if key in used or words in seen:
                continue
            seen.add(words)
            used.add(key)
            gold = " ".join(source.words[at : at + STEPS])
            versions = (*proposals[key], gold)
            groups.append(
                [
                    Item(len(groups), s, " ".join(words) + " | " + tail)
                    for s, tail in zip(SOURCES, versions, strict=True)
                ]
            )
            if len(seen) == CASES // 2:
                break
    if len(groups) != CASES:
        raise ValueError("Not enough distinct prompts")
    return groups


def arrange(groups: list[list[Item]], kind: str) -> dict[str, list[Item]]:
    """Distribute each case among different readers in each of two passes."""
    packets: dict[str, list[Item]] = defaultdict(list)
    for panel in ("1", "2"):
        code = kind + panel
        order = sorted(groups, key=lambda g: salt(code, g[0].case))
        for i, items in enumerate(order):
            shuffled = sorted(items, key=lambda x: salt(code, x.case, x.method))
            for j, item in enumerate(shuffled):
                packets[code + str(1 + (i + j) % BLOCKS)].append(item)
    for name, packet in packets.items():
        packet.sort(key=lambda x: salt("page", name, x.case))
    return packets


def sheet(items: list[Item]) -> str:
    """Strip every identifier except the item's position in this packet."""
    return "".join(f"{i:02d} {item.text}\n" for i, item in enumerate(items, 1))


def labels(path: Path, n: int) -> str:
    """Require a single response to every item in order."""
    result = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        key, label = line.split()
        if int(key) != i or len(label) != 1:
            raise ValueError(f"Bad entry in {path} at line {i}")
        result.append(label)
    if len(result) != n:
        raise ValueError(f"Wrong number of responses in {path}")
    return "".join(result)


def summarize(votes: Votes, methods: tuple[str, ...], start: int, stop: int) -> None:
    """Report individual labels, agreements and opposite outcomes within pairs."""
    for method in methods:
        pairs_of_votes = [votes[(i, method)] for i in range(start, stop)]
        for j in range(2):
            counts = Counter(v[j] for v in pairs_of_votes)
            print(method, "panel", j + 1, *sorted(counts.items()))
        agree = Counter(a for a, b in pairs_of_votes if a == b)
        print(method, "same", agree.total(), *sorted(agree.items()))
    for j in range(2):
        labels_pair = Counter(
            (votes[(i, methods[0])][j], votes[(i, methods[1])][j])
            for i in range(start, stop)
        )
        print("Pairs", j + 1, *sorted(("".join(k), n) for k, n in labels_pair.items()))


def packet_votes(
    action: str,
    base: Path,
    kind: str,
    groups: list[list[Item]],
    records: dict[str, tuple[str, str]],
) -> Votes:
    """Verify each packet before attributing its labels to the hidden cases."""
    alphabet = "ARPDU" if kind == "a" else "YNU"
    votes: Votes = defaultdict(list)
    for name, items in sorted(arrange(groups, kind).items()):
        text = sheet(items)
        digest = sha256(text.encode()).hexdigest()
        if action == "prepare":
            (base / f"{name}.txt").write_text(text, encoding="utf-8")
            print(name, len(items), digest)
            continue
        if action == "collect":
            if text != (base / f"{name}.txt").read_text(encoding="utf-8"):
                raise ValueError(f"Packet changed: {name}")
            records[name] = (digest, labels(base / f"{name}.tsv", len(items)))
        fingerprint, answers = records[name]
        if fingerprint != digest or set(answers) - set(alphabet):
            raise ValueError(f"Cannot verify readings for {name}")
        for item, answer in zip(items, answers, strict=True):
            votes[(item.case, item.method)].append(answer)
    return votes


def run(part: str, action: str) -> None:
    """Regenerate all assignments and verify the exact text behind each label."""
    base = OUT / "reading" / part
    base.mkdir(parents=True, exist_ok=True)
    rows = [r for r in windows(turns(part)) if r.pattern in SIDES]
    records: dict[str, tuple[str, str]] = {}
    if action == "verify":
        for line in READINGS.read_text(encoding="utf-8").splitlines():
            name, digest, answers = line.split()
            records[name] = (digest, answers)
    for kind, groups in (
        ("a", roles(part, rows)),
        ("b", writing(part, rows)),
    ):
        votes = packet_votes(action, base, kind, groups, records)
        if action == "prepare":
            continue
        if kind == "a":
            summarize(votes, SIDES, 0, CASES)
        else:
            for i, at in enumerate((5, 12)):
                print("Writing", at)
                summarize(votes, SOURCES, i * CASES // 2, (i + 1) * CASES // 2)
    if action == "collect":
        with (base / "readings.tsv").open("w", encoding="utf-8") as stream:
            for key, (fingerprint, answers) in sorted(records.items()):
                print(key, fingerprint, answers, sep="\t", file=stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "collect", "verify"))
    parser.add_argument("--part", choices=("dev", "test"), required=True)
    args = parser.parse_args()
    run(args.part, args.action)
