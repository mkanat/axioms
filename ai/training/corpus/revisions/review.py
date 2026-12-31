"""Construct the blinded development packet and compare two independent readings."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.corpus.revisions.pairs import pairs
from ai.training.corpus.revisions.prepare import DEST, HERE, digest

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.corpus.revisions.pairs import Pair

SIZES = {
    "lead": 32,
    "pair": 32,
    "edge": 24,
    "early": 16,
    "neighbor": 12,
    "same": 12,
}
FOLDER = DEST / "review"
LIMIT = 110


class Subject(NamedTuple):
    """A later neighbor is deliberately substituted for the last field in some items."""

    page: int
    old: int
    new: int


def key(*parts: str | int) -> bytes:
    """Stable priorities with separate salts for position, page and panel order."""
    message = "revisions/" + "/".join(map(str, parts))
    return hashlib.sha256(message.encode()).digest()


def small(pair: Pair) -> bool:
    """Use a common upper bound for both sides."""
    return pair.old.count(" ") < LIMIT and pair.new.count(" ") < LIMIT


def neighbor(text: Paragraphs, pair: Pair) -> int | None:
    """Keep any deliberate displacement within the same page."""
    page = text.by_row(pair.new_row)
    for row in (pair.new_row + 1, pair.new_row - 1):
        if page.first <= row < page.stop and text.text(row).count(" ") < LIMIT:
            return row
    return None


def early_pages(lines: Iterable[str]) -> set[int]:
    """Use revision calendar dates for the audit only."""
    return {
        int(doc)
        for line in lines
        for doc, _, date in [line.rstrip().split("\t")]
        if date < "2023-10-01"
    }


def pool(text: Paragraphs) -> Iterator[tuple[str, Subject]]:
    """Obtain eligible coordinates without reading outcomes from the later studies."""
    with (DEST / "dev.dates.tsv").open(encoding="ascii") as stream:
        early = early_pages(stream)
    for p in pairs("dev"):
        if small(p) and p.old != p.new:
            yield "lead", Subject(p.page, p.old_row, p.new_row)
    with (DEST / "dev.evidence.tsv").open(encoding="ascii") as rows:
        for p, line in zip(pairs("dev", "pairs"), rows, strict=True):
            if not small(p):
                continue
            i, j, x, y, k, _, _ = map(int, line.split())
            if i != p.old_row or j != p.new_row:
                raise ValueError("Wrong evidence location")
            coord = Subject(p.page, i, j)
            if p.old == p.new:
                yield "same", coord
            else:
                yield "pair", coord
                if 9 * k <= 2 * max(x, y):
                    yield "edge", coord
                if p.page in early:
                    yield "early", coord
            if (other := neighbor(text, p)) is not None:
                yield "neighbor", Subject(p.page, i, other)


def choose(
    items: Iterable[tuple[str, Subject]],
    targets: dict[str, int],
) -> list[tuple[str, Subject]]:
    """Give each page one chance per frame and use it at most once."""
    best: dict[str, dict[int, tuple[bytes, Subject]]] = {name: {} for name in targets}
    for name, row in items:
        rank = key("row", name, *row)
        found = best[name].get(row.page)
        if found is None or rank < found[0]:
            best[name][row.page] = rank, row
    chosen = []
    used: set[int] = set()
    for name, count in targets.items():
        docs = sorted(
            best[name].keys() - used,
            key=lambda p, frame=name: key("page", frame, p),
        )
        if len(docs) < count:
            raise ValueError(f"Insufficient distinct pages for {name}")
        for doc in docs[:count]:
            chosen.append((name, best[name][doc][1]))
            used.add(doc)
    return sorted(chosen, key=lambda pair: key("packet", *pair[1]))


def publish() -> None:
    """Keep all English extracts and the answer key in the local data directory."""
    FOLDER.mkdir(exist_ok=True)
    old = Articles("dev")
    packet = FOLDER / "packet.tsv"
    with (
        Paragraphs("dev") as new,
        packet.open("w", encoding="utf-8") as out,
        (FOLDER / "key.tsv").open("w", encoding="ascii") as answers,
    ):
        for n, (name, row) in enumerate(choose(pool(new), SIZES), 1):
            ref = old.by_row(row.old)
            if int(ref.page) != row.page or new.by_row(row.new).page != row.page:
                raise ValueError("Unrelated articles")
            x = old.paragraphs(ref)[row.old - ref.first]
            print(n, x, new.text(row.new), sep="\t", file=out)
            print(n, name, *row, sep="\t", file=answers)
    print("Packet", digest(packet))


def ballot(path: Path) -> dict[int, str]:
    """Check exactly one passage and one assertion judgment per item."""
    result: dict[int, str] = {}
    for line in path.read_text(encoding="ascii").splitlines():
        number, marks = line.split()
        i = int(number)
        if (
            i in result
            or len(marks) != 2
            or marks[0] not in "SPDU"
            or marks[1] not in "EMU"
        ):
            raise ValueError(f"Invalid ballot line {line}")
        result[i] = marks
    if set(result) != set(range(1, sum(SIZES.values()) + 1)):
        raise ValueError("Missing item")
    return result


def score() -> None:
    """Count agreement by frame. Unclear judgments stay in the denominator."""
    a, b = (ballot(HERE / f"reader{n}.txt") for n in (1, 2))
    output = {name: Counter[str]() for name in SIZES}
    with (FOLDER / "key.tsv").open(encoding="ascii") as source:
        for line in source:
            n, name, *_ = line.split()
            x, y = a[int(n)], b[int(n)]
            counts = output[name]
            counts["n"] += 1
            for i, label in enumerate(("passage", "assertions")):
                counts[label + "_agree"] += x[i] == y[i]
                for label_key, z in (("a_", x), ("b_", y)):
                    counts[label_key + z[i]] += 1
                counts["both_" + x[i]] += x[i] == y[i]
            counts["both_SE"] += x == y == "SE"
    fields = sorted({k for row in output.values() for k in row} - {"n"})
    print("sample", "n", *fields, sep="\t")
    for name, row in output.items():
        if row["n"] != SIZES[name]:
            raise ValueError("Wrong row count")
        print(name, row["n"], *(row[k] for k in fields), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["publish", "score"])
    if parser.parse_args().action == "publish":
        publish()
    else:
        score()
