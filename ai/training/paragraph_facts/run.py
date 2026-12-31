"""Finish one supplied beginning at a time using only English article text."""

from __future__ import annotations

import argparse
import json
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import DEST, tokenize
from ai.training.paragraph_facts.learn import OUT, roster
from ai.training.paragraph_facts.write import (
    Article,
    Rules,
    from_opening,
    options,
    unmatched,
)

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.corpus.articles.lookup import Page
    from ai.training.paragraph_facts.learn import Document
    from ai.training.paragraph_facts.write import Link, Offer, Spellings


PANELS = ("dev", "title", "known", "full")
LIMITS = (2, 5, 10, 20, 50)
FORMS = (
    "{} was born in the city of",
    "{} died in the city of",
    "The place of birth of {} was",
    "The place of death of {} was",
)


def lookup(books: Articles, names: dict[str, str]) -> dict[str, Page]:
    """Resolve only exact folded headings without seeing the contents."""
    wanted = {tokenize(title).casefold(): key for key, title in names.items()}
    if len(wanted) != len(names):
        raise ValueError("Repeated subject")
    result = {}
    with (DEST / "train.titles").open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            key = wanted.get(line.rstrip().casefold())
            if key is not None and key not in result:
                result[key] = books.at(i)
    return result


def replacements(pages: dict[str, Page]) -> dict[str, str]:
    """Pass each full body to the previous person in order of article length."""
    keys = sorted(pages, key=lambda k: (pages[k].tokens, k))
    return dict(zip(keys, keys[1:] + keys[:1], strict=True))


class Request(NamedTuple):
    """One prompt with the Collection naming its subject delimited."""

    title: str
    prompt: str


class Source(NamedTuple):
    """The actual article, and an alternative body for a control."""

    rows: Document
    displaced: Document


class Answer(NamedTuple):
    """Record chosen positions without comparing them with a reference."""

    role: Link | None
    spells: Spellings | None
    choices: dict[str, Offer | None]


def answer(rules: Rules, q: Request, data: Source) -> Answer:
    """Keep only the visible name and prompt, their article and learned alignments."""
    link = rules.link(unmatched(q.title, q.prompt))
    if not link or not data.rows:
        return Answer(link, None, {})
    spellings = from_opening(data.rows, link)
    proposals = options(Article(data.rows), link, spellings)
    for n in LIMITS:
        subset = data.rows[:n]
        if n >= len(data.rows):
            proposals[f"through{n}"] = proposals["both"]
        else:
            proposals[f"through{n}"] = Article(subset).choose(
                link.proposed, link.left, from_opening(subset, link).chosen().value
            )
    if data.displaced:
        replaced = (data.rows[0], *data.displaced[1:])
        proposals["displaced"] = Article(replaced).choose(
            link.proposed, link.left, from_opening(replaced, link).chosen().value
        )
    return Answer(link, spellings, proposals)


def results_path(panel: str, stride: int) -> Path:
    """Name the file of unscored proposals."""
    return OUT / f"{panel}-{stride}.jsonl"


def panel_run(panel: str, stride: int) -> None:
    """Preserve every subject in the panel, including missing articles."""
    names = roster(panel)
    books = Articles("train")
    rules = Rules(stride)
    pages = lookup(books, names)
    others = replacements(pages)
    print(panel, len(names), "subjects", len(pages), "articles")
    with results_path(panel, stride).open("w", encoding="utf-8") as stream:
        for i, (key, title) in enumerate(names.items(), 1):
            data = Source((), ())
            page = alternate = ""
            if key in pages:
                p = pages[key]
                q = pages[others[key]]
                page, alternate = p.page, q.page
                data = Source(tuple(books.paragraphs(p)), tuple(books.paragraphs(q)))
            for form in FORMS:
                request = Request(title, form.format(title))
                pred = answer(rules, request, data)
                body = (key, page, alternate, request, pred)
                print(
                    json.dumps(body, ensure_ascii=False, separators=(",", ":")),
                    file=stream,
                )
            if not i % 100:
                print(i, flush=True)


def show(title: str, prompts: Sequence[str], stride: int) -> None:
    """Trace the answer from a supplied title and a beginning."""
    books = Articles("train")
    p = lookup(books, {"query": title}).get("query")
    if not p:
        print("No matching training title")
        return
    print("Page", p.page, "with", p.stop - p.first, "paragraphs")
    data = Source(tuple(books.paragraphs(p)), ())
    rules = Rules(stride)
    for prompt in prompts:
        result = answer(rules, Request(title, prompt), data)
        print(prompt)
        print(result.role)
        print(result.spells)
        for variant in ("lead", "literal", "word", "opening", "both"):
            proposal = result.choices.get(variant)
            if not proposal:
                print(variant, "no answer")
                continue
            span = proposal.name
            row = data.rows[span.paragraph].split()
            print(
                variant,
                span.name,
                span.paragraph,
                span.token,
                proposal.anchor,
                proposal.number,
            )
            print(" ".join(row[max(0, span.token - 16) : span.token + 8]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stride", type=int, default=1)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--panel", choices=PANELS)
    group.add_argument("--title")
    parser.add_argument("prompts", nargs="*")
    args = parser.parse_args()
    if args.title and args.prompts:
        show(args.title, args.prompts, args.stride)
    elif args.panel and not args.prompts:
        panel_run(args.panel, args.stride)
    else:
        parser.error("Use either --title with beginnings or --panel alone")
