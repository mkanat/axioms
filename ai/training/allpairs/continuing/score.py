"""Compare six independent writing decisions with the original continuation."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import islice
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index

from .run import (
    HOME,
    LENGTH,
    LIMIT,
    METHODS,
    WORK,
    decode,
    prompts,
    seal,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .run import (
        Prompt,
        Response,
    )

REFERENCES = ("three", "suffix", "all")


@dataclass
class Trial:
    """Attach the held-out answer only after the forecasts are sealed."""

    prompt: Prompt
    gold: list[int]
    alpha: bool
    replies: dict[str, Response]

    def target(self, k: int) -> list[int]:
        """Include the first End, truncating both answer and prediction at k."""
        return self.gold[:k]

    def right(self, name: str, k: int) -> bool:
        """Check exact recovery including an early stop."""
        return self.replies[name].tokens[:k] == self.target(k)


def horizon(row: list[str], start: int, index: Index) -> list[int]:
    """Use a different sentinel for unseen test words and End."""
    return [*index.encode(row[start : start + LIMIT]), 0][:LIMIT]


def load(corpus: str, split: str) -> list[Trial]:
    """Validate the seal, then join the forecasts and their targets."""
    if seal(split, corpus) != (HOME / f"{split}-{corpus}.sha256").read_text(
        encoding="utf-8"
    ):
        raise ValueError("Unsealed replies")
    base = ROOT / corpus
    with (base / "train.ids").open(encoding="utf-8") as stream:
        training = {s.strip() for s in stream}
    index = Index(base / "index")
    text = (base / f"{split}.txt").read_text(encoding="utf-8").splitlines()
    cases = []
    with (WORK / split / f"{corpus}.replies").open(encoding="utf-8") as source:
        for i, p in enumerate(prompts(corpus, split)):
            replies = {}
            for method, line in zip(METHODS, islice(source, len(METHODS)), strict=True):
                r = decode(line)
                if (
                    r.number != i
                    or r.rule != method
                    or r.tokens.count(0) != int(r.tokens[-1] == 0)
                ):
                    raise ValueError("Invalid trace")
                if (r.tokens[-1] != 0 and len(r.tokens) != LIMIT) or len(
                    r.tokens
                ) > LIMIT:
                    raise ValueError("Bad continuation length")
                replies[method] = r
            row = text[p.row].casefold().split()
            n = len(p.visible)
            if (
                p.document in training
                or tuple(row[:n]) != p.visible
                or len({r.seen for r in replies.values()}) != 1
            ):
                raise ValueError("Missing or misaligned prompt")
            cases.append(
                Trial(
                    p,
                    horizon(row, n, index),
                    len(row) > n and row[n].isalpha(),
                    replies,
                )
            )
        if source.read(1):
            raise ValueError("Unexpected extra replies")
    return cases


def panels(trials: list[Trial]) -> Iterator[tuple[str, list[Trial]]]:
    """Identify exposure and target strata, never used by the writer."""
    yield "all", trials
    yield "new", [x for x in trials if not x.replies["all"].seen]
    yield "alpha", [x for x in trials if x.alpha]
    yield "long", [x for x in trials if 0 not in x.gold]
    yield (
        "earlier",
        [x for x in trials if max(x.replies["all"].masks[0], default=0) > 3],
    )
    yield "unsupplied", [x for x in trials if not x.replies["suffix"].masks[0]]


def signs(deltas: Counter[str]) -> list[int]:
    """Break ties within documents before counting directions."""
    return [
        sum(n > 0 for n in deltas.values()),
        sum(n < 0 for n in deltas.values()),
        sum(n == 0 for n in deltas.values()),
    ]


def paired(rows: list[Trial], rule: str, ref: str, k: int) -> list[int]:
    """Compare decisions including earlier mistakes on both trajectories."""
    docs: Counter[str] = Counter()
    changes = wins = losses = right = 0
    for x in rows:
        changes += x.replies[rule].tokens[:k] != x.replies[ref].tokens[:k]
        hit = x.right(rule, k)
        diff = int(hit) - int(x.right(ref, k))
        right += hit
        wins += diff > 0
        losses += diff < 0
        docs[x.prompt.document] += diff
    return [len(rows), right, changes, wins, losses, *signs(docs)]


def prefix_correct(trial: Trial, reply: Response) -> int:
    """Count initial matches, crediting a terminal position just once."""
    for i, (a, b) in enumerate(zip(trial.gold, reply.tokens, strict=False)):
        if a != b:
            return i
    return min(len(trial.gold), len(reply.tokens))


def stop_at(tokens: list[int]) -> int:
    """Use one position after the horizon if the text has yet to stop."""
    return len(tokens) if tokens[-1] == 0 else LIMIT + 1


def gapped(cols: tuple[int, ...]) -> bool:
    """Check if a Collection departs from a consecutive suffix."""
    return len(cols) != max(cols, default=0)


def describe(trials: list[Trial], rule: str) -> dict[str, int]:
    """Audit stopping, copying, looping, origin depth and continued support."""
    docs = {x.prompt.document for x in trials}
    result: Counter[str] = Counter()
    result["docs"] = len(docs)
    result["prompts"] = len(trials)
    result["distinct_prompts"] = len({x.prompt.visible for x in trials})
    for x in trials:
        r = x.replies[rule]
        actual = stop_at(x.gold)
        predicted = stop_at(r.tokens)
        bigrams = list(zip(r.tokens, r.tokens[1:], strict=False))
        result["seen_prompt"] += r.seen
        result["gold_oov"] += x.gold[0] < 0
        result["gold_end"] += actual <= LIMIT
        result["exact_stop"] += actual == predicted <= LIMIT
        result["early"] += predicted < actual
        result["late"] += predicted > actual
        result["copy"] += r.copied
        result["copy_six"] += r.copied and predicted > LIMIT
        result["writes_six"] += predicted > LIMIT
        result["new_hit"] += x.right(rule, LIMIT) and not r.copied
        result["new_six_hit"] += (
            x.right(rule, LIMIT) and not r.copied and actual > LIMIT
        )
        result["repeat"] += len(set(bigrams)) < len(bigrams)
        result["prefix"] += prefix_correct(x, r)
        result["first_gapped"] += gapped(r.masks[0])
        result["first_older"] += max(r.masks[0], default=0) > 3
        result["first_fallback"] += not r.masks[0]
        result["decisions"] += len(r.masks)
        result["carried"] += sum(r.carried)
        for i, cols in enumerate(r.masks):
            if i:
                result["transitions"] += 1
                previous = gapped(r.masks[i - 1])
                result["previous_gap"] += previous
                result["carried_gap"] += previous and r.carried[i]
            result["gapped"] += gapped(cols)
            result["past_three"] += max(cols, default=0) > 3
            result["past_eight"] += max(cols, default=0) > 8
            result["max_depth"] = max(result["max_depth"], len(cols))
            result["farthest"] = max(result["farthest"], max(cols, default=0))
    return dict(result)


def report(corpus: str, split: str) -> None:
    """Save paired counts and diagnostics for each corpus."""
    trials = load(corpus, split)
    data: list[str] = [
        "panel rule ref k n right changes wins losses plus minus equal".replace(
            " ", "\t"
        )
    ]
    details: list[str] = ["rule\tkey\tvalue"]
    for panel, rows in panels(trials):
        for method in METHODS:
            if panel == "all":
                for key, value in sorted(describe(rows, method).items()):
                    details.append(f"{method}\t{key}\t{value}")
            for ref in REFERENCES:
                if method == ref:
                    continue
                for k in (1, 2, LIMIT):
                    answer = paired(rows, method, ref, k)
                    data.append(
                        "\t".join([panel, method, ref, str(k), *map(str, answer)])
                    )
    for content, ext in [(data, "pairs"), (details, "details")]:
        (HOME / f"{split}-{corpus}-{ext}.tsv").write_text(
            "\n".join(content) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=LENGTH)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    report(args.corpus, args.split)
