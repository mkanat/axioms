"""Read external references for scoring. The training commands never import this."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA, LINKS
from ai.training.alternates.heldout import disjoint, repeats
from ai.training.alternates.terms import registry
from ai.training.corpus.links.lookup import Paragraphs, References

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator


class Mention(NamedTuple):
    """A visible spelling and its editorial destination at one held-out location."""

    unit: int
    target: int
    page: int
    row: int
    start: int
    stop: int


def collect(split: str) -> Iterator[Mention]:
    """Store exact title resolutions as positive IDs and other keys as negatives."""
    units = {t.text: i for i, t in enumerate(registry())}
    targets: dict[int, int] = {}
    with (
        Paragraphs(split) as text,
        References(split) as labels,
        (LINKS / f"{split}.ids").open(encoding="ascii") as ids,
    ):
        if len(text) != labels.rows:
            raise ValueError("Inconsistent held-out paragraphs and references")
        for r, page in zip(range(len(text)), ids, strict=True):
            links = labels.links(r)
            if not links:
                continue
            words = text.text(r).split()
            for link in links:
                if link.row != r or not 0 <= link.start < link.stop <= len(words):
                    raise ValueError("Malformed held-out span")
                if link.stop - link.start > 3:
                    continue
                u = units.get(" ".join(words[link.start : link.stop]))
                if u is None:
                    continue
                k = link.target
                if k not in targets:
                    t = labels.target(k)
                    if t.key != k:
                        raise ValueError("Mismatched target")
                    targets[k] = t.page if t.page is not None else -k
                yield Mention(u, targets[k], int(page), r, link.start, link.stop)


def run(split: str) -> None:
    """Keep the evaluation key outside all training tables."""
    disjoint(split)
    total = known = 0
    units = set()
    with (DATA / f"{split}.links").open("w", encoding="ascii") as out:
        for link in collect(split):
            print(*link, file=out)
            units.add(link.unit)
            total += 1
            known += link.target > 0
    print(split, total, "mentions", known, "resolved", len(units), "spellings")


def mentions(split: str) -> Iterator[Mention]:
    """Replay only scored occurrences."""
    with (DATA / f"{split}.links").open(encoding="ascii") as data:
        for line in data:
            yield Mention(*map(int, line.split()))


class Identity(NamedTuple):
    """A destination and the set of pages that linked to it."""

    target: int
    pages: set[int]

    def separate(self, other: Identity) -> bool:
        """Allow only comparisons that have distinct source pages."""
        return len(self.pages) > 1 or len(other.pages) > 1 or self.pages != other.pages


def unanimous(
    records: Iterable[Mention], excluded: set[int] | None = None
) -> dict[int, Identity]:
    """Require every observed link for a spelling to resolve to the same page."""
    out: dict[int, Identity] = {}
    conflicts = set()
    for u, target, page, row, *_ in records:
        if target < 1 or (u in out and out[u].target != target):
            conflicts.add(u)
        else:
            identity = out.setdefault(u, Identity(target, set()))
            if not excluded or row not in excluded:
                identity.pages.add(page)
    return {u: v for u, v in out.items() if u not in conflicts and v.pages}


def confirmed(split: str) -> dict[int, Identity]:
    """Discard repeated witness paragraphs while preserving every conflict."""
    return unanimous(mentions(split), repeats(split))


def independent(split: str) -> Iterator[Mention]:
    """Supply only nonrepeated witness paragraphs."""
    skip = repeats(split)
    yield from (r for r in mentions(split) if r.row not in skip)


def targets(labels: dict[int, Identity]) -> dict[int, list[int]]:
    """Group independent spellings by editorial destination for evaluation."""
    by_target: dict[int, list[int]] = defaultdict(list)
    for u, ref in labels.items():
        by_target[ref.target].append(u)
    return by_target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
