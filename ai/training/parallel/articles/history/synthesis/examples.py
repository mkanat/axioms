"""List every exact main construction with its two required words and sources."""

from __future__ import annotations

import argparse
import csv
import sys

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.overlap import OUT as OVERLAP
from ai.training.corpus.articles.overlap import read
from ai.training.parallel.articles.history.synthesis.assess import groups
from ai.training.parallel.articles.history.synthesis.construct import WORK, readings
from ai.training.parallel.articles.history.synthesis.project import (
    WINDOW,
    after,
    vocabulary,
)
from ai.training.parallel.articles.history.synthesis.seen import phrases


def witnesses(split: str) -> dict[str, str]:
    """Associate each queried run of words with its first training paragraph."""
    folder = WORK / f"{split}.training"
    keys = (folder / "keys").read_text(encoding="utf-8").splitlines()
    matches = (folder / "hits").read_text(encoding="ascii").splitlines()
    return dict(zip(keys, matches, strict=True))


def show(split: str) -> None:
    """Emit one TSV record per hit and recheck its two word origins."""
    articles = Articles(split)
    exclude = {r for r, m in read(OVERLAP / f"{split}.tsv") if m.width >= 32 or m.whole}
    seen = witnesses(split)
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(
        [
            "source",
            "paragraph",
            "cut",
            "A",
            "x",
            "R",
            "z",
            "S",
            "y",
            "u",
            "v",
            "stop",
            "first",
            "second",
            "train_row",
            "last_four_visible",
            "completion",
        ]
    )
    for p in readings(split):
        if "primary" not in groups(p, exclude):
            continue
        page = articles.by_id(p.page)
        rows = articles.paragraphs(page)
        i = p.row - page.first
        ref = after(tuple(rows[i].split()), len(p.start))
        if ref != p.answers["join"]:
            continue
        j = p.winner
        first, second = ref[0], ref[j.stop - 1]
        required = {first.casefold(), second.casefold()}
        prior = rows[max(0, i - WINDOW) : i]
        if (
            len(required) != 2
            or not required.isdisjoint(vocabulary(p.start))
            or any(required <= vocabulary(tuple(r.split())) for r in prior)
        ):
            raise ValueError("Failed the two-source check")
        writer.writerow(
            (
                f"https://en.wikipedia.org/?curid={p.page}",
                p.row,
                len(p.start),
                j.a,
                j.x,
                j.r,
                j.z,
                j.s,
                j.y,
                j.u,
                j.v,
                j.stop,
                first,
                second,
                seen[phrases(p)[0]],
                " ".join(p.start[-4:]),
                " ".join(ref),
            )
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    show(cli.parse_args().split)
