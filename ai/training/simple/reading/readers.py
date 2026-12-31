"""Issue opaque reading requests and collect verified replies without labels."""

from __future__ import annotations

import argparse
import hashlib
import json
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.corpus import DATA, HERE, rank
from ai.training.simple.reading.packets import VIEWS, parse
from ai.training.simple.reading.record import save, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

REQUESTS = DATA / "requests"
RATINGS = HERE / "ratings"


class Request(NamedTuple):
    """Expose only one rubric and one anonymous packet to a fresh reader."""

    part: str
    view: str
    index: int

    @property
    def key(self) -> str:
        """Stable name for a fresh agent task with no split or reader size."""
        return rank("reading", self.part, self.view, self.index)[:12]

    @property
    def public(self) -> Path:
        """Directory of responses after the complete reading."""
        return RATINGS / self.part / self.view

    @property
    def rubric(self) -> Path:
        """One rubric per task, independent of split and masking condition."""
        name = {"visible": "relation", "hidden": "relation", "balanced": "number"}
        return HERE / f"{name.get(self.view, self.view)}.md"

    @property
    def text(self) -> str:
        """The already blinded local packet, checked against its published digest."""
        path = DATA / self.part / self.view / f"p{self.index:02}.jsonl"
        content = path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        checksums = (self.public / "packets.sha256").read_text(encoding="utf-8")
        if checksums.splitlines()[self.index] != f"{digest}  {path.name}":
            raise ValueError(f"Packet changed {self.key}")
        return content.decode("utf-8")

    def issue(self, *, verify: bool) -> None:
        """Make the supplied files the only text an agent needs to open."""
        root = REQUESTS / self.key
        instructions = self.rubric.read_text(encoding="utf-8")
        save(root / "instructions.md", instructions, verify=verify)
        save(root / "cases.jsonl", self.text, verify=verify)

    def collect(self) -> str:
        """Keep the exact submitted bytes after code, order and ticket checks."""
        self.issue(verify=True)
        response = REQUESTS / self.key / "judgments.tsv"
        tickets = [json.loads(line)["ticket"] for line in self.text.split("\n") if line]
        parse(response, self.view, tickets)
        content = response.read_text(encoding="utf-8")
        if (
            content and not content.endswith("\n")
        ) or response.read_bytes() != content.encode():
            raise ValueError(f"Check line endings {self.key}")
        save(self.public / f"r{self.index:02}.tsv", content)
        return hashlib.sha256(content.encode()).hexdigest()


def requests(part: str, views: list[str]) -> Iterator[Request]:
    """Check for task identifier reuse across views and both held-out partitions."""
    keys = {
        Request(p, v, i).key
        for p in ("test", "reserve")
        for v, policy in VIEWS.items()
        for i in range(policy.readers)
    }
    if len(keys) != 2 * sum(policy.readers for policy in VIEWS.values()):
        raise ValueError("Two readers have the same name")
    for view in views:
        for i in range(VIEWS[view].readers):
            yield Request(part, view, i)


def process(part: str, views: list[str], *, collect: bool) -> None:
    """Use one distinct agent task per opaque ID and never reuse its history."""
    records: dict[str, list[Iterable[object]]] = {}
    for q in requests(part, views):
        if collect:
            records.setdefault(q.view, []).append((f"{q.index:02}", q.key, q.collect()))
        else:
            q.issue(verify=False)
            print(q.key)
    for name, items in records.items():
        save(RATINGS / part / name / "readers.tsv", tsv("reader task digest", items))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("test", "reserve"))
    parser.add_argument("views", nargs="+", choices=tuple(VIEWS))
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    process(args.part, args.views, collect=args.collect)
