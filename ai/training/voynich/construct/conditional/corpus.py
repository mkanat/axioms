"""Shared document boundaries for the conditional relationship experiments."""

from __future__ import annotations

from functools import cache

from ai.training.voynich.construct import data
from ai.training.voynich.construct.english.samples import SAMPLES, documents, samples

type Docs = dict[str, list[tuple[str, ...]]]
SMALL = tuple(str(i) for i in SAMPLES)
SOURCES = (*SMALL, "large", "eva", "joined")


def keys() -> list[tuple[str, str]]:
    """Return all panels, keeping all versions of a document on the same side."""
    return [
        (s, p) for s in SOURCES for p in (data.JOIN if s == "joined" else data.MAIN)
    ]


@cache
def _source(sample: str) -> tuple[Docs, dict[str, int]]:
    """Keep the previous excerpt order and foldout grouping."""
    if sample in SMALL:
        items = samples()[int(sample)]
        return {r.doc: r.sentences for r in items}, {r.doc: r.fold for r in items}
    if sample == "large":
        folds = {r.doc: r.fold for group in samples() for r in group}
        docs = documents()
        if docs.keys() != folds.keys():
            raise ValueError("Brown document inventory changed")
        return docs, folds
    docs: Docs = {}
    folds = {}
    for line in data.read(data.SOURCE, split=sample == "eva"):
        docs.setdefault(line.folio, []).append(line.line)
        folds[line.folio] = line.fold
    return docs, folds


def load(sample: str, panel: str) -> tuple[Docs, Docs]:
    """Split before building any placements. No learner receives document labels as words."""
    if (sample, panel) not in keys():
        raise ValueError((sample, panel))
    docs, folds = _source(sample)
    train: Docs = {}
    held: Docs = {}
    for name, doc in docs.items():
        (held if folds[name] == int(panel[1]) else train)[name] = doc.copy()
    return train, held


def rows(docs: Docs) -> data.Rows:
    """Drop identifiers without erasing row boundaries."""
    return [r for doc in docs.values() for r in doc]
