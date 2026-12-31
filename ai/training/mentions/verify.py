"""Check claimed new joins against independent postings, without any links."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.mentions.audit import Replay
from ai.training.mentions.edges import rows, table
from ai.training.mentions.prepare import OUT
from ai.training.mentions.revisit import RECORD, trials, unseen
from ai.training.mentions.writing import HORIZON, SITE, Writer

if TYPE_CHECKING:
    from collections.abc import Iterator

type Phrase = tuple[str, ...]


@dataclass
class Join:
    """An actual continuation classified as new by the frozen scoring program."""

    words: Phrase
    drop: int
    point: int
    record: memoryview[int]

    def donor(self, articles: Articles) -> None:
        """Recover the supporting substring in the raw train file and check positions."""
        page, row, position = self.record[3:6]
        article = articles.at(page - 1)
        if not article.first <= row < article.stop:
            raise ValueError("Witness in wrong article")
        words = articles.paragraphs(article)[row - article.first].casefold().split()
        n = len(self.words) - self.drop
        if tuple(words[position + 2 - n : position + 2]) != self.words[self.drop :]:
            raise ValueError("Wrong raw training continuation")

    def compare(self, obs: Writer, origins: dict[Phrase, Replay]) -> None:
        """Independently select fresh pages in increasing permutation order."""
        pool = obs.requests[self.point * 4]
        a, n = obs.pools[pool * 3 : pool * 3 + 2]
        old = {obs.sites[SITE * (a + j)] for j in range(n)}
        for i, form in [(0, self.words[self.drop : -1]), (3, self.words[:-1])]:
            first = origins[form].first
            chosen = sorted(first.keys() - old, key=lambda p: (p * 2654435761) % 2**32)[
                :64
            ]
            if len(chosen) != self.record[1 + int(bool(i))]:
                raise ValueError("Fresh sample size mismatch")
            if not chosen:
                continue
            chosen.sort()
            for j in range(2, 2 + HORIZON):
                word = Counter(first[p][j] for p in chosen).most_common(1)[0][0]
                chosen = [p for p in chosen if first[p][j] == word]
            at = 3 + i * SITE
            if (chosen[0], *first[chosen[0]]) != tuple(self.record[at : at + 10]):
                raise ValueError("Different outcome in fresh sample")


def claims(split: str, obs: Writer) -> Iterator[Join]:
    """Read the full actual D plus Y plus next token for each successful new join."""
    raw = table(OUT / split / "transfer")
    seq = iter(rows(split))
    base, _, text = next(seq)
    for i, t in enumerate(trials(obs, raw)):
        if not (t.changed and t.n >= 2 and t.hits[3] > t.size and unseen(t, obs)):
            continue
        while t.point >= base + len(text):
            base, _, text = next(seq)
        d, x = obs.requests[4 * t.point + 1 : 4 * t.point + 3]
        end = t.point + 1 - base
        phrase = tuple(w.casefold() for w in text[end - d : end + t.size + 1])
        yield Join(phrase, d - x, t.point, raw[RECORD * i : RECORD * (i + 1)])


def verify(split: str) -> None:
    """Check every novelty claim, then replay selected fresh pools end to end."""
    obs = Writer(OUT / split)
    pages = Articles("train")
    joins = list(claims(split, obs))
    forms = {q.words for q in joins}
    seen: set[Phrase] = set()
    origins: dict[Phrase, Replay] = {}
    subset: list[Join] = []
    for q in joins:
        q.donor(pages)
        d = obs.requests[4 * q.point + 1]
        start = q.point + 1 - d + q.drop
        if (
            len(subset) < 64
            and min(obs.count(start + i, 1) for i in range(len(q.words) - 1 - q.drop))
            <= 4096
        ):
            subset.append(q)
            for k in (0, q.drop):
                form = q.words[k:-1]
                origins.setdefault(form, Replay(q.point, form))
    # Release the large donor mapping before populating posting pages.
    del obs
    for i, part in enumerate(shards()):
        index = Index(part.directory)
        for form in forms:
            codes = index.encode(form)
            if index.contains(codes):
                raise ValueError("Previously observed continuation")
            if index.contains(codes[:-1]):
                seen.add(form)
        mapping = table(OUT / f"map{i}")
        for origin in origins.values():
            origin.collect(part, index, mapping, pages)
        del index
    if seen != forms:
        raise ValueError("Unwitnessed literal prefix")
    obs = Writer(OUT / split)
    for q in subset:
        q.compare(obs, origins)
    print(
        "raw witnesses",
        len(joins),
        "distinct verified joins",
        len(forms),
        "fresh replays",
        len(subset),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    verify(parser.parse_args().split)
