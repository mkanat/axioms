"""Check if each reference was in the actual source row or after the prompt."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import Corpus
from ai.training.names.run import HERE, OUT, SOURCES, possible
from ai.training.names.score import cases
from ai.training.subjects.run import Text
from ai.training.subjects.study import contains

if TYPE_CHECKING:
    from ai.training.names.score import Case


def evidence(book: Corpus, text: Text, case: Case, subject: str) -> dict[str, bool]:
    """Look up which parts of the answer and question occurred together."""
    table = book.table
    t, p = case
    if subject not in t.prompt:
        raise ValueError("Unaligned subject and prompt")
    prompt = table.encode(tokenize(t.prompt).split())
    answer = table.encode(t.expected.split())
    row = int(p["row"])
    lead = book.text(row) if row >= 0 else []
    good = case.correct("capital_end")
    gain = good and case.short()
    flags = {
        "same_subject": tokenize(subject).casefold() == p["subject"],
        "in_prompt": contains(prompt, answer) and min(answer) > 0,
        "after_full": table.contains(prompt + answer),
        "after_three": table.contains(prompt[-3:] + answer),
        "after_two": table.contains(prompt[-2:] + answer),
        "after_one": table.contains(prompt[-1:] + answer),
        "title": t.expected in book.pages,
        "lead": contains(lead, answer),
        "switch": p["switch"] == "1",
        "correct": good,
        "base": case.correct("base"),
        "gain": gain,
    }
    if case.short() and p["switch"] == "1":
        evidence = possible(book, text.row(row), row, int(p["at"]))
        obs = next((o for o in evidence if o.value == t.expected), None)
        if bool(obs) != case.possible():
            raise ValueError("Changed length or incompatible prefix")
        print(row, t.expected, p["base"], p["capital_end"], obs)
    return flags


def audit(source: str, group: str) -> None:
    """Report failures by phrasing and check the underlying training records."""
    samples = cases(source, group)
    folder = ROOT / source
    book = Corpus(folder)
    text = Text(folder / "train.txt", book)
    subjects = [
        row.split("\t")[0]
        for row in (HERE / "sources.tsv").read_text(encoding="utf-8").splitlines()
    ]
    totals: Counter[str] = Counter()
    by_order: list[Counter[str]] = [Counter(), Counter()]
    out: list[str] = []
    for i, case in enumerate(samples):
        flags = evidence(book, text, case, subjects[i // 2])
        good = flags["correct"]
        gain = flags["gain"]
        p = case.predictions
        for key, enabled in flags.items():
            totals[key] += enabled
            by_order[i % 2][key] += enabled
            totals[key + "_hits"] += enabled and good
            totals[key + "_gains"] += enabled and gain
        if (
            i % 2
            and p["row"] == samples[i - 1].predictions["row"]
            and int(p["row"]) >= 0
        ):
            totals["same_focus"] += 1
            before = samples[i - 1].correct("capital_end")
            totals["same_focus_different_hit"] += good != before
        if not out:
            out.append("\t".join(["id", "answer", *flags]))
        out.append(
            "\t".join(
                [str(i + 1), case.test.expected, *(str(int(n)) for n in flags.values())]
            )
        )
    (OUT / f"{source}-audit.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("total", dict(totals))
    print("first", dict(by_order[0]))
    print("second", dict(by_order[1]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=SOURCES)
    parser.add_argument("--group", default="test", choices=("test", "blind"))
    args = parser.parse_args()
    audit(args.source, args.group)
