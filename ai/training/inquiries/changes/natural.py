"""Make paired edits from visible positions only. No reference or answer access."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import Prompt, fold, requests, training

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.inquiries.data import Words


FAMILIES = ("names", "anchor", "move")
LIMIT = 2450
MARKS = frozenset(".!?")


def digest(text: str) -> str:
    """Order and sample by supplied text alone."""
    return hashlib.sha256(text.encode()).hexdigest()


def address(q: Prompt) -> str:
    """Give exactly the same address to repeated prompts."""
    return digest(json.dumps(q, ensure_ascii=False, separators=(",", ":")))


def vocabulary() -> set[str]:
    """Exclude every training spelling from invented names."""
    known: set[str] = set()
    for example in training():
        for sequence in (*example.prompt, example.answer):
            known.update(map(str.casefold, sequence))
    return known


def fresh(seed: str, known: set[str], exclude: Words) -> Iterator[str]:
    """Draw distinct capitalized spellings, each absent after case folding."""
    vowels = "aeiou"
    consonants = "bcdfghklmnprstvz"
    avoid = set(fold(exclude))
    i = 0
    while True:
        raw = hashlib.sha256(f"question-names,{seed},{i}".encode()).digest()
        i += 1
        name = "".join(
            (consonants if j % 2 == 0 else vowels)[n % (16 if j % 2 == 0 else 5)]
            for j, n in enumerate(raw[:7])
        )
        if name not in known and name not in avoid:
            avoid.add(name)
            yield name.capitalize()


class Span(NamedTuple):
    """A half-open interval in an original row."""

    start: int
    stop: int

    def text(self, row: Words) -> Words:
        """Read the complete interval."""
        return row[self.start : self.stop]

    def width(self) -> int:
        """Count positions in this interval."""
        return self.stop - self.start

    def touches(self, other: Span) -> bool:
        """Return whether two intervals share at least one symbol."""
        return self.start < other.stop and other.start < self.stop

    def contains(self, other: Span) -> bool:
        """Require complete containment."""
        return self.start <= other.start and other.stop <= self.stop


def intervals(row: Words) -> Iterator[Span]:
    """Cut after any terminal mark, allowing an unmarked final piece."""
    start = 0
    for i, t in enumerate(row, 1):
        if t in MARKS:
            yield Span(start, i)
            start = i
    if start < len(row):
        yield Span(start, len(row))


def names(row: Words) -> Iterator[Span]:
    """Keep internal maximal runs whose words each occur only once."""
    counts = Counter(fold(row))
    start = 0
    for i, w in enumerate((*row, "")):
        if len(w) > 1 and w.isalpha() and w[0].isupper():
            continue
        if (
            1 <= i - start <= 3
            and start > 0
            and row[start - 1] not in MARKS
            and all(counts[t.casefold()] == 1 for t in row[start:i])
        ):
            yield Span(start, i)
        start = i + 1


def occupants(q: Prompt) -> tuple[Span, ...]:
    """Keep every name in an exchangeable width group absent from the question."""
    ask = set(fold(q.question))
    positions = [s for s in names(q.passage) if ask.isdisjoint(fold(s.text(q.passage)))]
    by_size = Counter(s.width() for s in positions)
    return tuple(s for s in positions if by_size[s.width()] >= 2)


def origin(q: Prompt) -> tuple[Span, ...]:
    """Select one complete shared name in both rows."""
    ask = fold(q.question)
    counts = Counter(ask)
    for s in sorted(names(q.passage), key=lambda x: -x.width()):
        excerpt = s.text(q.passage)
        if all(counts[t.casefold()] == 1 for t in excerpt):
            start = ask.index(excerpt[0].casefold())
            o = Span(start, start + s.width())
            if o.text(q.question) == excerpt:
                return s, o
    return ()


def movement(q: Prompt) -> tuple[Span, ...]:
    """Choose the interval with most shared spellings and one length control."""
    pieces = [s for s in intervals(q.passage) if s.width() >= 4]
    if len(pieces) < 3:
        return ()
    ask = {w.casefold() for w in q.question if w.isalpha()}

    def score(s: Span) -> int:
        return len(ask.intersection(fold(s.text(q.passage))))

    shared = max(pieces, key=score)
    if not score(shared):
        return ()
    other = min(
        (s for s in pieces if s != shared),
        key=lambda s: abs(s.width() - shared.width()),
    )
    return shared, other


def locate(q: Prompt, family: str) -> tuple[Span, ...]:
    """Find the edit from word identities and positions alone."""
    return {"names": occupants, "anchor": origin, "move": movement}[family](q)


def replace(row: Words, edits: dict[Span, Words]) -> Words:
    """Honor every original boundary, even when earlier lengths change."""
    end = 0
    out: list[str] = []
    for s, w in sorted(edits.items()):
        if s.start < end or s.stop > len(row) or s.width() <= 0:
            raise ValueError((s, end, len(row)))
        out.extend(row[end : s.start])
        out.extend(w)
        end = s.stop
    return (*out, *row[end:])


class Trial(NamedTuple):
    """Three alternatives to the same supplied question."""

    family: str
    positions: tuple[Span, ...]
    prompts: dict[str, Prompt]
    substitutions: dict[str, dict[Span, Words]]

    def projection(self, s: Span) -> tuple[str, dict[str, Words]]:
        """Project a single located original answer to the changed positions.

        Return only mechanical possibilities. A cue lost on just one side or
        removal of the entire answer leaves us without a projected reference.
        """
        p = self.prompts["original"].passage
        old = s.text(p)
        original = {"original": old}
        if self.family == "move":
            a, b = self.positions
            if a.contains(s):
                return "most", {**original, "shift": old, "remove_other": old}
            if b.contains(s):
                return "other", {**original, "shift": old, "remove_most": old}
            if s.touches(a) or s.touches(b):
                return "partial", original
            return "away", dict.fromkeys(self.prompts, old)
        touched = (
            [t for t in self.positions[:1] if s.touches(t)]
            if self.family == "anchor"
            else [t for t in self.positions if s.touches(t)]
        )
        if any(not s.contains(t) for t in touched):
            return "partial", original
        group = "equal" if s in touched else "includes" if touched else "away"
        proposed = original.copy()
        for kind, changes in self.substitutions.items():
            if self.family == "anchor" and kind != "both":
                continue
            selected = {
                Span(t.start - s.start, t.stop - s.start): changes[t] for t in touched
            }
            proposed[kind] = replace(old, selected)
        return group, proposed


def _substitute(
    q: Prompt, positions: tuple[Span, ...], stream: Iterator[str]
) -> dict[str, dict[Span, Words]]:
    same = {}
    longer: dict[Span, Words] = {}
    rotated = {}
    by_size: dict[int, list[Span]] = defaultdict(list)
    for s in positions:
        same[s] = tuple(next(stream) for _ in range(s.width()))
        longer[s] = (*same[s], next(stream))
        by_size[s.width()].append(s)
    for group in by_size.values():
        if len(group) < 2:
            raise ValueError("Rotation of one name")
        for i, s in enumerate(group):
            rotated[s] = group[(i + 1) % len(group)].text(q.passage)
    return {"same": same, "longer": longer, "rotate": rotated}


def change(q: Prompt, family: str, known: set[str]) -> Trial:
    """Provide one variant at a time to an ordinary answer writer."""
    sites = locate(q, family)
    if not sites:
        raise ValueError("Ineligible prompt")
    p, question = q
    stream = fresh(address(q), known, p + question)
    prompts = {"original": q}
    edits: dict[str, dict[Span, Words]]
    if family == "names":
        edits = _substitute(q, sites, stream)
    elif family == "anchor":
        a, b = sites
        fresh_name = tuple(next(stream) for _ in range(a.width() + 1))
        question = replace(question, {b: fresh_name})
        prompts.update(
            asking=Prompt(p, question),
            passage=Prompt(replace(p, {a: fresh_name}), q.question),
        )
        edits = {"both": {a: fresh_name}}
    else:
        a, b = sites
        edits = {
            "shift": {a: b.text(p), b: a.text(p)},
            "remove_most": {a: ()},
            "remove_other": {b: ()},
        }
    for key, parts in edits.items():
        prompts[key] = Prompt(replace(p, parts), question)
    return Trial(family, sites, prompts, edits)


def choose(
    source: Iterable[Prompt], limit: int = LIMIT
) -> tuple[dict[int, str], dict[str, Counter[str]]]:
    """Count all requests, sample by a second digest and keep duplicates together."""
    counts = {
        f: Counter(assigned=0, eligible=0, chosen=0, distinct=0) for f in FAMILIES
    }
    eligible = {f: defaultdict[(str, list[int])](list) for f in FAMILIES}
    for n, q in enumerate(source):
        key = address(q)
        family = FAMILIES[int(digest("edits-group-" + key), 16) % 3]
        counts[family]["assigned"] += 1
        if locate(q, family):
            counts[family]["eligible"] += 1
            eligible[family][key].append(n)
    result: dict[int, str] = {}
    for f, sites in eligible.items():
        for k in sorted(sites, key=lambda k: digest("edits-sample-" + k)):
            if counts[f]["chosen"] + len(sites[k]) > limit:
                continue
            counts[f]["chosen"] += len(sites[k])
            counts[f]["distinct"] += 1
            result.update(dict.fromkeys(sites[k], f))
    return result, counts


def prepare(split: str, known: set[str]) -> Iterator[tuple[int, Trial]]:
    """Reproduce the actual visible prompts independent of any answer."""
    selected, _ = choose(requests(split))
    for n, q in enumerate(requests(split)):
        if n in selected:
            yield n, change(q, selected[n], known)
