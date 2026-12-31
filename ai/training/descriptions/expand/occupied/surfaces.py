"""Ask for one statement from each of two equivalent descriptions in separate requests."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.expand import cards, inputs, panel, seat
from ai.training.descriptions.expand.occupied import articles, learn

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

BASE = learn.ROOT / "fresh"
SLOTS = 6
PARTS = 2


class Contrast(NamedTuple):
    """Keep form, name and paired descriptions for scoring only."""

    group: str
    compact: inputs.Request
    expanded: inputs.Request


def prompts() -> Iterator[Contrast]:
    """Check exact shared endings before proposing any text."""
    names = set()
    for file in ("names", "predicates"):
        data = (inputs.HERE / "prompts" / f"{file}.tsv").read_text(encoding="utf-8")
        if len(data.splitlines()) != 30:
            raise ValueError("Incomplete input")
        for line in data.splitlines():
            key, title, a, b, group = line.split("\t")
            name = tuple(tokenize(title).casefold().split())
            brief = tuple(tokenize(a).casefold().split())
            longer = tuple(tokenize(b).casefold().split())
            if (
                not name
                or not brief
                or not len(brief) < len(longer)
                or longer[-len(brief) :] != brief
                or name in names
            ):
                raise ValueError("Unmatched contrast " + key)
            names.add(name)
            yield Contrast(
                group,
                inputs.Request(key + "a", brief, name),
                inputs.Request(key + "b", longer, name),
            )


def original() -> None:
    """Repeat the unchanged writing decision from the first study."""
    index = inputs.index()
    records = sorted(
        (r for pair in prompts() for r in pair[1:]), key=lambda r: panel.digest(r.key)
    )
    inputs.save(index / "words", records, BASE)
    words = cards.vocabulary(index, BASE)
    widths = {len(r.opening) for r in records}
    tables = seat.train(inputs.WORK, words, "width_modal", widths, mask=False)
    seat.issue(tables, words, BASE, "width_modal")


def candidates() -> Iterator[panel.Candidate]:
    """Propose each form from its visible contents without access to its counterpart."""
    records = sorted(
        (r for pair in prompts() for r in pair[1:]), key=lambda r: panel.digest(r.key)
    )
    with (BASE / "width_modal" / "support.tsv").open(encoding="ascii") as stream:
        for (q, offers), info in zip(
            articles.apply(records, BASE),
            csv.DictReader(stream, delimiter="\t"),
            strict=True,
        ):
            if q.key != info["page"]:
                raise ValueError("Mismatched proposals")
            for name in learn.METHODS:
                reply = offers[name]
                yield panel.Candidate(
                    q, name, q.opening + reply.tokens, int(info["both"]), reply.status
                )
    yield from panel.controls()


def packet_names() -> Iterator[str]:
    """Use a new set of readers for the second challenge."""
    for i in range(SLOTS * PARTS):
        yield f"{i + 1:02d}"


def distribute(data: list[panel.Candidate]) -> dict[str, dict[str, str]]:
    """Never give one reader two versions of the same title."""
    entries: dict[str, str] = {}
    titles: dict[inputs.Words, set[str]] = defaultdict(set)
    for row in data:
        key = row.code()
        if entries.setdefault(key, row.face()) != row.face():
            raise ValueError("Display identity collision")
        titles[row.request.opening].add(key)
    packets: dict[str, dict[str, str]] = {n: {} for n in packet_names()}
    for group in range(PARTS):
        agents = list(packets)[group * SLOTS : (group + 1) * SLOTS]
        for title in sorted(titles, key=lambda q: panel.digest(f"next/{group}/{q}")):
            order = sorted(
                agents,
                key=lambda n: (len(packets[n]), panel.digest(f"supply/{n}/{title}")),
            )
            cards_ = sorted(
                titles[title], key=lambda k: panel.digest(f"item/{group}/{k}")
            )
            for agent, key in zip(order[: len(cards_)], cards_, strict=True):
                packets[agent][key] = entries[key]
    return {
        n: dict(
            sorted(card.items(), key=lambda item: panel.digest(f"order/{n}/{item[0]}"))
        )
        for n, card in packets.items()
    }


def write(folder: Path, data: list[panel.Candidate]) -> None:
    """Prepare only the packets and their separate verification keys."""
    decks = distribute(data)
    path = folder / "packets"
    path.mkdir(exist_ok=True)
    (folder / "responses").mkdir(exist_ok=True)
    (folder / "assignment.tsv").write_text(panel.keyfile(data), encoding="utf-8")
    for n, deck in decks.items():
        (path / f"{n}.tsv").write_text(panel.show(deck), encoding="utf-8")
    print("packets", len(decks), "readings", sum(map(len, decks.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("validate", "issue"))
    args = parser.parse_args()
    print(sum(1 for _ in prompts()), "pairs")
    if args.task == "issue":
        original()
        write(BASE, list(candidates()))
