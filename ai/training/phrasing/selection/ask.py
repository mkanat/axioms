"""Complete a factual prompt using only the position evidence in training."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.names.run import SOURCES
from ai.training.phrasing.descriptions.decide import additions
from ai.training.phrasing.descriptions.gather import MISSING, Study
from ai.training.phrasing.evidence import CLOSE, EARLY
from ai.training.phrasing.ordering.run import Reader
from ai.training.phrasing.selection.run import proposals
from ai.training.phrasing.selection.subjects import articles

if TYPE_CHECKING:
    from pathlib import Path

type Result = dict[str, str]


def printed(path: Path, rows: dict[int, str]) -> dict[str, str]:
    """Recover the observed capitalization of a heading for display only."""
    names = {}
    if rows:
        with path.open(encoding="utf-8") as stream:
            for i, text in enumerate(stream):
                if i in rows:
                    name = text.rstrip("\n").partition(" ( ")[0]
                    if name.casefold() == rows[i]:
                        names[rows[i]] = name
                    if len(names) == len(rows):
                        break
    return names


def decision(row: Result) -> list[str]:
    """Show the choice between readings, including rejected signed answers."""
    if not row["ordered"]:
        return ["No signed proposal. Using description."]
    proposal = row["ordered"].partition("|")[0]
    other = row["counterpart"].partition("|")[0]
    lines = [
        (
            f"Learned {row['left']!r} to {row['right']!r} on {row['forward']} "
            f"distinct Masses, with {row['reverse']} in reverse."
        ),
        f"Signed proposal {proposal} uses {row['on']!r}.",
    ]
    if other:
        lines.append(f"Opposite direction gives {other} with {row['off']!r}.")
    else:
        lines.append("No proposal in the opposite direction.")
    if row.get("blocked") == "1":
        lines.append("The readings used different subject articles. Using description.")
    elif row["active"] == "1":
        lines.append("Using signed proposal.")
    else:
        lines.append("Insufficient or indistinct evidence. Using description.")
    return lines


def evidence(study: Study, row: Result, title: str) -> list[str]:
    """Describe which comparisons supported this particular completion."""
    lines = decision(row)
    if row["active"] == "1":
        lines.append(
            f"Aligned on {row['on']!r} following {row['left']!r} in the subject "
            f"and {row['right']!r} in the proposed answer."
        )
    elif title:
        sample = study.question(row["prompt"])
        words = study.book.table.words
        added = additions(words, sample).after
        if added:
            ending = " ".join(words[x] for x in sample.forward.ending)
            n = sample.forward.ranked[0].titles
            lines.append(
                f"Added {words[added]!r} from {n} of {sample.forward.used} "
                f"introductions to names following {ending!r}."
            )
        proposed = next(x for x in sample.choices if x.title == title)
        observed = [*sample.cues, added] if added else sample.cues
        for code in observed:
            position = proposed.positions[code]
            if position.opening < EARLY:
                lines.append(
                    f"{words[code]!r} matched at {position.opening} in the answer introduction."
                )
            if position.before <= CLOSE:
                lines.append(
                    f"{words[code]!r} matched {position.before} positions before the name."
                )
        if proposed.at < MISSING:
            lines.append(f"Name at {proposed.at} in subject row {sample.row}.")
        if proposed.back < MISSING:
            lines.append(f"Subject at {proposed.back} in answer row {proposed.row}.")
        if proposed.outside.both:
            lines.append(f"Joint mentions in {proposed.outside.both} other rows.")
    if "|" in row["selected"]:
        lines.append("A tie required alphabetical order.")
    return lines


def explain(
    folder: Path, questions: list[str], *, trace: bool, same_article: bool = False
) -> None:
    """Run the two checks and optionally require article agreement."""
    reader = Reader(folder)
    study = Study(reader.book, reader.text)
    records = []
    locations = {}
    for prompt in questions:
        row = proposals(reader, study, prompt)
        if same_article and row["active"] == "1":
            left, right = articles(reader.book, reader.text, row)
            if left != right:
                row.update(active="0", selected=row["described"], blocked="1")
        title = row["selected"].partition("|")[0]
        if title:
            origin = reader.book.pages.get(title)
            if origin is None:
                origin = next(n for n, x in reader.extra.items() if x == title)
            locations[origin] = title
        records.append((prompt, title, evidence(study, row, title) if trace else []))
    spelling = printed(folder / "train.titles", locations)
    for prompt, title, lines in records:
        print(prompt, spelling.get(title, title) or "[no answer]")
        for text in lines:
            print(" ", text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument(
        "--same-article", action="store_true", help="Apply the extra exploratory check."
    )
    parser.add_argument("prompt", nargs="+")
    args = parser.parse_args()
    explain(
        ROOT / args.source,
        args.prompt,
        trace=args.trace,
        same_article=args.same_article,
    )
