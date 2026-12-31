"""Verify exact continuations against every position of every training article."""

from __future__ import annotations

import argparse
import mmap
from collections import Counter, defaultdict
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.heading.edges import responses
from ai.training.heading.validation import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.heading.edges import Text
    from ai.training.heading.openings import Trial
    from ai.training.heading.predict import Proposals


class Hit(NamedTuple):
    """Inspect only positions recovering the entire heading and the next three words."""

    page: str
    cut: int
    method: str
    triple: str
    in_lead: bool
    all_lead: bool
    fresh: bool
    letters: bool


def hits(t: Trial, g: Proposals, texts: dict[str, Text]) -> Iterator[Hit]:
    """Check opportunities to copy whole Collections from the visible lead."""
    h = t.outcome.line
    answer = t.outcome.after[:3]
    body = " ".join(answer)
    lead = tuple(w.casefold() for w in t.prompt.lead)
    triple = tuple(w.casefold() for w in answer)
    replies = {m: (g["linked"], a.three) for m, a in texts.items()}
    replies["joint"] = (g["moved_head"], g["moved_rest"])
    for m, pair in replies.items():
        if pair == (h, body):
            yield Hit(
                t.page,
                t.cut,
                m,
                body.casefold(),
                any(triple == lead[i : i + 3] for i in range(len(lead))),
                all(w in lead for w in triple),
                not t.outcome.repeated_span,
                h[0].isalpha() and all(w.isalpha() for w in answer),
            )


def recover(split: str) -> list[Hit]:
    """Release the writer before opening each training index."""
    return [
        hit
        for t, g, texts in responses(split)
        if t.outcome.line
        for hit in hits(t, g, texts)
    ]


def absent(words: set[str]) -> set[str]:
    """Find case-folded triples with no witness inside any training row."""
    for part in shards():
        t = Index(part.directory)
        unseen: set[str] = set()
        # The probes are highly scattered. Release mapped pages between batches.
        maps = [v.obj for v in (t.text, t.positions) if isinstance(v.obj, mmap.mmap)]
        for buffer in maps:
            buffer.madvise(mmap.MADV_RANDOM)
        for batch in batched(sorted(words), 256):
            unseen.update(s for s in batch if not t.contains(t.encode(s.split())))
            for buffer in maps:
                buffer.madvise(mmap.MADV_DONTNEED)
        words = unseen
        print("after", part.name, len(words), flush=True)
        del t
    return words


def report(split: str) -> None:
    """Count new expressions, spans copied from prompts and repeated pages."""
    data = recover(split)
    words = absent({x.triple for x in data})
    (WORK / f"{split}.absent").write_text(
        "".join(s + "\n" for s in sorted(words)), encoding="utf-8"
    )
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    for x in data:
        table = groups[x.method]
        table["all"] += 1
        table["prompt"] += x.in_lead
        if x.triple in words:
            table["absent"] += 1
            table["copied"] += x.in_lead
            table["all_lead"] += x.all_lead
            table["other"] += not x.all_lead
            table["fresh_other"] += x.fresh and not x.all_lead
            table["letters_other"] += x.fresh and x.letters and not x.all_lead
    for name, table in groups.items():
        print(name, dict(table))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    report(parser.parse_args().split)
