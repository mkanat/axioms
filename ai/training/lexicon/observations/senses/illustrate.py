"""Trace two examples chosen after inspection, preserving exact source references."""

from __future__ import annotations

from math import comb

from ai.training.corpus.entries.markup.scan import read
from ai.training.corpus.entries.markup.uses import OUTPUT
from ai.training.corpus.entries.prepare import DEST
from ai.training.lexicon.observations.senses.decide import matches
from ai.training.lexicon.observations.senses.propose import proposals
from ai.training.lexicon.observations.senses.questions import ask, questions
from ai.training.lexicon.observations.senses.support import cases

HEADS = {"cross", "basic"}


def run() -> None:
    """Retain counts and the source locations of both the link and the usage."""
    scores = matches()
    index = questions()
    partners = proposals()
    with (DEST / OUTPUT).open(encoding="utf-8") as f:
        locations = {
            (entry, sense, ordinal): (revision, line)
            for row in f
            for entry, sense, ordinal, _, revision, line, _, _, good in [
                map(int, row.split())
            ]
            if good
        }
    links = [r for r in read() if r.head in HEADS and r.kind == "synonyms"]
    print(
        "head origin nominated entry sense ordinal revision example_line definition template_line joint available"
    )
    for t in cases():
        if t.head in HEADS and t.a.kind == "example" and t.row.arm == "both":
            for example in (t.a, t.b):
                revision, line = locations[(*example.key, example.ordinal)]
                for w in t.partners:
                    q = ask(example, w, prefix=False)
                    nomination = (
                        ",".join(sorted(partners.get(t.head, {}).get(w, set()))) or "-"
                    )
                    (edge,) = [
                        r for r in links if r.revision == revision and r.target == w
                    ]
                    print(
                        t.head,
                        w,
                        nomination,
                        *example.key,
                        example.ordinal,
                        revision,
                        line,
                        edge.definition,
                        edge.line,
                        scores[index[q]].signed.joint,
                        comb(q.visible, 2),
                    )


if __name__ == "__main__":
    run()
