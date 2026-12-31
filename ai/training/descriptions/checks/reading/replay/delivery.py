"""Audit the packets against the enrolled pages, without producing tickets."""

from __future__ import annotations

import json
from collections import defaultdict
from math import ceil
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.reading.replay.records import Card, manifest
from ai.training.descriptions.checks.reading.replay.sample import digest, require

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.checks.reading.replay.records import Display
    from ai.training.descriptions.checks.reading.replay.sample import Sample


def _roles(sample: Sample) -> dict[Display, str]:
    aliases: dict[Display, list[str]] = defaultdict(list)
    for i, page in sample.items():
        for role, (status, value) in page.answers.items():
            if value:
                aliases[(i, value)].append(f"{role}.{status}")
    return {key: ",".join(sorted(names)) for key, names in aliases.items()}


def _balance(
    split: str,
    sample: Sample,
    readers: int,
    covered: dict[Display, set[int]],
) -> None:
    """Require that each allocation used the two then-lightest eligible readers."""
    loads = [(0, 0)] * readers
    for i in sorted(
        sample, key=lambda k: digest("visit", split, sample[k].source.page)
    ):
        source = sample[i].source
        page = source.page
        free = set(range(readers))
        texts = {s for _, s in sample[i].answers.values() if s}
        for text in sorted(texts, key=lambda s: digest("mix", split, page, s)):
            actual = covered[(i, text)]
            require(len(actual) == 2, f"Expected two different readers on article {i}")
            for _ in range(2):
                j = min(
                    free, key=lambda r: (loads[r], digest("reader", split, page, r))
                )
                require(j in actual, f"Wrong assignment on article {i}")
                free.remove(j)
                n, size = loads[j]
                loads[j] = n + 1, size + len(source.prompt) + len(text)


def _packet(
    path: Path,
    split: str,
    reader: int,
    sample: Sample,
    from_prompt: dict[str, int],
) -> Iterator[Card]:
    lines = path.read_bytes().splitlines(keepends=True)
    require(0 < len(lines) <= 56, f"Unexpected packet size at {path.name}")
    seen: set[int] = set()
    previous = ""
    for raw in lines:
        ticket, prompt, proposal = json.loads(raw)
        require(
            raw == (json.dumps([ticket, prompt, proposal]) + "\n").encode(),
            f"Invalid card at {path.name}",
        )
        require(prompt in from_prompt, f"Unexpected prompt at {path.name}")
        i = from_prompt[prompt]
        require(i not in seen, f"Repeated article at {path.name}")
        seen.add(i)
        key = digest("ticket", split, sample[i].source.page, reader, proposal)[:12]
        require(ticket == key, f"Wrong ticket at {path.name}")
        order = digest("display", split, ticket)
        require(order > previous, f"Display order at {path.name}")
        previous = order
        yield Card(reader, ticket, (i, proposal))


def verify_delivery(
    work: Path,
    split: str,
    sample: Sample,
    tags: dict[int, str],
    pools: bytes,
) -> list[Card]:
    """Account for every delivered line, its sealed key and its exact alias list."""
    aliases = _roles(sample)
    widths = {
        i: len({s for _, s in c.answers.values() if s}) for i, c in sample.items()
    }
    readers = max(2 * max(widths.values(), default=0), ceil(len(aliases) / 28))
    names = manifest(work, readers, "pools.tsv")
    require((work / "pools.tsv").read_bytes() == pools, "Different sample counts")
    private = ["ticket\treader\tordinal\tpage\tcohort\texchange_page\ttags\troles\n"]
    from_prompt = {c.source.prompt: i for i, c in sample.items()}
    delivered: dict[Display, set[int]] = defaultdict(set)
    cards: list[Card] = []
    for j, name in enumerate(names):
        for card in _packet(work / name, split, j, sample, from_prompt):
            require(card.display in aliases, f"Unknown candidate at {name}")
            i = card.display[0]
            page = sample[i]
            private.append(
                f"{card.ticket}\t{j}\t{i}\t{page.source.page}\t{page.cohort}\t{page.swap}\t{tags[i]}\t{aliases[card.display]}\n"
            )
            delivered[card.display].add(j)
            cards.append(card)
    require(len({c.ticket for c in cards}) == len(cards), "Ticket reused")
    require(delivered.keys() == aliases.keys(), "Incomplete display coverage")
    require(
        (work / "private.tsv").read_bytes() == "".join(private).encode(),
        "Key differs from packet contents",
    )
    _balance(split, sample, readers, delivered)
    return cards
