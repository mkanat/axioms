"""Look up visible openings, supplied writing and generated Collections in training."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.live.engine import Reader
from ai.training.prose.prompts.audit import bundle
from ai.training.prose.prompts.natural import contains, length_tag
from ai.training.prose.prompts.prepare import natural, other_cases
from ai.training.prose.prompts.source import fold, rows
from ai.training.prose.prompts.tables import REPORTS, Table

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.prompts.audit import Book
    from ai.training.prose.prompts.prepare import TestCase
    from ai.training.prose.prompts.stream import Response, Strings


class Occurrence(NamedTuple):
    """Read training widths at each successive endpoint and the matching source."""

    width: int
    address: int


class Widths:
    """Use the longest matching suffix with support from a single occurrence."""

    def __init__(self, reader: Reader) -> None:
        """Cache only the lengths and addresses of the requested answers."""
        self.reader = reader
        self.cache: dict[Strings, Occurrence] = {}

    def ask(self, words: Strings) -> Occurrence:
        """Preserve literal whole support, independent of any writing decision."""
        if words not in self.cache:
            ids = tuple(self.reader.names.number(x) for x in words)
            e = self.reader.inspect(ids).one
            if not 0 <= e.width <= len(words):
                raise ValueError("Width outside row")
            if (
                e.width
                and tuple(self.reader.text[e.whole + 1 - e.width : e.whole + 1])
                != ids[-e.width :]
            ):
                raise ValueError("Reported origin does not witness the match")
            self.cache[words] = Occurrence(e.width, e.whole)
        return self.cache[words]

    def profile(self, words: Strings, start: int = 0) -> tuple[int, ...]:
        """Return widths for progressively longer rows, never crossing a boundary."""
        return tuple(
            self.ask(words[:i]).width for i in range(1 + start, len(words) + 1)
        )

    def unknown(self, words: Strings) -> bool:
        """Check exact spelling absence in the training vocabulary."""
        vocab = self.reader.names
        return any(vocab.number(t) >= vocab.known for t in words)


def outcome(
    q: TestCase, reply: Response, widths: Widths, stats: Table, name: str
) -> None:
    """Count full matches and determine whether even a single six is unattested."""
    prefix = tuple(q.text.prompt.split())
    visible = [prefix, *(tuple(line.split()) for line in q.text.earlier)]
    values = widths.profile(prefix + reply.words, len(prefix))
    for k in (6, 12, 36):
        offered = reply.first(k)
        w = offered.words
        n = len(w)
        longest = max((min(i + 1, d) for i, d in enumerate(values[:n])), default=0)
        matches = values[n - 1] if n else 0
        seen = any(contains(p, w) for p in visible)
        unseen = [d < 6 for d in values[5:n]]
        absent = any(
            missing and not any(contains(p, w[i : i + 6]) for p in visible)
            for i, missing in enumerate(unseen)
        )
        for group in ("all", length_tag(q)):
            stats.add(
                (group, str(k), name),
                n=1,
                displayed=bool(n),
                printed=n,
                full=n == k,
                found=n == k and matches >= k,
                also_last=n == k and matches >= k + 1,
                also_tail=n == k and matches >= k + 3,
                also_prefix=n == k and matches == k + len(prefix),
                user=n == k and seen,
                novel=n == k and matches < k and not seen,
                novel_six=n == k and any(unseen),
                unsupplied_six=n == k and absent,
                sixes=len(unseen),
                unseen_sixes=sum(unseen),
                longest_sum=longest,
                real_longest_sum=longest if n == k else 0,
                match_32=longest >= 32,
                shown_found=bool(n and matches >= n),
                unseen_word=widths.unknown(w),
            )


def human_rows(widths: Widths, dest: Path) -> dict[str, tuple[int, ...]]:
    """Include every position and detect partial as well as complete exposure."""
    report = Table("which")
    second = {}
    for item in rows("natural"):
        for j, raw in enumerate(item.fields):
            words = fold(raw)
            recorded = widths.profile(words)
            if j:
                second[item.key] = recorded
            report.add(
                ("current" if j else "earlier",),
                n=1,
                full=recorded[-1] == len(words),
                run32=max(recorded) >= 32,
                run12=max(recorded) >= 12,
                run6=max(recorded) >= 6,
                unknown=widths.unknown(words),
            )
    report.save(dest, "overlap_rows")
    return second


def measure(book: Book, widths: Widths, dest: Path = REPORTS) -> None:
    """Run all exposure checks after answers are final."""
    second = human_rows(widths, dest)
    stats = Table("extent", "window", "method")
    openings = Table("extent")
    by_six = Table("exposure", "method")
    free = {q.family: q for q in natural() if q.text.track == "free"}
    displaced = other_cases()
    for q in natural():
        if q.text.track == "free":
            current = tuple(q.text.prompt.split())
            witness = widths.ask(current)
            for group in ("all", length_tag(q)):
                openings.add(
                    (group,),
                    n=1,
                    absent=not witness.width,
                    one=witness.width == 1,
                    strong=witness.width >= 3,
                    six=witness.width >= 6,
                    full=witness.width == len(current),
                    unknown=widths.unknown(current),
                )
            drafts = {
                **book[q.text.code()],
                "author": q.expected,
                "displaced": free[displaced[q.family].key].expected,
            }
            for m, r in drafts.items():
                outcome(q, r, widths, stats, m)
        elif q.text.track == "sweep" and len(q.expected.words) >= 6:
            w = q.expected.first(6)
            end_at = int(q.tag) + 5
            n = second[q.family][end_at]
            seen = n >= 6
            earlier = any(
                contains(tuple(s.split()), w.words)
                for s in (q.text.prompt, *q.text.earlier)
            )
            tag = ("training" if seen else "absent") + (
                "_supplied" if earlier else "_fresh"
            )
            for m, r in book[q.text.code()].items():
                by_six.add(
                    (tag, m),
                    n=1,
                    exact=r == w,
                    also_last=n >= 7,
                    also_last_exact=n >= 7 and r == w,
                )
    stats.save(dest, "overlap")
    openings.save(dest, "openings")
    by_six.save(dest, "sweep_overlap")


if __name__ == "__main__":
    issued = bundle().book("free", "sweep")
    with Reader() as live:
        measure(issued, Widths(live))
