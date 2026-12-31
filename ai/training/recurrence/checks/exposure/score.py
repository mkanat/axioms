"""Retrospective sensitivity to ignored tokens, spacing and multiple cuts."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.checks.exposure.prepare import OUT, ROOT, numbers
from ai.training.recurrence.checks.exposure.project import (
    calls,
    letters,
    plain,
    requests,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.checks.exposure.project import Words


class Case(NamedTuple):
    """An actual invocation of Move and the visible and hidden text at this cut."""

    page: int
    cut: int
    width: int
    step: int
    first_page: bool
    first_event: bool
    prefix: Words
    answer: Words
    reply: Words

    def opening(self) -> Words:
        """Return the full initial Collection."""
        return self.prefix[: self.width]

    def event(self) -> tuple[int, int, int]:
        """Identify which page position was to receive this width of X."""
        return self.page, self.cut + self.step, self.width


def issued(split: str) -> Iterator[Case]:
    """Keep six real emitted tokens. Firsts were marked before filtering."""
    for d in calls(split):
        reply = tuple(d["reply"].split())
        if len(reply) == 6:
            yield Case(
                int(d["page"]),
                int(d["cut"]),
                int(d["width"]),
                int(d["step"]),
                d["first_page"] == "1",
                d["first_event"] == "1",
                tuple(d["prefix"].split()),
                tuple(d["truth"].split()),
                reply,
            )


def duplicated(split: str) -> set[int]:
    """Reuse the existing whole or 32-token lead overlap audit."""
    root = ROOT / "articles"
    with (root / f"{split}.pages").open(encoding="utf-8") as lines:
        starts = {int(s.split("\t")[1]): i for i, s in enumerate(lines)}
    repeated: set[int] = set()
    with (root / f"overlap/{split}.tsv").open(encoding="utf-8") as lines:
        for line in lines:
            row, width, whole, *_ = numbers(line)
            if row in starts and (width >= 32 or whole):
                repeated.add(starts[row])
    return repeated


def indexes(split: str, rows: list[Case]) -> dict[Words, tuple[bool, bool]]:
    """Read presence in leads and articles, independently checked by exact.cpp."""
    needed = {q for c in rows for q in (c.reply, c.opening())}
    result: dict[Words, tuple[bool, bool]] = {}
    with (OUT / f"{split}.exact").open(encoding="utf-8") as lines:
        for line in lines:
            lead, _, article, _, _, *words = line.split()
            q = tuple(words)
            if q in needed:
                result[q] = (int(lead) >= 0, int(article) >= 0)
    if needed != result.keys():
        raise ValueError("Missing raw reply")
    return result


class Site(NamedTuple):
    """A witness in one paragraph, or -1 for absent or -2 for empty."""

    row: int
    start: int
    stop: int

    def valid(self, key: Words) -> bool:
        """Distinguish an empty query from absence and a witnessed span."""
        if not key:
            return self == Site(-2, -2, -2)
        if self.row < 0:
            return self == Site(-1, -1, -1)
        return 0 <= self.start < self.stop


class Sites(NamedTuple):
    """Three token span searches and one search with UTF-8 byte offsets."""

    alnum: Site
    alpha: Site
    whole: Site
    anywhere: Site


def sites() -> dict[Words, Sites]:
    """Read all projected results and check their logical inclusions."""
    result: dict[Words, Sites] = {}
    with (
        (OUT / "projected.tsv").open(encoding="utf-8") as src,
        (OUT / "targets").open(encoding="utf-8") as targets,
    ):
        for q, written, line in zip(requests(), targets, src, strict=True):
            p, alpha = plain(q), letters(q)
            if written.split() != [str(len(p)), *p, str(len(alpha)), *alpha]:
                raise ValueError("Changed projection request")
            z = numbers(line)
            a, b, c, d = (Site(*z[i : i + 3]) for i in range(0, len(z), 3))
            for key, span in (
                (p, a),
                (alpha, b),
                (p, c),
                (p, d),
            ):
                if not span.valid(key):
                    raise ValueError("Bad projected evidence")
            if (a.row >= 0 and c.row < 0) or (c.row >= 0 and d.row < 0):
                raise ValueError("String check missed a token match")
            result[q] = Sites(a, b, c, d)
    return result


def appears(prefix: Words, string: Words) -> bool:
    """Check for a contiguous match in the visible prefix."""
    n = len(string)
    return any(prefix[i : i + n] == string for i in range(len(prefix) - n + 1))


def labels(
    case: Case,
    repeated: set[int],
    raw: dict[Words, tuple[bool, bool]],
    known: set[str],
    projected: dict[Words, Sites],
) -> Iterator[str]:
    """Select groups before evaluating agreement with the reference."""
    reply = case.reply
    lead, article = raw[reply]
    evidence = projected[reply]
    yield "issued"
    if not lead:
        yield "no_lead"
    if article:
        if any(t.row == -1 for t in evidence):
            raise ValueError("A projection missed a literal witness")
        return
    yield "no_article"
    if case.first_page:
        yield "no_article.first_page"
    if case.first_event:
        yield "no_article.first_event"
    count = len(letters(reply))
    yield f"no_article.alpha{count}"
    if not appears(case.prefix, reply):
        yield "no_article.no_prefix"
        if case.page not in repeated:
            yield "no_article.no_prefix.clear"
    full = case.step + case.width <= 6
    familiar = all(w in known for w in reply)
    familiar_x = raw[case.opening()][1]
    if familiar:
        yield "no_article.known_tokens"
    if familiar_x:
        yield "no_article.known_x"
    yield from stripped(evidence, count)
    if evidence.alpha.row == -1 and evidence.anywhere.row == -1:
        yield "neither"
        if count >= 4 and full and familiar:
            yield from retained(case, repeated, known_x=familiar_x)


def stripped(evidence: Sites, count: int) -> Iterator[str]:
    """Check the four projections independently."""
    if evidence.alnum.row == -1:
        yield "no_alnum"
    if evidence.alpha.row == -1:
        yield "no_alpha"
        if count >= 4:
            yield "no_alpha.at_least4"
        if count == 6:
            yield "no_alpha.six"
    if evidence.whole.row == -1:
        yield "no_spacing"
    if evidence.anywhere.row == -1:
        yield "no_substring"


def retained(case: Case, repeated: set[int], *, known_x: bool) -> Iterator[str]:
    """Require no compacted match or match of alphabetic tokens in view."""
    reply = case.reply
    count = len(letters(reply))
    if "".join(plain(reply)) in "".join(plain(case.prefix)) or appears(
        letters(case.prefix), letters(reply)
    ):
        return
    yield "strict"
    if case.first_event:
        yield "strict.first_event"
    if case.first_page:
        yield "strict.first_page"
    if known_x:
        yield "strict.known_x"
    if case.page in repeated:
        return
    yield "strict.clear"
    if case.first_page:
        yield "strict.clear.first_page"
    if known_x:
        yield "strict.clear.known_x"
        if count == 6:
            yield "strict.clear.known_x.six"
        if case.first_page:
            yield "strict.clear.known_x.first_page"


def report(split: str, group: str, rows: list[Case]) -> None:
    """Count exact six-token answers, preserving short references as misses."""
    hits = [t for t in rows if t.reply == t.answer]
    first: dict[Words, Case] = {}
    for t in rows:
        first.setdefault(t.reply, t)
    print(
        split,
        group,
        len(rows),
        sum(len(t.answer) == 6 for t in rows),
        len(hits),
        len({t.page for t in rows}),
        len({t.page for t in hits}),
        len({t.event() for t in rows}),
        len({t.event() for t in hits}),
        len(first),
        len({t.reply for t in hits}),
        sum(t.reply == t.answer for t in first.values()),
        len({letters(t.reply) for t in hits}),
    )


def run(split: str, projected: dict[Words, Sites]) -> None:
    """Score the projections against the original, unmodified targets."""
    data = list(issued(split))
    raw = indexes(split, data)
    repeated = duplicated(split)
    known = set((OUT / "known").read_text(encoding="utf-8").splitlines())
    groups: dict[str, list[Case]] = defaultdict(list)
    for t in data:
        for label in labels(t, repeated, raw, known, projected):
            groups[label].append(t)
    for label, rows in sorted(groups.items()):
        report(split, label, rows)


if __name__ == "__main__":
    evidence = sites()
    print(
        "split group issued future6 hits pages pages_hit events events_hit replies replies_hit first_reply_hit alpha_strings_hit"
    )
    for panel in ("dev", "test"):
        run(panel, evidence)
