"""Replay the two blind readings per use from numbered, text-free ballots."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.frames import TATOEBA
from ai.training.lexicon.opposites.blind import BLIND, Case, key
from ai.training.lexicon.opposites.dictionary import A, S, pair, reference
from ai.training.lexicon.opposites.exclude import vocabulary
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

BALLOTS = Path(__file__).with_name("ballots.txt")
LABELS = "ASCDO?"
type Results = dict[Case, str]
type Match = tuple[Case, Case]


def compact(
    directory: Path = BLIND, name: str = "ballots.txt", allowed: str = LABELS
) -> None:
    """Check the individual returned files and record only packet hashes and labels."""
    with (OUT / name).open("w") as dest:
        for path in sorted(directory.glob("??.txt")):
            ballots = path.with_suffix(".ratings").read_text().splitlines()
            if len(ballots) != len(path.read_text().splitlines()):
                raise ValueError("Missing judgments")
            labels = []
            for j, row in enumerate(ballots, 1):
                item, mark = row.split()
                if int(item) != j or len(mark) != 1 or mark not in allowed:
                    raise ValueError("Invalid judgment")
                labels.append(mark)
            print(
                path.stem,
                sha256(path.read_bytes()).hexdigest(),
                "".join(labels),
                file=dest,
            )


def responses(
    table: Path, directory: Path = BLIND, allowed: str = LABELS, prefix: str = "prompt"
) -> dict[tuple[str, str], tuple[str, str]]:
    """Require every display and packet hash to match the ballots."""
    ratings = {}
    with table.open(encoding="utf-8") as source:
        for i, row in enumerate(source, 1):
            packet, fingerprint, marks = row.split()
            path = directory / (packet + ".txt")
            if (
                packet != f"{i:02d}"
                or fingerprint != sha256(path.read_bytes()).hexdigest()
            ):
                raise ValueError("Wrong packet")
            for j, (line, mark) in enumerate(
                zip(path.read_text().splitlines(), marks, strict=True), 1
            ):
                number, shown = line.split("\t", 1)
                if int(number) != j or mark not in allowed:
                    raise ValueError("Incorrect display")
                ratings[(packet, str(j))] = key(prefix, shown), mark
    return ratings


def read(table: Path) -> Results:
    """Check that every display has a unique judgment and both readers responded."""
    ratings = responses(table)
    votes: dict[Case, dict[int, str]] = defaultdict(dict)
    groups: set[tuple[str, str]] = set()
    with (BLIND / "keys").open() as source:
        for row in source:
            n, j, index, identity, *fields, digest = row.split()
            fingerprint, mark = ratings.pop((n.zfill(2), j))
            c = Case(
                fields[0],
                int(fields[1]),
                fields[2],
                fields[3],
                int(fields[4]),
                int(fields[5]),
            )
            if fingerprint != digest or c.name() != identity or int(index) in votes[c]:
                raise ValueError("Mismatched key")
            if (n, fields[5]) in groups:
                raise ValueError("Carrier repeated in one packet")
            groups.add((n, fields[5]))
            votes[c][int(index)] = mark
    if ratings or not votes or any(set(u) != {0, 1} for u in votes.values()):
        raise ValueError("Response missing or unpaired")
    return {c: v[0] + v[1] for c, v in votes.items()}


def matches(results: Results) -> list[Match]:
    """Recover the two exchanges using the same carrier and origin."""
    control = {(c.row, c.cut, c.x, c.band): c for c in results if c.group == "control"}
    paired = [
        (c, control.pop((c.row, c.cut, c.x, c.band)))
        for c in results
        if c.group == "joint"
    ]
    unique = {x for a, b in paired for x in (a.x, a.y, b.y)}
    if control or len(unique) != 3 * len(paired):
        raise ValueError("Non-disjoint or missing triples")
    return paired


def ratings(labels: list[str]) -> Iterator[str]:
    """Count the different agreements, all disagreements and each reader separately."""
    n = len(labels)
    for kind, data in (
        ("both", [p if p == q else "-" for p, q in labels]),
        ("first", [p for p, _ in labels]),
        ("second", [q for _, q in labels]),
    ):
        yield " ".join(map(str, [kind, n, *(data.count(s) for s in LABELS + "-")]))


def rate_pair(panel: str, matched: list[Match], data: Results) -> Iterator[str]:
    """Measure agreement for each arm and the cases where one arm alone gets each label."""
    for i, group in enumerate(("joint", "control")):
        for row in ratings([data[t[i]] for t in matched]):
            yield f"{panel} {group} {row}"
    for i, group in enumerate(("joint", "control")):
        exclusive = []
        for t in matched:
            tag = data[t[i]]
            if tag[0] == tag[1] and tag != data[t[1 - i]]:
                exclusive.append(tag[0])
        fields = [len(matched), *(exclusive.count(s) for s in LABELS), "-"]
        yield " ".join(map(str, [panel, group, "alone", *fields]))


def sources() -> tuple[dict[Case, set[str]], str]:
    """Find contributors to either version and the single most frequent source."""
    records = {}
    with (BLIND / "paths").open() as f:
        for line in f:
            g, b, x, y, j, row, u, v = line.split()
            records[Case(g, int(b), x, y, int(j), int(row))] = (int(u), int(v))
    wanted = {n for pair in records.values() for n in pair}
    with (TATOEBA / "train.owners").open() as f:
        names = {j: line.strip() for j, line in enumerate(f) if j in wanted}
    leading = Counter(names.values()).most_common(1)[0][0]
    return {c: {names[u], names[v]} for c, (u, v) in records.items()}, leading


def score(data: Results) -> Iterator[str]:
    """Report pre-specified outcomes first and supplemental concentration checks last."""
    yield "panel group votes n A S C D O ? disagreement"
    paired = matches(data)
    yield from rate_pair("all", paired, data)
    for b in (2, 4):
        yield from rate_pair(f"factor{b}", [t for t in paired if t[0].band == b], data)
    high = [v for c, v in data.items() if c.group == "high"]
    for row in ratings(high):
        yield f"all high {row}"
    author, leading = sources()
    yield from rate_pair(
        "different", [t for t in paired if len(author[t[0]] | author[t[1]]) > 1], data
    )
    yield from rate_pair(
        "exclude_top",
        [t for t in paired if all(leading not in author[c] for c in t)],
        data,
    )
    links = reference(vocabulary())
    tags = {
        c: links[pair(c.x, c.y)].label("local") if pair(c.x, c.y) in links else ""
        for c in data
    }
    yield from rate_pair(
        "unlisted", [t for t in paired if not any(tags[c] for c in t)], data
    )
    for group in ("high", "joint", "control"):
        for k, label in ((A, "antonym"), (S, "synonym"), ("", "unlisted")):
            outcomes = [v for c, v in data.items() if c.group == group and tags[c] == k]
            yield f"{label} {group} {next(ratings(outcomes))}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--collect",
        action="store_true",
        help="Instead of using the published ballots, read local packet responses.",
    )
    if parser.parse_args().collect:
        compact()
        source = OUT / "ballots.txt"
    else:
        source = BALLOTS
    (OUT / "readings.txt").write_text("\n".join(score(read(source))) + "\n")
