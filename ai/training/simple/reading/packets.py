"""Keep anonymous reading assignments reproducible and separate from writer labels."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.corpus import DATA, HERE, rank
from ai.training.simple.reading.record import save, tsv

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.reading.corpus import Key

type Display = tuple[str, ...]
type Answer = tuple[str, ...]
type Ratings = tuple[Answer, Answer]
type Assessments = dict[str, Ratings | None]


class Rubric(NamedTuple):
    """Define displayed fields, accepted answers and number of independent readers."""

    columns: tuple[str, ...]
    axes: tuple[str, ...]
    codes: tuple[str, ...]
    readers: int

    def validate(self, answer: Answer) -> None:
        """Reject malformed or inconsistent responses before decoding choices."""
        if len(answer) != len(self.codes) or any(
            len(v) != 1 or v not in choices
            for v, choices in zip(answer, self.codes, strict=True)
        ):
            raise ValueError(("Invalid response", answer))
        if "identity" in self.axes and answer[0] == "S" and answer[1] != "K":
            raise ValueError(("Identity requires same kind", answer))
        if "ease" in self.axes and (answer[0] == "0") != (answer[3] == "U"):
            raise ValueError(("Compare shared wording only", answer))


RELATION = Rubric(
    ("first", "second"), ("identity", "relationship"), ("SDU", "KTNU"), 12
)
NUMBERS = Rubric(("source", "claim"), ("evidence",), ("SCU",), 12)
VIEWS = {
    "hidden": RELATION,
    "visible": RELATION,
    "number": NUMBERS,
    "balanced": NUMBERS,
    "flow": Rubric(
        ("opening", "continuation", "stop"),
        ("flow", "plausibility"),
        ("012", "PXU"),
        24,
    ),
    "grounding": Rubric(
        ("source", "opening", "continuation", "stop"),
        ("grounded", "unsupported", "conflict", "ease"),
        ("01", "01", "01", "ESHU"),
        128,
    ),
}


class Trial(NamedTuple):
    """Keep method labels in the local assignment table, never the reader packet."""

    who: Key
    group: str
    alternatives: dict[str, Display | None]

    def distinct(self) -> dict[Display, list[str]]:
        """Assign a shared pair of readings to methods that gave identical words."""
        out: dict[Display, list[str]] = {}
        for name, shown in self.alternatives.items():
            if shown is not None:
                out.setdefault(shown, []).append(name)
        return out


class Assignment(NamedTuple):
    """One display and response identified by an opaque ticket."""

    ticket: str
    who: Key
    methods: tuple[str, ...]
    display: Display

    also: tuple[tuple[Key, tuple[str, ...]], ...] = ()

    def articles(self) -> tuple[tuple[Key, tuple[str, ...]], ...]:
        """Apply the same pair of opinions to an identical flow display."""
        return ((self.who, self.methods), *self.also)

    def encode(self, rubric: Rubric) -> str:
        """Serialize only the visible information, with no row numbers."""
        obj = {
            "ticket": self.ticket,
            **dict(zip(rubric.columns, self.display, strict=True)),
        }
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"


class Judgment(NamedTuple):
    """Return paired ratings in writer order after all files pass validation."""

    trial: Trial
    by_method: Assessments


type Packets = list[list[Assignment]]


class Option(NamedTuple):
    """Index the alternatives within an article before grouping visible replies."""

    who: Key
    methods: tuple[str, ...]
    display: Display
    index: int


def combine(view: str, trials: list[Trial]) -> list[list[Option]]:
    """Give repeated displays precedence and break ties by the original shuffle."""
    ordered = sorted(trials, key=lambda q: rank("sample", view, q.who.code()))
    groups: dict[tuple[int, Display], list[Option]] = {}
    for i, q in enumerate(ordered):
        owner = q.who.code()
        variants = sorted(
            q.distinct().items(),
            key=lambda v, o=owner: rank("option", view, o, *v[1]),
        )
        for j, (shown, methods) in enumerate(variants):
            key = (0 if view == "flow" else i, shown)
            groups.setdefault(key, []).append(Option(q.who, tuple(methods), shown, j))
    if view == "grounding":
        copies = Counter(bundle[0].display[1:] for bundle in groups.values())
        return sorted(groups.values(), key=lambda b: -copies[b[0].display[1:]])
    return sorted(groups.values(), key=len, reverse=True)


def assign(view: str, trials: list[Trial]) -> Packets:
    """Balance packet sizes without giving a reader two options for the same article."""
    n = VIEWS[view].readers
    packets: Packets = [[] for _ in range(n)]
    if len({q.who for q in trials}) != len(trials):
        raise ValueError("Repeated article")
    tickets: set[str] = set()
    seen: list[set[Key]] = [set() for _ in packets]
    excerpts: list[set[Display]] = [set() for _ in packets]
    for group in combine(view, trials):
        q = group[0]
        owner = q.who.code()
        covered = {a.who for a in group}
        others = tuple((a.who, a.methods) for a in group[1:])
        readers = sorted(
            (
                r
                for r in range(n)
                if seen[r].isdisjoint(covered) and q.display[1:] not in excerpts[r]
            ),
            key=lambda r, o=owner: (len(packets[r]), rank("reader", view, o, r)),
        )
        if len(readers) < 2:
            raise ValueError("Insufficient readers to keep an article's versions apart")
        for m, r in enumerate(readers[:2]):
            tag = rank("ticket", view, owner, q.index, m)[:12]
            if tag in tickets:
                raise ValueError("Duplicate ticket")
            tickets.add(tag)
            packets[r].append(Assignment(tag, q.who, q.methods, q.display, others))
            seen[r].update(covered)
            if view == "grounding":
                excerpts[r].add(q.display[1:])
    for packet in packets:
        packet.sort(key=lambda a: rank("order", view, a.ticket))
        ids = [who for item in packet for who, _ in item.articles()]
        if len(set(ids)) != len(ids):
            raise ValueError("Unblinded assignment")
    return packets


def output(
    part: str,
    view: str,
    trials: list[Trial],
    *,
    verify: bool = False,
    pilot: bool = False,
) -> Packets:
    """Build packets or check the same hidden inputs against their public digests."""
    if pilot and (verify or part not in {"dev", "calibrate"}):
        raise ValueError("Pilot packets are for development only")
    folder = DATA / ("provisional" if pilot else "") / part / view
    rubric = VIEWS[view]
    packets = assign(view, trials)
    manifest = []
    for i, items in enumerate(packets):
        data = "".join(x.encode(rubric) for x in items).encode()
        filename = f"p{i:02}.jsonl"
        manifest.append(f"{hashlib.sha256(data).hexdigest()}  {filename}\n")
        if not verify:
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / filename
            if path.exists() and data != path.read_bytes():
                raise ValueError(f"Packet already has other contents {path}")
            path.write_bytes(data)
    key = tsv(
        "reader ticket article methods",
        (
            (f"{i:02}", item.ticket, who.code(), ",".join(labels))
            for i, batch in enumerate(packets)
            for item in batch
            for who, labels in item.articles()
        ),
    )
    target = HERE / "ratings" / part / view / "packets.sha256"
    if not verify:
        save(folder / "assignment.tsv", key)
    if part in {"test", "reserve"}:
        checksum = hashlib.sha256(key.encode()).hexdigest()
        save(
            target.with_name("assignment.sha256"),
            f"{checksum}  assignment.tsv\n",
            verify=verify,
        )
    if verify:
        if target.read_text(encoding="utf-8") != "".join(manifest):
            raise ValueError("Packet digests changed")
    else:
        if part in {"test", "reserve"}:
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.read_text(encoding="utf-8") != "".join(
                manifest
            ):
                raise ValueError(f"Changed existing manifest {target}")
            target.write_text("".join(manifest), encoding="utf-8")
        (folder / "packets.sha256").write_text("".join(manifest), encoding="utf-8")
    return packets


def parse(path: Path, view: str, tickets: list[str]) -> dict[str, Answer]:
    """Check every ticket exactly once and ensure all ratings use the printed codes."""
    ratings: dict[str, Answer] = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            ticket, *fields = line.removesuffix("\n").split("\t")
            if ticket in ratings:
                raise ValueError(f"Duplicate ticket {ticket} in {path}")
            answer = tuple(fields)
            try:
                VIEWS[view].validate(answer)
            except ValueError as e:
                raise ValueError(f"Bad rating at ticket {ticket} in {path}") from e
            ratings[ticket] = answer
    if list(ratings) != tickets:
        missing = set(tickets) - ratings.keys()
        extra = ratings.keys() - set(tickets)
        raise ValueError(
            f"Check packet order or tickets in {path} missing {missing}, extra {extra}"
        )
    return ratings


def decode(
    trials: list[Trial], packets: Packets, replies: list[dict[str, Answer]]
) -> list[Judgment]:
    """Verify independence and recover both ratings for each distinct option."""
    answers: dict[tuple[Key, Display], dict[int, Answer]] = {}
    expected = {q.who: q.distinct() for q in trials}
    all_tickets: set[str] = set()
    for r, (packet, ratings) in enumerate(zip(packets, replies, strict=True)):
        if {a.ticket for a in packet} != ratings.keys():
            raise ValueError("Wrong set of ratings")
        seen: set[Key] = set()
        for a in packet:
            if a.ticket in all_tickets:
                raise ValueError("Shared ticket")
            all_tickets.add(a.ticket)
            for who, labels in a.articles():
                if who in seen:
                    raise ValueError("Repeated article")
                seen.add(who)
                if expected[who][a.display] != list(labels):
                    raise ValueError("Alternative assignment changed")
                answers.setdefault((who, a.display), {})[r] = ratings[a.ticket]
    return [Judgment(t, pair(t, answers)) for t in trials]


def pair(
    t: Trial, results: dict[tuple[Key, Display], dict[int, Answer]]
) -> Assessments:
    """Treat a pass separately from an answer that decided to stop."""
    methods: Assessments = {}
    for label, content in t.alternatives.items():
        if content is None:
            methods[label] = None
            continue
        ab = results[(t.who, content)]
        if len(ab) != 2:
            raise ValueError("Need exactly two distinct readers")
        a, b = ab.values()
        methods[label] = (a, b)
    return methods


def availability(trials: list[Trial], packets: Packets) -> None:
    """Show coverage before judgments without using author agreement in selection."""
    print("Groups", dict(Counter(t.group for t in trials)))
    print("Packet sizes", *(len(p) for p in packets))
    print("Article options", sum(len(t.distinct()) for t in trials))
    print("Graded displays", sum(len(batch) for batch in packets) // 2)
