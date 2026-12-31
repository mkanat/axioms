"""Freeze chains of two completions without reading the reference answers."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.chains.links import follow, relation, winners
from ai.training.corpus.encyclopedia import DEST, tokenize
from ai.training.relations.run import demos, titles
from ai.training.relations.transfer import spans

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.chains.links import Predictions, Relation
    from ai.training.relations.transfer import Row

PANEL = Path(__file__).with_name("panel")
OUTPUT = DEST.parent / "chains"
DOMAINS = ("films", "novels")
ROLES = {"birth": "first", "death": "second"}
type Questions = list[tuple[str, str]]
type Results = dict[str, Predictions]


def lookup(keys: set[str]) -> dict[str, Row]:
    """Use one training article per exact heading. Reject ambiguous headings."""
    wanted = {key.encode() + b"\n" for key in keys}
    rows = {}
    identities = set()
    repeated = set()
    with (
        (DEST / "train.titles").open("rb") as names,
        (DEST / "train.ids").open("rb") as ids,
        (DEST / "train.txt").open("rb") as bodies,
    ):
        for name, page, body in zip(names, ids, bodies, strict=True):
            if name not in wanted:
                continue
            if page in identities:
                raise ValueError("Expected one row per article ID")
            identities.add(page)
            title = name.decode().strip()
            if title in rows:
                repeated.add(title)
            rows[title] = tuple(body.decode().split())
    for title in repeated:
        del rows[title]
    return rows


def questions(*, dev: bool) -> Questions:
    """Use the earlier panel's questions for development only."""
    tasks = []
    for domain in DOMAINS:
        if dev:
            subjects = titles(domain)
        else:
            path = PANEL / f"{domain}.queries.tsv"
            header, *names = path.read_text(encoding="utf-8").splitlines()
            if header != "title" or any("\t" in line for line in names):
                raise ValueError("Expected only the title in each row")
            subjects = list(map(tokenize, names))
        if len(set(subjects)) != len(subjects):
            raise ValueError("Duplicate test title")
        tasks.extend((domain, title) for title in subjects)
    return tasks


def years(data: dict[str, Row]) -> dict[str, Relation]:
    """Use the same composer examples for both domains."""
    return {
        key: relation(data, demos("composers", field), letters=True)
        for key, field in ROLES.items()
    }


def trace(
    title: str,
    scores: dict[str, int],
    data: dict[str, Row],
    second: dict[str, Relation],
) -> None:
    """Print the first and second counts before combining them."""
    print("heading, signed support at first step, second support and answers")
    for name in sorted(scores, key=lambda y: (-scores[y], y)):
        if name in data and name != title:
            print(name, scores[name], end="")
            for role, rule in second.items():
                dates = rule.score(name, data[name])["signed"]
                print(" ", role, max(dates.values(), default=0), winners(dates), end="")
            print()


def solve(
    tasks: Questions, *, controls: bool = False, details: bool = False
) -> Iterator[tuple[str, str, Results]]:
    """Batch exact lookups without sharing any positions among the queries."""
    prompts = {d: demos(d, "first") for d, _ in tasks}
    keys = {title for _, title in tasks}
    shown = {title for pairs in prompts.values() for title, _ in pairs}
    shown.update(title for title, _ in demos("composers", "first"))
    data = lookup(shown | keys)
    # Retrieve headings for all spans before ranking any proposed answer.
    matches: set[str] = set()
    for title in keys:
        row = data.get(title, ())
        matches.update(" ".join(row[i:j]) for i, j in spans(row))
    data.update(lookup(matches - data.keys()))
    first = {domain: relation(data, examples) for domain, examples in prompts.items()}
    second = years(data)
    for domain, title in tasks:
        ranks = first[domain].score(title, data.get(title, ()), open_width=True)
        if details:
            trace(title, ranks["signed"], data, second)
        yield (
            domain,
            title,
            {
                role: follow(title, ranks, data, example, controls=controls)
                for role, example in second.items()
            },
        )


def output(*, dev: bool) -> Path:
    """Keep the development run and the blind predictions separate."""
    return OUTPUT / ("development.jsonl" if dev else "predictions.jsonl")


def main() -> None:
    """Run the chosen prompts or save predictions for both domains."""
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--dev", action="store_true")
    options.add_argument("--film")
    options.add_argument("--novel")
    args = parser.parse_args()
    if args.film or args.novel:
        domain = "films" if args.film else "novels"
        title = tokenize(args.film or args.novel)
        for _, _, result in solve([(domain, title)], details=True):
            for key, methods in result.items():
                print(title, key)
                for name, chains in methods.items():
                    if not name.startswith("rotated"):
                        print(name, chains[0])
        return
    predictions = list(solve(questions(dev=args.dev)))
    target = output(dev=args.dev)
    target.parent.mkdir(exist_ok=True, parents=True)
    with target.open("w", encoding="utf-8") as stream:
        for row in predictions:
            print(json.dumps(row, sort_keys=True), file=stream)
    print(
        len(predictions),
        "subjects",
        hashlib.sha256(target.read_bytes()).hexdigest(),
        target,
    )


if __name__ == "__main__":
    main()
