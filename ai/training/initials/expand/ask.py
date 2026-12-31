"""Try a first-use completion from the saved training observations."""

from __future__ import annotations

import argparse

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import tokenize
from ai.training.initials.expand.align import Groups, local, terms
from ai.training.initials.expand.context import LIMIT, Prompt, examples
from ai.training.initials.expand.observe import CAPS
from ai.training.initials.expand.write import predict


def prompt(text: str) -> tuple[Prompt, bool]:
    """Accept a passage ending in the short spelling or an opening parenthesis."""
    rows = [tokenize(s).split() for s in text.strip().splitlines() if s.strip()]
    if not rows or not rows[-1]:
        raise ValueError("An article fragment is required")
    expand = rows[-1][-1] == "("
    if expand:
        rows[-1].pop()
    if not rows[-1] or not CAPS.fullmatch(rows[-1][-1]):
        raise ValueError(
            "End with two to six uppercase letters, optionally followed by ("
        )
    x = rows[-1].pop()
    prior = tuple(w.casefold() for row in rows for w in row)
    return Prompt(x, prior[-LIMIT:], min(len(rows[-1]), LIMIT)), expand


def reply(text: str, *, trace: bool) -> None:
    """Supply exactly the same observable inputs as the evaluation writer."""
    q, opened = prompt(text)
    first = q.short[0]
    training = Groups(r for r in examples("train", first) if r.prompt.short == q.short)
    if q.short not in training.earlier:
        raise ValueError(f"{q.short} lacks two readings witnessed on two pages each")
    (answer,) = predict(first, training, [q])
    from_page = next(r for r in training.earlier[q.short] if r.page == answer.page)
    if from_page.spelling.casefold() != answer.choices["align"]:
        raise ValueError("Unexpected witness")
    if opened:
        print(from_page.spelling + ")")
    else:
        print(answer.followers["plain"] or "(End)")
        print("Reading", from_page.spelling)
        for key in ("chosen", "full_read"):
            print(key, answer.followers[key] or "(End)")
    if trace:
        page = Articles("train").ids[answer.page]
        print(
            "Witness", f"https://en.wikipedia.org/?curid={page}", "row", from_page.row
        )
        print("Most frequent reading", answer.choices["common"])
        print(
            "Distinct earlier words in common",
            *sorted(terms(q) & terms(from_page.prompt)),
        )
        print(
            "Shared signed positions",
            *sorted(set(local(q)) & set(local(from_page.prompt))),
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("text")
    cli.add_argument("--trace", action="store_true")
    args = cli.parse_args()
    try:
        reply(args.text, trace=args.trace)
    except ValueError as exc:
        cli.error(str(exc))
