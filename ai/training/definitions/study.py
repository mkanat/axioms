"""Measure title coverage and rank with reference answers hidden from construction."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.evaluate import PANEL
from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import Corpus, propose

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.definitions.run import Result

FRESH = Path(__file__).with_name("fresh.tsv")
METHODS = (
    "combined",
    "no_reverse",
    "no_start",
    "no_usage",
    "no_order",
    "common",
    "unordered",
    "signed",
    "reflected",
    "reuse",
    "reciprocal",
    "from_title",
    "close",
)
OUT = ROOT / "definitions"


class Trial(NamedTuple):
    """A prompt with an independent reference used only to check the answer."""

    group: str
    prompt: str
    expected: str


def questions(path: Path) -> Iterator[Trial]:
    """Omit prose prompts from the development files."""
    for line in path.read_text(encoding="utf-8").splitlines():
        group, prompt, answer = line.split("\t")
        if group not in {"prose", "explanation"}:
            yield Trial(group, prompt, tokenize(answer).casefold())


def coverage(corpus: Corpus, item: Trial, result: Result) -> dict[str, bool]:
    """Check several different ways the requested answer could be available."""
    table = corpus.table
    target = item.expected
    ids = table.encode(target.split())
    prompt = table.encode(tokenize(item.prompt).split())
    return {
        "title": target in corpus.pages,
        "lead": table.contains(ids),
        "after": table.contains(prompt[-1:] + ids),
        "after3": table.contains(prompt[-3:] + ids),
        "exact": table.contains(prompt + ids),
        "reached": any(r.answer == target for r in result.rows),
        "mention": target in result.reverse,
        "two_way": target in result.reverse
        and any(r.answer == target for r in result.rows),
    }


def hits(answers: list[str], expected: str, method: str) -> int:
    """Count a generated continuation if it begins with the entire reference."""
    if method == "close":
        return int(bool(answers) and (answers[0] + " ").startswith(expected + " "))
    if expected not in answers:
        return 0
    return answers.index(expected) + 1


def run(corpus: Corpus, source: str, path: Path) -> None:
    """Keep every success and failure together with its specific evidence."""
    total: Counter[str] = Counter()
    top: Counter[str] = Counter()
    reach: Counter[str] = Counter()
    log: list[str] = []
    predictions = []
    for i, item in enumerate(questions(path), 1):
        result = propose(corpus, item.prompt)
        available = coverage(corpus, item, result)
        total.update(available)
        total["trials"] += 1
        output = [str(i), item.group, item.prompt, item.expected]
        for method in METHODS:
            answers = result.answers.get(method, [])
            k = hits(answers, item.expected, method)
            top[method] += k == 1
            reach[method] += k > 0
            output.append(" | ".join(answers))
        predictions.append("\t".join([output[0], *output[4:]]))
        output.extend(str(int(v)) for v in available.values())
        log.append("\t".join(output))
        print(
            i,
            item.expected,
            ">>",
            *(
                result.answers.get(x, ["-"])[0]
                for x in ("unordered", "signed", "reciprocal")
            ),
            sep="\t",
            flush=True,
        )
    header = [
        "i",
        "group",
        "prompt",
        "answer",
        *METHODS,
        *[k for k in total if k != "trials"],
    ]
    OUT.mkdir(exist_ok=True)
    (OUT / f"{source}-{path.stem}.tsv").write_text(
        "\t".join(header) + "\n" + "\n".join(log) + "\n", encoding="utf-8"
    )
    (OUT / f"{source}-{path.stem}.predictions").write_text(
        "\n".join(predictions) + "\n", encoding="utf-8"
    )
    print(path.stem, source, dict(total))
    print("First", dict(top))
    print("Five", dict(reach), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["encyclopedia", "structured"])
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    news = Corpus(ROOT / args.source)
    for panel in [FRESH] if args.fresh else [PANEL, PANEL.with_name("replication.tsv")]:
        run(news, args.source, panel)
