"""Repeat the positional comparison on explicit English synonym and antonym templates."""

from __future__ import annotations

from collections import defaultdict

from ai.training.corpus.entries.markup.scan import read
from ai.training.lexicon.opposites.dictionary import A, Link, S, load, pair, report
from ai.training.lexicon.opposites.exclude import vocabulary


def run() -> None:
    """Use the literal revision and definition line, dropping near-synonym templates."""
    words = vocabulary()
    refs: dict[tuple[str, str], Link] = defaultdict(Link)
    for r in read():
        if (
            r.kind not in {A, S}
            or r.head not in words
            or r.target not in words
            or r.head == r.target
        ):
            continue
        refs[pair(r.head, r.target)].observe(
            (r.head, r.revision, r.definition), r.kind, native=True
        )
    report(load(refs, words), "markup")


if __name__ == "__main__":
    run()
