"""Trace the lowest-hash clear example of several specified outcomes."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.mentions.edges import METHODS, labelled, omitted, priority, table
from ai.training.mentions.prepare import OUT, WIDTH
from ai.training.mentions.revisit import RECORD, trials, unseen
from ai.training.mentions.writing import CAST, SITE, WRITERS, Writer

if TYPE_CHECKING:
    from ai.training.mentions.edges import Label


def pick(split: str, obs: Writer, fresh: dict[int, int]) -> dict[str, Label]:
    """Select illustrations by outcome and a fixed text-independent rank."""
    found: dict[str, Label] = {}

    def take(name: str, q: Label) -> None:
        old = found.get(name)
        if old is None or priority(q.row, q.anchor) < priority(old.row, old.anchor):
            found[name] = q

    for q in labelled(split, omitted(split)):
        if q.repeated or obs.reused(q):
            continue
        r = dict(zip(METHODS, obs.guesses_at(q.key + q.anchor), strict=True))
        hit = r["SharedCase"] == q.actual
        if hit and r["Capital"] != q.actual:
            take("shared gain", q)
            if r["Lead"] != q.actual:
                take("different openings", q)
        if not hit and q.actual == (0, 0) and r["Capital"] == q.actual:
            take("singleton loss", q)
        if r["Across"] == q.actual and obs.classify(q) == "new_combination":
            take("unseen join", q)
        if not q.source[q.start].isalpha() or len(q.phrase) == 1:
            continue
        first = q._replace(anchor=q.start)
        if obs.reused(first):
            continue
        trial = obs.attempt(q.key + q.start)
        if (
            q.key + q.start in fresh
            and len(q.phrase) <= WIDTH
            and q.source[q.start + trial.extra + 1].isalpha()
        ):
            take("novel continuation", first)
        direct = trial.hits[0]
        lead = trial.hits[WRITERS.index("Lead")]
        if trial.extra and not direct and lead >= q.stop - q.start - 1:
            take("lead continuation gain", first)
        if trial.extra and direct >= q.stop - q.start - 1 and not lead:
            take("lead continuation loss", first)
    return found


def trace(q: Label, obs: Writer, source: Articles) -> None:
    """Show support, source positions and the actual words of the selected witnesses."""
    p = q.key + q.anchor
    i = q.anchor
    print("row", q.row, "word", i, q.source[i], "link", q.start, q.stop, *q.phrase)
    print("surroundings", *q.source[max(0, i - 6) : i + 7])
    for rule, (a, b) in zip(METHODS, obs.guesses_at(p), strict=True):
        if rule in {"Capital", "Lead", "SharedCase", "RawCase", "Across"}:
            print(rule, *q.source[i - a : i + b + 1])
    j = 9 * obs.ids[9 * (q.key + q.stop - 1) + q.stop - q.start - 1]
    print(
        "uses pages markers starts ends",
        *obs.cells[j : j + 2],
        *obs.cells[j + 6 : j + 9],
    )
    g, w, x = obs.requests[p * 4 : p * 4 + 3]
    if not g:
        return
    start, n, total = obs.pools[3 * g : 3 * g + 3]
    c = p * CAST
    print(
        "D",
        *q.source[i + 1 - w : i + 1],
        "X",
        *q.source[i + 1 - x : i + 1],
        "pages",
        n,
        "of",
        total,
        "extension and votes",
        *obs.cast[c + 3 : c + 5],
    )
    for name, j in (("Direct", 0), ("Lead", 5)):
        a = SITE * (start + obs.cast[c + j])
        page, row, position = obs.sites[a : a + 3]
        ref = source.at(page - 1)

        print(
            name,
            *source.paragraphs(ref)[row - ref.first].split()[
                position + 1 : position + 7
            ],
            "from",
            ref.title,
            ref.page,
            row,
            position,
        )


def examples(split: str) -> None:
    """Restore attribution after reading the final decisions."""
    obs = Writer(OUT / split)
    train = Articles("train")
    transfer = table(OUT / split / "transfer")
    fresh = {
        t.point: i * RECORD + 3
        for i, t in enumerate(trials(obs, transfer))
        if t.changed and t.n >= 2 and t.hits[3] > t.size and unseen(t, obs)
    }
    with Paragraphs(split) as prose:
        for name, q in sorted(pick(split, obs, fresh).items()):
            page = prose.by_row(q.row)
            print("\n", name, page.title, page.revision_url)
            trace(q, obs, train)
            if name == "novel continuation":
                p = q.key + q.start
                a = fresh[p]
                page_no, row, anchor = transfer[a : a + 3]
                donor = train.at(page_no - 1)
                print("fresh", donor.title, donor.page, row, anchor)
                print(
                    "Y and next",
                    *q.source[q.start + 1 : q.start + 2 + obs.cast[CAST * p + 3]],
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    examples(parser.parse_args().split)
