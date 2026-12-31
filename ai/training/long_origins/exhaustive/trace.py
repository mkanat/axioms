"""Revisit actual openings with the original per-prompt Python procedure."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from operator import itemgetter
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.completion import run
from ai.training.completion.index import ROOT, Index
from ai.training.long_origins.audit import records
from ai.training.long_origins.exhaustive.measure import CORPORA, WORK, Choices, read
from ai.training.long_origins.origins import document_ends, select, witnesses
from ai.training.long_origins.study import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.long_origins.exhaustive.measure import Comparison


@dataclass(frozen=True)
class Replay:
    """Use the same document boundaries and tables as the original study."""

    index: Index
    ends: list[int]

    def direct(
        self,
        prefix: list[int],
        omit: set[int],
        cap: int,
        *,
        show: bool = False,
    ) -> Choices:
        """Change only the sampling cap, then use the original per-occurrence counter."""
        index, ends = self.index, self.ends
        with patch.object(run, "LIMIT", cap):
            observed = witnesses(index, prefix)
        rows = [e for e in observed if e.row not in omit]
        answers = select(index, ends, prefix, rows)
        if not answers:
            return Choices(-1, -1, -1, -1, -1, 0)
        if show:
            print(len(rows), "witnesses")
            for name, decision in answers.items():
                if name in {"nearest", "run", "veto", "reverse", "rotate"}:
                    print(
                        name,
                        index.words[decision.word] or "(End)",
                        decision.extra,
                        decision.rows,
                    )
            maximum = len(answers["run"].extra)
            for width in range(3, 4 + maximum):
                distinct = {
                    (e.word, e.row)
                    for e in rows
                    if e.pos >= index.starts[e.row] + width
                    and list(index.text[e.pos - width : e.pos]) == prefix[-width:]
                }
                votes = Counter(w for w, _ in sorted(distinct, key=itemgetter(1, 0)))
                detail = [
                    (index.words[w] or "(End)", n) for w, n in votes.most_common(5)
                ]
                local = answers["nearest"].word
                examples = sorted(r for w, r in distinct if w == local)[:2]
                print("consecutive", width, detail, "local", votes[local], examples)
        return Choices(
            answers["nearest"].word,
            answers["run"].word,
            answers["veto"].word,
            answers["reverse"].word,
            answers["rotate"].word,
            len(answers["run"].extra),
        )


def comparisons(
    corpus: str,
) -> Iterator[tuple[str, int, dict[str, str], Comparison, Comparison]]:
    """Pair every stored result with its exact original prompt."""
    path = WORK / corpus
    ordinary = read(path / "ordinary")
    withdrawn = read(path / "withdrawn")
    for name in CORPORA[corpus]:
        for i, row in enumerate(records(OUT / f"{name}.txt")):
            yield name, i, row, next(ordinary), next(withdrawn)


def check(corpus: str, sample: str | None = None, idx: int | None = None) -> None:
    """Check a fixed spread or print the witnesses on one limited-size opening."""
    table = Index(ROOT / corpus / "index")
    replay = Replay(table, document_ends(corpus, table))
    excluded = {
        int(s) for s in (WORK / corpus / "exclude").read_text(encoding="utf-8").split()
    }
    counted: Counter[tuple[str, int]] = Counter()
    for name, i, row, ordinary, withdrawn in comparisons(corpus):
        if sample:
            if (name, i) != (sample, idx):
                continue
            print(name, i, row["doc"], row["prompt"])
            if ordinary.size > 100_000:
                raise ValueError(
                    "Choose a smaller alignment for the per-position trace"
                )
        elif (
            not run.LIMIT < ordinary.size <= 16_384
            or counted[(name, ordinary.width)] >= 16
        ):
            continue
        prefix = table.encode(row["prompt"].split())
        for answers, omit in ((ordinary, set[int]()), (withdrawn, excluded)):
            for cap, expected in (
                (run.LIMIT, answers.capped),
                (len(table.text), answers.full),
            ):
                if sample:
                    print(
                        "withdrawn" if omit else "ordinary",
                        "sample" if cap == run.LIMIT else "full",
                    )
                result = replay.direct(prefix, omit, cap, show=bool(sample))
                if result != expected:
                    raise ValueError(
                        f"Different result on {name} {i}, {result} vs {expected}"
                    )
        if sample:
            print("target", row["target"] or "(End)")
            return
        counted[(name, ordinary.width)] += 1
    if sample:
        raise ValueError("Missing example")
    required = {(n, w): 16 for n in CORPORA[corpus] for w in (1, 2, 3)}
    if counted != required:
        raise ValueError(f"Missing checks for {corpus}, got {dict(counted)}")
    print("Verified", dict(counted))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=("starts", "interior", "wiki"), nargs="?")
    parser.add_argument("number", type=int, nargs="?")
    args = parser.parse_args()
    if args.sample:
        check("wiki" if args.sample == "wiki" else "pg19", args.sample, args.number)
    else:
        for source in CORPORA:
            check(source)
