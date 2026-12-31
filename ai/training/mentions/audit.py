"""Independently reconstruct selected training witnesses and replay their votes."""

from __future__ import annotations

import argparse
from array import array
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.mentions.edges import rows, table
from ai.training.mentions.prepare import OUT, PROSE, WIDTH
from ai.training.mentions.writing import CAST, HORIZON, SITE, Writer

if TYPE_CHECKING:
    from ai.training.corpus.articles.index import Shard
    from ai.training.mentions.writing import Tokens


@dataclass
class Replay:
    """Literal occurrences from an independent lookup at the rarest Mass."""

    p: int
    words: tuple[str, ...]
    count: int = 0
    first: dict[int, Tokens] = field(default_factory=dict)

    def collect(
        self, part: Shard, index: Index, mapping: memoryview[int], pages: Articles
    ) -> None:
        """Test full spelling at every hit, regardless of posting list order."""
        codes = index.encode(self.words)
        if min(codes) < 0:
            return
        phrase = array("I", codes)
        rare = min(range(len(codes)), key=lambda i: index.frequency(codes[i]))
        for pivot in index.witnesses([codes[rare]], 1):
            a = pivot - rare
            b = a + len(codes)
            if a < 2 or index.text[a:b] != phrase:
                continue
            self.count += 1
            local = index.row(a)
            row = part.global_row(local)
            article = bisect_right(pages.rows, row)
            end = min(b + WIDTH - 1, index.starts[local + 1])
            after = tuple(mapping[j] for j in index.text[b:end])
            item = (
                row,
                b - 1 - index.starts[local],
                *after,
                *([0] * (WIDTH - 1 - len(after))),
            )
            self.first[article] = min(item, self.first.get(article, item))

    def verify(self, obs: Writer) -> int:
        """Confirm every selected source row, token position and continuation."""
        group = obs.requests[4 * self.p]
        begin, n, total = obs.pools[3 * group : 3 * group + 3]
        if self.count != obs.count(self.p, len(self.words)) or total != len(self.first):
            raise ValueError("Wrong frequency or exposure")
        pages = sorted(self.first)
        for i in range(n):
            page = pages[(2 * i + 1) * total // (2 * n)]
            x = SITE * (begin + i)
            if tuple(obs.sites[x : x + 10]) != (page, *self.first[page]):
                raise ValueError("Wrong independent witness")
        return n


def prompts(split: str, obs: Writer) -> list[Replay]:
    """Bound random disk reads. Include proposals and fallbacks."""
    counts = Counter[bool]()
    cases = []
    for key, _, words in rows(split):
        for i in range((-key + 31) % 97, len(words), 97):
            p = key + i
            extended = bool(obs.cast[p * CAST + 3])
            if counts[extended] >= 64:
                continue
            w = obs.requests[4 * p + 1]
            if w and min(obs.count(p - j, 1) for j in range(w)) <= 2048:
                counts[extended] += 1
                cases.append(Replay(p, words[i + 1 - w : i + 1]))
    if min(counts[True], counts[False]) < 32:
        raise ValueError("Insufficient independent cases")
    print("check extensions", counts[True], "other prompts", counts[False])
    return cases


def vote(obs: Writer, p: int) -> None:
    """Replay the direct column rule and both versions of Lead."""
    group, _, prefix, _ = obs.requests[4 * p : 4 * p + 4]
    begin, n = obs.pools[3 * group : 3 * group + 2]
    words = [obs.next_at(begin + i) for i in range(n)]
    shapes = [divmod(obs.sites[SITE * (begin + i) + 10], WIDTH) for i in range(n)]

    def column(ids: list[int]) -> int:
        for j in range(HORIZON):
            word = Counter(words[i][j] for i in ids).most_common(1)[0][0]
            ids = [i for i in ids if words[i][j] == word]
        return ids[0]

    direct = column(list(range(n)))
    expected = (direct, 0, 0, direct, direct)
    selected = {
        i: words[i][:right]
        for i, (left, right) in enumerate(shapes)
        if left + 1 == prefix
    }
    if selected:
        y, count = Counter(selected.values()).most_common(1)[0]
        if count >= 2:
            same = [i for i, v in selected.items() if y == v]
            exact = [i for i, w in enumerate(words) if w[: len(y)] == y]
            expected = (same[0], len(y), count, column(same), column(exact))
    a = CAST * p
    if obs.cast[a] != direct or tuple(obs.cast[a + 2 : a + 7]) != expected:
        raise ValueError("Column or Collection ballot mismatch")


def audit(split: str) -> None:
    """Reconstruct a deterministic sample without access to editorial links."""
    obs = Writer(OUT / split)
    cases = prompts(split, obs)
    pages = Articles("train")
    ids = (PROSE / f"{split}.ids").read_text(encoding="utf-8").splitlines()
    chosen = {int(ids[i]) for _, i, _ in rows(split)}
    if not chosen.isdisjoint(pages.ids):
        raise ValueError("Same article in prompts and exposures")
    print("distinct evaluation articles", len(chosen))
    for i, part in enumerate(shards()):
        mapping = table(OUT / f"map{i}")
        index = Index(part.directory)
        for q in cases:
            q.collect(part, index, mapping, pages)
        del index
    print("literal occurrences", sum(q.count for q in cases))
    print("verified sites", sum(q.verify(obs) for q in cases))
    for q in cases:
        vote(obs, q.p)
    print("ballots", len(cases))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    audit(parser.parse_args().split)
