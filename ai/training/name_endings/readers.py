"""Ask whether a title match identifies a complete name in the actual article."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

from ai.training.corpus.prepare import number
from ai.training.name_endings.forms import OUT, SOURCE
from ai.training.name_endings.report import read_results
from ai.training.name_endings.run import LIMIT

RATINGS = Path(__file__).with_name("ratings.tsv")
REVIEW_SIZE = 160


def prepare() -> None:
    """Show prose around a start, without the title or generated endings."""
    focus = {}
    with (OUT / "test.keys").open(encoding="utf-8") as stream:
        for line in stream:
            page, at, kind, _, _ = line.rstrip().split("\t")
            if kind == "mention":
                focus[page] = int(at)
    selected = set(sorted(focus, key=lambda p: number(f"end/{p}"))[:REVIEW_SIZE])
    records: dict[str, tuple[str, str]] = {}
    with (
        (SOURCE / "test.ids").open(encoding="utf-8") as pages,
        (SOURCE / "test.txt").open(encoding="utf-8") as articles,
    ):
        for raw, line in zip(pages, articles, strict=True):
            uid = raw.strip()
            if uid not in selected:
                continue
            i = focus[uid]
            words = line.split()
            display = "\t".join(
                [
                    " ".join(words[max(0, i - 12) : i]),
                    words[i],
                    " ".join(words[i + 1 : i + 13]),
                ]
            )
            key = sha256(display.encode()).hexdigest()[:12]
            records[key] = (uid, display)
    if len(records) != REVIEW_SIZE:
        raise ValueError("Missing or duplicated display")
    (OUT / "read.tsv").write_text(
        "".join(f"{k}\t{v[1]}\n" for k, v in sorted(records.items())), encoding="utf-8"
    )
    (OUT / "source.tsv").write_text(
        "".join(f"{k}\t{v[0]}\n" for k, v in sorted(records.items())), encoding="utf-8"
    )


def score(limit: int) -> None:
    """Measure agreement on exact boundaries in the unrestricted sample."""
    ratings = {}
    for row in RATINGS.read_text(encoding="utf-8").splitlines():
        key, a, b = row.split("\t")
        if key in ratings or not 0 <= int(a) <= 7 or not 0 <= int(b) <= 7:
            raise ValueError("Bad reading")
        ratings[key] = int(a), int(b)
    pages = dict(
        row.split("\t")
        for row in (OUT / "source.tsv").read_text(encoding="utf-8").splitlines()
    )
    if ratings.keys() != pages.keys() or len(pages) != REVIEW_SIZE:
        raise ValueError("Incomplete review")
    questions = {
        r.page: r for r in read_results(OUT, "test", limit) if r.kind == "mention"
    }
    stats: Counter[str] = Counter()
    for key, (a, b) in ratings.items():
        q = questions[pages[key]]
        expected = 1 + len(q.tail)
        size = "long" if q.tail else "short"
        stats[size] += 1
        stats["agreed"] += a == b
        stats["unnamed"] += a == b == 0
        stats["different"] += a == b and a not in {0, expected}
        stats["length_a"] += a == expected
        stats["length_b"] += b == expected
        if a == b == expected:
            stats[size + "_endorsed"] += 1
            for method, tail in q.choices.items():
                stats[size + "_" + method] += tail == q.tail
    print(dict(stats))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--limit", type=int, default=LIMIT)
    args = parser.parse_args()
    if args.prepare:
        prepare()
    else:
        score(args.limit)
