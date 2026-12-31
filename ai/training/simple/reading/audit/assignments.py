"""Recover anonymous tickets, reader allocation and legal rating tuples."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.audit.inputs import draw, lines

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.reading.audit.inputs import Display, Item

FIELDS = {
    "visible": ("first", "second"),
    "hidden": ("first", "second"),
    "flow": ("opening", "continuation", "stop"),
    "grounding": ("source", "opening", "continuation", "stop"),
    "number": ("source", "claim"),
    "balanced": ("source", "claim"),
}
RELATION = {("S", "K"), *product("DU", "KTNU")}
NUMBER = {("S",), ("C",), ("U",)}
RATINGS = {
    "visible": RELATION,
    "hidden": RELATION,
    "number": NUMBER,
    "balanced": NUMBER,
    "flow": set(product("012", "PXU")),
    "grounding": {*product("0", "01", "01", "U"), *product("1", "01", "01", "ESH")},
}


class Owner(NamedTuple):
    """A display can represent several writers or cover several articles."""

    address: str
    methods: tuple[str, ...]
    index: int


class Row(NamedTuple):
    """The minimal public data and the locally held linkage."""

    ticket: str
    text: Display
    owners: tuple[Owner, ...]

    def encode(self, view: str) -> str:
        """Serialize the public columns in the prescribed order."""
        payload = dict(
            zip(("ticket", *FIELDS[view]), (self.ticket, *self.text), strict=True)
        )
        return json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n"


type Packets = list[list[Row]]
type Bundle = tuple[Display, list[Owner]]


def bundles(view: str, items: list[Item], *, original: bool) -> list[Bundle]:
    """Group identical texts and prioritize frequent replies for grounding."""
    if len(items) != len({item.address for item in items}):
        raise ValueError("Article occurs twice")
    groups: dict[tuple[str, Display], list[Owner]] = defaultdict(list)
    for item in sorted(items, key=lambda item: draw("sample", view, item.address)):
        options = {x for x in item.options.values() if x is not None}
        variants = []
        for text in options:
            methods = tuple(m for m, value in item.options.items() if value == text)
            variants.append(
                (draw("option", view, item.address, *methods), methods, text)
            )
        for index, (_, methods, text) in enumerate(sorted(variants)):
            separate = "" if view == "flow" and not original else item.address
            groups[(separate, text)].append(Owner(item.address, methods, index))
    order = [(text, owners) for (_, text), owners in groups.items()]
    if view == "grounding" and not original:
        frequency = Counter(text[1:] for text, _ in order)
        return sorted(order, key=lambda group: -frequency[group[0][1:]])
    return sorted(order, key=lambda group: -len(group[1]))


def allocate(view: str, items: list[Item], *, original: bool = False) -> Packets:
    """Choose readers with no shared article or repeated grounding reply."""
    grounding = view == "grounding" and not original
    sizes = {"flow": 24, "grounding": 128 if grounding else 24}
    readers = range(sizes.get(view, 12))
    packets: Packets = [[] for _ in readers]
    used: dict[str, set[int]] = defaultdict(set)
    copies: dict[Display, set[int]] = defaultdict(set)
    for text, owners in bundles(view, items, original=original):
        first = owners[0]
        excluded = {reader for owner in owners for reader in used[owner.address]}
        if grounding:
            excluded.update(copies[text[1:]])
        order = sorted(
            (len(packets[r]), draw("reader", view, first.address, r), r)
            for r in readers
            if r not in excluded
        )
        if len(order) < 2:
            raise ValueError("Fewer than two independent readers")
        for i, (_, _, reader) in enumerate(order[:2]):
            ticket = draw("ticket", view, first.address, first.index, i)[:6].hex()
            packets[reader].append(Row(ticket, text, tuple(owners)))
            if grounding:
                copies[text[1:]].add(reader)
            for owner in owners:
                used[owner.address].add(reader)
    return [
        sorted(packet, key=lambda row: draw("order", view, row.ticket))
        for packet in packets
    ]


def coverage(items: list[Item], packets: Packets) -> None:
    """Require exactly two ratings per answer from disjoint readers on an article."""
    expected = {
        (x.address, k): opt
        for x in items
        for k, opt in x.options.items()
        if opt is not None
    }
    received: dict[tuple[str, str], set[int]] = defaultdict(set)
    tickets: set[str] = set()
    for i, packet in enumerate(packets):
        seen: set[str] = set()
        for row in packet:
            if row.ticket in tickets or not row.owners:
                raise ValueError("Repeated or unassigned ticket")
            tickets.add(row.ticket)
            for owner in row.owners:
                if (
                    owner.address in seen
                    or not owner.methods
                    or len(set(owner.methods)) != len(owner.methods)
                ):
                    raise ValueError("Repeated article or invalid owner")
                seen.add(owner.address)
                for method in owner.methods:
                    key = owner.address, method
                    if expected.get(key) != row.text:
                        raise ValueError("Wrong writer or article")
                    received[key].add(i)
    if received.keys() != expected.keys() or any(
        len(rs) != 2 for rs in received.values()
    ):
        raise ValueError("Incomplete coverage")
    for item in items:
        assigned = {
            (opt, frozenset(received[(item.address, k)]))
            for k, opt in item.options.items()
            if opt is not None
        }
        if len(assigned) != len({d for d in item.options.values() if d is not None}):
            raise ValueError("Identical methods got different readers")


def inspect(
    view: str, packets: Packets, folder: Path, *, original: bool = False
) -> bytes:
    """Require a byte-for-byte match for every anonymous packet and digest."""
    filenames = {f"p{i:02}.jsonl" for i in range(len(packets))}
    if filenames != {path.name for path in folder.glob("*.jsonl")}:
        raise ValueError(f"Packet inventory differs in {folder}")
    manifest = bytearray()
    frequencies: Counter[Display] = Counter()
    repeats = 0
    largest = 0
    for n, packet in enumerate(packets):
        filename = f"p{n:02}.jsonl"
        encoded = "".join(row.encode(view) for row in packet).encode()
        if encoded != (folder / filename).read_bytes():
            raise ValueError(f"Packet changed {folder / filename}")
        manifest.extend(f"{sha256(encoded).hexdigest()}  {filename}\n".encode())
        counts = Counter(
            row.text[1:] if view == "grounding" else row.text for row in packet
        )
        largest = max(largest, max(counts.values(), default=0))
        repeats += len(counts) < len(packet)
        frequencies.update(counts)
    if manifest != (folder / "packets.sha256").read_bytes():
        raise ValueError(f"Wrong packet checksums in {folder}")
    if repeats and not original and view in {"flow", "grounding"}:
        raise ValueError("Repeated reply in one packet")
    print(
        folder.name,
        "packets",
        len(packets),
        "tickets",
        frequencies.total(),
        "distinct replies" if view == "grounding" else "texts",
        len(frequencies),
        "packets containing repeats",
        repeats,
        "largest multiplicity",
        largest,
    )
    return bytes(manifest)


def assignment(folder: Path, packets: Packets) -> bytes:
    """Compare the entire private assignment table and return its public checksum."""
    records = ["reader\tticket\tarticle\tmethods\n"]
    for i, packet in enumerate(packets):
        for row in packet:
            for owner in row.owners:
                records.append(
                    f"{i:02}\t{row.ticket}\t{owner.address}\t{','.join(owner.methods)}\n"
                )
    data = "".join(records).encode()
    if (folder / "assignment.tsv").read_bytes() != data:
        raise ValueError(f"Wrong private assignment table in {folder}")
    return f"{sha256(data).hexdigest()}  assignment.tsv\n".encode()


def validate(view: str, rows: list[str], order: list[str]) -> None:
    """Enforce the rubric, exact ticket order and one line per assigned display."""
    if len(set(order)) != len(order):
        raise ValueError("Repeated ticket")
    for line, expected in zip(rows, order, strict=True):
        ticket, *fields = line.split("\t")
        if ticket != expected or tuple(fields) not in RATINGS[view]:
            raise ValueError(f"Invalid or out-of-order response at {expected}")


def responses(folder: Path, view: str, packets: Packets) -> None:
    """Require a distinct, complete response file per packet."""
    names = {f"r{n:02}.tsv" for n in range(len(packets))}
    if names != {filename.name for filename in folder.glob("r*.tsv")} - {"readers.tsv"}:
        raise ValueError(f"Response inventory differs in {folder}")
    seen: set[tuple[int, int]] = set()
    for i, packet in enumerate(packets):
        path = folder / f"r{i:02}.tsv"
        stat = path.stat()
        file_id = stat.st_dev, stat.st_ino
        if file_id in seen:
            raise ValueError("Reused response file")
        seen.add(file_id)
        validate(view, list(lines(path)), [q.ticket for q in packet])


def requests(folder: Path, base: Path, packets: Packets) -> None:
    """Match submitted bytes, task identifiers, anonymous inputs and collected digests."""
    view, part = folder.name, folder.parent.name
    rubric = {"visible": "relation", "hidden": "relation", "balanced": "number"}.get(
        view, view
    )
    instructions = (folder.parents[2] / f"{rubric}.md").read_bytes()
    records = ["reader\ttask\tdigest\n"]
    for i, packet in enumerate(packets):
        task = draw("reading", part, view, i)[:6].hex()
        files = {
            "instructions.md": instructions,
            "cases.jsonl": "".join(row.encode(view) for row in packet).encode(),
            "judgments.tsv": (folder / f"r{i:02}.tsv").read_bytes(),
        }
        if {p.name for p in (base / task).iterdir()} != files.keys():
            raise ValueError(f"Unexpected request files for {task}")
        for name, content in files.items():
            if (base / task / name).read_bytes() != content:
                raise ValueError(f"Wrong {name} for task {task}")
        records.append(
            f"{i:02}\t{task}\t{sha256(files['judgments.tsv']).hexdigest()}\n"
        )
    if (folder / "readers.tsv").read_bytes() != "".join(records).encode():
        raise ValueError(f"Wrong reader ledger in {folder}")
