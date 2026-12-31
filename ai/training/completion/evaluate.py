"""Audit continuation without showing the writer any right-hand evidence."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.completion.run import complete, trim
from ai.training.corpus.overlap import excluded

if TYPE_CHECKING:
    from collections.abc import Iterator

PANEL = Path(__file__).with_name("prompts.tsv")
OUT = ROOT / "completion"
METHODS = ("count", "single", "paired", "paragraph", "row", "close", "new")
BLIND = ("single", "row", "close", "new")
type Case = tuple[str, list[str], list[str]]


def key(text: str) -> str:
    """Assign one blind ID to each distinct display."""
    return sha256(text.encode()).hexdigest()[:12]


def trials(corpus: str) -> Iterator[Case]:
    """Read independent prompts or the first 12 positions of a paragraph."""
    if corpus == "panel":
        for row in PANEL.read_text(encoding="utf-8").splitlines():
            kind, prompt, gold = row.split("\t")
            yield kind, prompt.split(), gold.casefold().split()
        return
    samples: dict[str, list[tuple[str, int]]] = defaultdict(list)
    path = ROOT / corpus / "test.txt"
    ids = path.with_suffix(".ids").read_text(encoding="utf-8").splitlines()
    with path.open(encoding="utf-8") as source:
        for i, line in enumerate(source):
            words = line.split(maxsplit=12)
            if len(words) >= 12 and words[11].isalpha():
                samples[ids[i]].append((key(f"{ids[i]}/{i}"), i))
    selected = {i for pairs in samples.values() for _, i in sorted(pairs)[:10]}
    with path.open(encoding="utf-8") as source:
        for i, line in enumerate(source):
            if corpus == "pg19" and i not in selected:
                continue
            words = line.casefold().split()
            if len(words) >= 12 and words[11].isalpha():
                yield ids[i], words[:12], words[12:] or [""]


def scores(source: str) -> dict[str, int]:
    """Use the lower of the two independent ratings."""
    result: dict[str, int] = {}
    path = PANEL.with_name(f"{source}.tsv")
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            label, a, b = line.split("\t")
            result[label] = min(int(a), int(b))
    return result


def longest(index: Index, tail: list[int]) -> int:
    """Find the longest contiguous copied interval anywhere in the continuation."""
    best = 0
    for end in range(1, len(tail) + 1):
        # A newly longer match must exceed the old maximum by exactly one.
        if index.contains(tail[end - 1 - best : end]):
            best += 1
    return best


class Trial(NamedTuple):
    """One continuation with its reference kept separate during construction."""

    doc: str
    prompt: list[str]
    expected: list[str]
    output: list[int]

    def score(self, index: Index, summary: Counter[str]) -> None:
        """Account for hits, abstentions and reuse of contiguous Collections."""
        doc, prompt, expected, output = self
        summary["cases"] += 1
        triple = len(expected) >= 3
        known = triple and index.contains(index.encode(prompt + expected[:3]))
        summary["available"] += triple
        summary["prior15"] += known
        summary["alpha"] += expected[0].isalpha()
        if not output:
            return
        words = [index.words[x] for x in output]
        summary["wrote"] += 1
        done = words[-1] in {"", ".", "?", "!"}
        summary["ended"] += done
        summary["next"] += words[0] == expected[0]
        summary["next_alpha"] += words[0] == expected[0] and expected[0].isalpha()
        summary["two"] += len(expected) >= 2 and words[:2] == expected[:2]
        hit = triple and words[:3] == expected[:3]
        summary["three"] += hit
        summary["from15"] += hit and known
        summary["from4"] += hit and index.contains(
            index.encode(prompt[-1:]) + output[:3]
        )
        if doc in {"fact", "contrast"}:
            summary[doc] += words[: len(expected)] == expected
        body = trim(index, output)
        copied = longest(index, body)
        novel = copied < len(body)
        short = bool(body) and 4 * copied <= 3 * len(body)
        summary["text"] += bool(body)
        summary["novel"] += novel
        summary["novel_ended"] += novel and done
        summary["one_away"] += novel and copied == len(body) - 1
        summary["max75"] += short

    def display(
        self,
        index: Index,
        summary: Counter[str],
        ratings: dict[str, int],
        displays: dict[str, str],
        review: dict[str, int],
    ) -> None:
        """Attach the frozen judgments to the exact output shown to both readers."""
        if not self.output:
            return
        words = [index.words[x] for x in self.output]
        done = words[-1] in {"", ".", "?", "!"}
        body = trim(index, self.output)
        sentence = " ".join([*self.prompt, *words]).strip()
        label = key(sentence)
        displays[label] = sentence
        if ratings and body:
            copied = longest(index, body)
            summary["formed"] += ratings[label] >= 1
            summary["coherent"] += ratings[label] == 2
            summary["new_coherent"] += (
                ratings[label] == 2 and copied < len(body) and done
            )
            summary["max75_coherent"] += (
                ratings[label] == 2 and 4 * copied <= 3 * len(body) and done
            )
            if review:
                approved = ratings[label] == review[label] == 2 and done
                summary["strict_formed"] += review[label] >= 1
                summary["strict_coherent"] += review[label] == 2
                summary["all_coherent"] += approved
                summary["all_new"] += approved and copied < len(body)
                summary["all_max75"] += approved and 4 * copied <= 3 * len(body)


def evaluate(index: Index, corpus: str, method: str, source: str) -> None:
    """Separate verbal additions from punctuation and reuse from generalization."""
    ratings = scores(source) if method in BLIND else {}
    review = scores("strict") if corpus == "panel" and ratings else {}
    displays: dict[str, str] = {}
    per_doc: dict[str, Counter[str]] = defaultdict(Counter)
    contrasts: list[list[int]] = []
    for doc, prompt, expected in trials(corpus):
        output = [s.word for s in complete(index, prompt, method, 16)]
        summary = per_doc[doc]
        t = Trial(doc, prompt, expected, output)
        t.score(index, summary)
        if doc == "contrast":
            contrasts.append(output)
        if corpus == "panel":
            t.display(index, summary, ratings, displays, review)
    total: Counter[str] = Counter()
    for report in per_doc.values():
        total.update(report)
    if contrasts:
        total["same"] = sum(
            a == b for a, b in zip(contrasts[::2], contrasts[1::2], strict=True)
        )
    print(source, corpus, method, dict(total), flush=True)
    if corpus == "pg19":
        flagged = excluded("test")
        screened: Counter[str] = Counter()
        for doc, report in per_doc.items():
            if doc not in flagged:
                screened.update(report)
        print(source, "screened", method, dict(screened), flush=True)
    write(source, corpus, method, per_doc, displays)


def write(
    source: str,
    corpus: str,
    method: str,
    per_doc: dict[str, Counter[str]],
    displays: dict[str, str],
) -> None:
    """Write per-document results or the blinded displays to the scratch area."""
    directory = OUT / source
    directory.mkdir(parents=True, exist_ok=True)
    if corpus == "panel":
        (directory / f"{method}.tsv").write_text(
            "".join(f"{k}\t{v}\n" for k, v in sorted(displays.items())),
            encoding="utf-8",
        )
    else:
        fields = sorted({f for report in per_doc.values() for f in report})
        rows = ["\t".join(["doc", *fields])]
        rows.extend(
            "\t".join([doc, *(str(r[k]) for k in fields)]) for doc, r in per_doc.items()
        )
        (directory / f"{corpus}-{method}.txt").write_text(
            "\n".join(rows) + "\n", encoding="utf-8"
        )


def blind(directory: Path) -> None:
    """Deduplicate and sort independent prompts by opaque ID."""
    lines = {
        line
        for name in BLIND
        for line in (directory / f"{name}.tsv").read_text(encoding="utf-8").splitlines()
    }
    if len({line.split("\t")[0] for line in lines}) != len(lines):
        raise ValueError("Colliding IDs")
    (directory / "blind.tsv").write_text(
        "\n".join(sorted(lines)) + "\n", encoding="utf-8"
    )
    print(len(lines), "distinct items")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["pg19", "wiki", "panel"])
    parser.add_argument(
        "--source",
        choices=["pg1m", "pg10m", "pg100m", "pg1000m", "pg19", "wiki"],
        default="wiki",
    )
    parser.add_argument("methods", nargs="*", default=[])
    args = parser.parse_args()
    table = Index(ROOT / args.source / "index")
    for rule in args.methods or METHODS:
        if rule not in METHODS:
            raise ValueError(rule)
        evaluate(table, args.corpus, rule, args.source)
    if args.corpus == "panel" and not args.methods:
        blind(OUT / args.source)
