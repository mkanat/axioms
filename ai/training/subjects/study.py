"""Freeze continuations before scoring either of the two new factual panels."""

from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import PANEL as EARLIER
from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import Corpus, propose
from ai.training.definitions.study import FRESH, questions
from ai.training.subjects.run import Text, query, select

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.subjects.run import Choice, Subject

OUT = ROOT / "subjects"
PANEL = Path(__file__).parent
RULES = ("first", "widest", "count", "any", "upper", "after", "before", "frequent")
METHODS = ("primary", "combined", "free", "no_case", *RULES)


def contains(words: Sequence[int], target: list[int]) -> bool:
    """Check for a contiguous Collection within the source article."""
    return any(
        list(words[i : i + len(target)]) == target
        for i, x in enumerate(words)
        if x == target[0]
    )


def proposals(
    book: Corpus, text: Text, prompt: str
) -> tuple[Subject | None, dict[str, Choice]]:
    """Apply the position controls to the same candidate inventory."""
    focus, choices = query(book, text, prompt)
    return focus, select(choices)


def response(book: Corpus, text: Text, prompt: str) -> dict[str, str]:
    """Use a capitalized subject and at least two witnessed final positions."""
    focus, options = proposals(book, text, prompt)
    results = propose(book, prompt).answers
    base = results.get("combined", [""])[0]
    pick = options.get("after")
    use = bool(focus and focus.capitals and pick and pick.forward >= 2)
    main = pick.title if use and pick else base
    scores = {"primary": main, "combined": base, "free": results["close"][0]}
    loose = options.get("any")
    scores["no_case"] = loose.title if loose and loose.forward >= 2 else base
    for key in RULES:
        scores[key] = options[key].title if use else base
    table = book.table
    ids = table.encode(tokenize(prompt).split())
    answer = table.encode(main.split())
    flags = {
        "subject": focus.title if focus else "",
        "row": str(focus.row if focus else -1),
        "switch": str(int(use)),
        "changed": str(int(main != base)),
        "positions": str(pick.forward if pick else -1),
        "complete": str(int(bool(answer) and table.contains(ids + answer))),
        "last3": str(int(bool(answer) and table.contains(ids[-3:] + answer))),
        "local": "0",
    }
    if use and focus and pick:
        i, j = table.starts[focus.row : focus.row + 2]
        flags["local"] = str(
            int(contains(table.text[i:j], ids[-pick.forward :] + answer))
        )
    return {**scores, **flags}


def predict(book: Corpus, text: Text, prompts: list[str], target: Path) -> None:
    """Accept prompts only and keep every proposed response for later evaluation."""
    records: list[str] = []
    for i, prompt in enumerate(prompts, 1):
        answers = response(book, text, prompt)
        if not records:
            records.append("\t".join(["i", "prompt", *answers]))
        records.append("\t".join([str(i), prompt, *answers.values()]))
        if i % 20 == 0:
            print(target, i, flush=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    data = ("\n".join(records) + "\n").encode()
    target.write_bytes(data)
    print(target, sha256(data).hexdigest(), flush=True)


def inputs(panel: str, *, blind: bool) -> list[str]:
    """Read the prompts in the order supplied by their authors."""
    if panel == "dev":
        return [
            t.prompt
            for path in (EARLIER, EARLIER.with_name("replication.tsv"), FRESH)
            for t in questions(path)
        ]
    path = (
        ROOT / f"{panel}_prompts" / "visible.tsv" if blind else PANEL / f"{panel}.tsv"
    )
    return [
        line.split("\t")[1] for line in path.read_text(encoding="utf-8").splitlines()
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["structured", "encyclopedia"])
    parser.add_argument("panels", choices=["atlas", "plain", "dev"], nargs="+")
    parser.add_argument("--blind", action="store_true")
    args = parser.parse_args()
    folder = ROOT / args.source
    book = Corpus(folder)
    text = Text(folder / "train.txt", book)
    for panel in args.panels:
        suffix = "-blind" if args.blind else ""
        predict(
            book,
            text,
            inputs(panel, blind=args.blind),
            OUT / f"{args.source}-{panel}{suffix}.tsv",
        )
