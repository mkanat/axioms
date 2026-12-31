"""Compare the interactive reader with the audited development batch forecasts."""

from __future__ import annotations

from collections import Counter

from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.admit import direct
from ai.training.parallel.articles.literal.run import INDICES
from ai.training.parallel.articles.live.direct import MAX_SUFFIX, indexed
from ai.training.parallel.articles.origins import prompts


def verify() -> None:
    """Test four actual examples at every width, including absent final symbols."""
    selected = []
    counts: Counter[int] = Counter()
    for q, d in zip(prompts("dev"), direct("dev"), strict=True):
        if q.key() != (d.row, d.cut):
            raise ValueError("Incorrect batch alignment")
        if d.width in {1, 2} and len(q.start[-1]) < 8:
            continue
        if counts[d.width] >= 4:
            continue
        counts[d.width] += 1
        selected.append((q.start, d))
    if counts != Counter(dict.fromkeys(range(MAX_SUFFIX + 1), 4)):
        raise ValueError("Incomplete selection")
    results = indexed([start for start, _ in selected], INDICES)
    corpus = Articles("train")
    for (start, d), x in zip(selected, results, strict=True):
        x.verify(start, corpus)
        if (d.width, d.answers["greedy12"], d.answers["whole12"]) != (
            x.width,
            x.greedy,
            x.whole,
        ):
            raise ValueError(f"Different answers for {start!r}")
    print("Agreed", counts)


if __name__ == "__main__":
    verify()
