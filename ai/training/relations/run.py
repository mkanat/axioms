"""Complete a prompt, or write the predictions for the blind panel."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import DEST, tokenize
from ai.training.relations.checks import checks, inside
from ai.training.relations.transfer import align, predict, subsets

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.relations.transfer import Examples, Row, Table

PANEL = Path(__file__).with_name("panel")
PREDICTIONS = DEST.parent / "relations" / "predictions.jsonl"
DOMAINS = ("elements", "films", "novels", "composers")
FIELDS = ("first", "second")
STUDIES = ("original", "checks", "people", "structured")


def output(study: str) -> Path:
    """Keep the original prediction file independent of later comparisons."""
    if study == "original":
        return PREDICTIONS
    return PREDICTIONS.with_name(study + ".jsonl")


def domains(study: str) -> tuple[str, ...]:
    """Use a separate set of questions for the transfer to new biographies."""
    return ("people",) if study == "people" else DOMAINS


def source(study: str) -> Path:
    """Select one training snapshot at a time."""
    return DEST.with_name("structured") if study == "structured" else DEST


def records(name: str) -> Iterator[dict[str, str]]:
    """Apply the same tokenization to all panel fields as to the corpus."""
    with (PANEL / f"{name}.tsv").open(encoding="utf-8") as rows:
        header = next(rows).split()
        for row in rows:
            yield dict(
                zip(header, map(tokenize, row.rstrip("\n").split("\t")), strict=True)
            )


def demos(domain: str, field: str) -> Examples:
    """Construct the prompt's earlier rows from one column only."""
    if domain == "people":
        domain = "composers"
    return [(r["title"], r[field]) for r in records(f"{domain}.demos")]


def titles(domain: str) -> list[str]:
    """Read the held-out subjects without their continuations."""
    return [r["title"] for r in records(f"{domain}.queries")]


def pages(subjects: set[str], corpus: Path = DEST) -> dict[str, Row]:
    """Fetch exact headings only. Require unambiguous tokenized titles."""
    wanted = {title.encode() + b"\n" for title in subjects}
    result: dict[str, Row] = {}
    with (
        (corpus / "train.titles").open("rb") as names,
        (corpus / "train.txt").open("rb") as leads,
    ):
        for name, lead in zip(names, leads, strict=True):
            if name in wanted:
                title = name.decode().rstrip("\n")
                if title in result:
                    raise ValueError(f"Multiple pages match {title!r}")
                result[title] = tuple(lead.decode().split())
    return result


def panel_pages(study: str) -> dict[str, Row]:
    """Share one scan of the corpus among the independent prompts."""
    subjects: set[str] = set()
    for domain in domains(study):
        examples = {x for x, _ in demos(domain, "first")}
        keys = titles(domain)
        n = 60 if domain == "people" else 30
        if len(examples) != 8 or len(set(keys)) != n or examples.intersection(keys):
            raise ValueError(f"Unexpected demonstration or test subjects in {domain}")
        subjects.update(examples)
        subjects.update(keys)
    return pages(subjects, source(study))


def rotate(examples: Examples) -> Examples:
    """Pair each example title with the next example's answer, wrapping once."""
    return [
        (x, examples[(i + 1) % len(examples)][1]) for i, (x, _) in enumerate(examples)
    ]


def show(table: Table) -> None:
    """Print the best-supported signed positions, retaining ties in the counts."""
    print(sum(map(bool, table.examples)), "witnessed examples")
    print(sorted(table.positions.items(), key=lambda t: (-t[1], t[0]))[:6])


def parse(prompt: str) -> tuple[Examples, str]:
    """Treat vertical bars as row breaks and equals signs as field anchors."""
    pairs = []
    for row in prompt.split("|"):
        title, sep, answer = row.partition("=")
        if not sep or not tokenize(title):
            raise ValueError("Use rows 'title = answer' and finish with 'title ='.")
        pairs.append((tokenize(title), tokenize(answer)))
    x, blank = pairs.pop()
    if blank or not pairs or any(not answer for _, answer in pairs):
        raise ValueError("Only the last row should have an empty answer.")
    return pairs, x


def single(prompt: str, study: str) -> None:
    """Find the answer in the paragraph belonging to the given title."""
    pairs, x = parse(prompt)
    data = pages({title for title, _ in pairs} | {x}, source(study))
    table = align(data, pairs)
    show(table)
    if x not in data:
        print("No exact training title", x)
    row = data.get(x, ())
    choices = predict(row, table, align(data, rotate(pairs)), pairs)
    if study in {"checks", "people"}:
        choices.update(checks(x, row, table, *inside(data, pairs)))
    for name, winners in choices.items():
        print(name, winners[:5], len(winners))


def freeze(study: str) -> None:
    """Run every prompt without opening a file of reference continuations."""
    data = panel_pages(study)
    target = output(study)
    target.parent.mkdir(exist_ok=True, parents=True)
    with target.open("w", encoding="utf-8") as out:
        for domain in domains(study):
            for field in FIELDS:
                print(domain, field)
                examples = demos(domain, field)
                table = align(data, examples)
                shifted = align(data, rotate(examples))
                extra = (
                    inside(data, examples) if study in {"checks", "people"} else None
                )
                show(table)
                if extra:
                    print("cuts", sorted(extra[1]))
                for title in titles(domain):
                    row = data.get(title, ())
                    choices = predict(row, table, shifted, examples)
                    if extra:
                        choices.update(checks(title, row, table, *extra))
                    record = [domain, field, title, choices, list(subsets(row, table))]
                    print(json.dumps(record), file=out)
    print(hashlib.sha256(target.read_bytes()).hexdigest(), target)


def main() -> None:
    """Use one prompt if specified, otherwise run the whole panel."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", help="For example 'Copper = Cu|Boron = B|Carbon ='")
    parser.add_argument("--study", choices=STUDIES, default="original")
    args = parser.parse_args()
    if args.prompt:
        single(args.prompt, args.study)
    else:
        freeze(args.study)


if __name__ == "__main__":
    main()
