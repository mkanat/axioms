"""Complete natural turns with transferred or familiar replies, before scoring."""

from __future__ import annotations

import argparse
import json
from hashlib import sha256
from typing import TYPE_CHECKING, TypedDict

from ai.training.answers.carry import Evidence, Writer, move
from ai.training.answers.conversations import dialogues, extracts
from ai.training.answers.discover import OUT, fold
from ai.training.completion.index import ROOT, Index
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.answers.carry import Proposal
    from ai.training.answers.conversations import Turns
    from ai.training.answers.discover import Words

TEXTS = ("tatoeba", "pg19")
SOURCES = ("both", *TEXTS)
RULES = ("trusted", "joined", "literal", "common", "near", "combined")


class Record(TypedDict):
    """Everything the evaluator needs, excluding any reference ending."""

    source: str
    row: int
    question: str
    new_question: bool
    new_exchange_question: bool
    choices: dict[str, str]
    new_answers: list[str]
    authors: dict[str, int]
    transfers: dict[str, dict[str, object]]
    stage: int


def filename(split: str, source: str, corpus: str) -> Path:
    """Separate a choice of training texts from the target of the test."""
    return OUT / f"dialogue-{split}-{source}-{corpus}.jsonl"


def data(split: str, corpus: str) -> Iterator[Turns]:
    """Preserve the source order of the exchanges, including repeated prompts."""
    return dialogues(split) if corpus == "tatoeba" else extracts(split)


def load(split: str, source: str, corpus: str) -> Iterator[Record]:
    """Load predictions made without reading the reference responses."""
    with filename(split, source, corpus).open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def writer(source: str, questions: Iterable[Words]) -> Writer:
    """Open just the permitted training texts."""
    sources = TEXTS if source == "both" else (source,)
    return Writer(
        Evidence(source, questions), [Index(ROOT / s / "index") for s in sources]
    )


def transfer(p: Proposal) -> dict[str, object]:
    """Identify both replaced intervals and their support."""
    return {
        "old": " ".join(p.order.old),
        "new": " ".join(p.echo),
        "moved": " ".join(p.revised),
        "position": len(p.order.left),
        "begin": len(p.edges[0]),
        "end": len(p.edges[1]),
        "width": p.width,
        "support": p.support,
    }


def barrier(w: Writer, q: Words) -> int:
    """Record the last passed check, to localize failures to construct a reply."""
    reached = int(q[:1] in w.evidence.replies)
    for proposal in w.offers(q):
        if proposal.width < 3:
            reached = max(reached, 2)
        elif len(proposal.edges[0]) < 2:
            reached = max(reached, 3)
        elif "trusted" in proposal.priorities():
            return 5
        else:
            reached = max(reached, 4)
    return reached


def answer(w: Writer, prompt: Words, source: str = "", row: int = 0) -> Record:
    """Generate responses and intervene at the same chosen positions."""
    if len(prompt) < 2 or prompt[-1] != "?":
        raise ValueError("Supply a whole question")
    q = fold(prompt[:-1])
    chosen = w.select(q)
    outputs = {rule: p.source() for rule, p in chosen.items()}
    outputs["near"] = w.evidence.nearby(q, 1)
    outputs["common"] = w.evidence.nearby(q, 2)
    outputs["combined"] = outputs.get("trusted", outputs["common"])
    replies = {rule: s.answer for rule, s in outputs.items()}
    if "trusted" in chosen:
        p = chosen["trusted"]
        old = p.order
        reversed_move = move(p.echo, w.evidence.changes, reverse=True)
        replies["plain"] = (*old.left, *p.echo, *old.right)
        replies["reverse"] = (*old.left, *reversed_move, *old.right)
        replies["copy"] = old.original
    return Record(
        source=source,
        row=row,
        question=" ".join(fold(prompt)),
        new_question=not w.seen(q),
        new_exchange_question=q not in w.evidence.questions,
        choices={rule: " ".join(a) for rule, a in replies.items()},
        new_answers=sorted(
            rule
            for rule, a in replies.items()
            if not w.seen(a[:-1] if a[-1] in {".", "!", "?"} else a)
        ),
        authors={rule: s.row for rule, s in outputs.items()},
        transfers={rule: transfer(p) for rule, p in chosen.items()},
        stage=5 if "trusted" in chosen else barrier(w, q),
    )


def save(split: str, source: str) -> None:
    """Index shared positions on the question side only, then answer each in turn."""
    prompts = {
        corpus: [(r.source, r.row, r.question) for r in data(split, corpus)]
        for corpus in TEXTS
    }
    w = writer(
        source,
        (fold(q[:-1]) for rows in prompts.values() for _, _, q in rows),
    )
    print(source, w.evidence.changes, flush=True)
    for corpus, rows in prompts.items():
        target = filename(split, source, corpus)
        with target.open("w", encoding="utf-8") as stream:
            for identity, n, prompt in rows:
                record = answer(w, prompt, identity, n)
                print(json.dumps(record, sort_keys=True), file=stream)
        print(target, len(rows), sha256(target.read_bytes()).hexdigest(), flush=True)


def main() -> None:
    """Write a complete panel or answer one new question."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="both")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--split", choices=["dev", "test"])
    group.add_argument("--prompt")
    args = parser.parse_args()
    if args.prompt:
        prompt = tuple(tokenize(args.prompt).split())
        w = writer(args.source, [fold(prompt[:-1])])
        print(json.dumps(answer(w, prompt), ensure_ascii=False, indent=2))
    else:
        save(args.split, args.source)


if __name__ == "__main__":
    main()
