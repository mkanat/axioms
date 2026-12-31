"""Check the rehearsal metrics after the choices and shifted votes are on disk."""

from __future__ import annotations

import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import takewhile
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.gap.check.replay import PILOT
from ai.training.prose.joint.gap.check.sample import table

from .interval import STATUS, TRACE
from .reader import SILENCE, Archive
from .replay import METHODS, REPLY, ROOT

if TYPE_CHECKING:
    from ai.training.prose.joint.gap.check.replay import Words

DATA = ROOT / "pilot"
NAMES = (*METHODS, *(name + "_each" for name in METHODS), "author")
SCOPES = ("sample", "first_whole", "first_column")
LIMITS = {"one": 1, "two": 2, "three": 3, "six": 6, "through_end": 0}
EVENTS = (
    "immediate",
    "later",
    "later_same_prefix",
    "later_changed_prefix",
    "later_full_support",
    "later_position_only",
    "later_unknown",
    *STATUS[1:],
)
type Report = dict[tuple[str, ...], tuple[int, ...]]


class Trial(NamedTuple):
    """The saved choices paired with the author's words only while scoring."""

    page: int
    left: int
    row: Words
    trace: Words
    choices: tuple[Words, ...]
    fresh: tuple[bool, ...]
    clear: bool

    def available(self, n: int) -> bool:
        """Evaluate all starts for the first position and ending comparisons."""
        return n <= 1 or self.left >= n

    def matches(self, i: int, n: int) -> bool:
        """Require exact identity through the specified position or through End."""
        k = n or 6
        return self.choices[i][:k] == self.choices[-1][:k]


def seen(src: Archive, q: Words) -> bool:
    """Inspect contiguous occurrences without consulting any exposure ledger."""
    k = min(3, len(q))
    return any(
        tuple(src.text[p + 1 : p + 1 + len(q) - k]) == q[k:]
        for p in src.occurrences(q[:k])
    )


def clear(src: Archive, row: Words) -> bool:
    """Exclude full shorter paragraphs or any contiguous 32-place overlap."""
    if len(row) <= 32:
        return not seen(src, row)
    return not any(seen(src, row[j : j + 32]) for j in range(len(row) - 31))


def trials() -> dict[int, Trial]:
    """Read each answer only after every corresponding decision was generated."""
    src = Archive(PILOT)
    folder = PILOT / "prose" / "dev"
    starts, pages, text = (table(folder / name) for name in ("starts", "pages", "text"))
    first = [p - i - 2 for i, p in enumerate(starts)]
    screens: dict[int, bool] = {}
    results: dict[int, Trial] = {}
    rows = REPLY.iter_unpack((DATA / "replies").read_bytes())
    for row, trace in zip(
        rows, TRACE.iter_unpack((DATA / "replies.trace").read_bytes()), strict=True
    ):
        i = row[0]
        where = bisect_right(first, i) - 1
        src.cache.clear()
        if where not in screens:
            screens[where] = clear(
                src, tuple(text[starts[where] : starts[where + 1] - 1])
            )
        left = first[where + 1] - i - 1
        answer = tuple(text[i + where + 3 : i + where + 3 + min(6, left)])
        answer += (0,) * (6 - len(answer))
        choices = (*(row[j : j + 6] for j in range(8, 80, 6)), answer)
        fresh = tuple(a[-1] not in {0, SILENCE} and not seen(src, a) for a in choices)
        results[i] = Trial(
            pages[where], left, row, trace, choices, fresh, screens[where]
        )
    return results


def repeats(q: Words) -> bool:
    """Look for adjacent equal blocks entirely within what the writer supplied."""
    visible = tuple(takewhile(lambda x: x not in {0, SILENCE}, q))
    return any(
        visible[j : j + d] == visible[j + d : j + 2 * d]
        for d in range(1, 4)
        for j in range(len(visible) - 2 * d + 1)
    )


def totals(group: list[Trial], i: int) -> tuple[int, ...]:
    """Recount denominators and exact choices under each definition of success."""
    fields = []
    for n in LIMITS.values():
        rows = [t for t in group if t.available(n)]
        fields.extend((len(rows), sum(t.matches(i, n) for t in rows)))
    return (
        *fields,
        sum(t.choices[i][-1] not in {0, SILENCE} for t in group),
        sum(t.fresh[i] for t in group),
        sum(t.fresh[i] and t.matches(i, 0) for t in group),
        sum(repeats(t.choices[i]) for t in group),
        sum(t.choices[i][-1] == SILENCE for t in group),
        sum(t.choices[i][-1] == 0 for t in group),
        sum(t.choices[i] != t.choices[i % 6] for t in group) if i < 12 else 0,
    )


def compare(group: list[Trial], a: int, b: int, n: int) -> tuple[int, ...]:
    """Use a per-article sum, including unchanged rows and articles."""
    choices = [t for t in group if t.available(n)]
    k = n or 6
    pages: Counter[int] = Counter()
    gain = loss = 0
    for trial in choices:
        delta = int(trial.matches(b, n)) - int(trial.matches(a, n))
        pages[trial.page] += delta
        gain += delta > 0
        loss += delta < 0
    return (
        len(choices),
        len(pages),
        sum(t.choices[a][:k] != t.choices[b][:k] for t in choices),
        sum(t.matches(a, n) for t in choices),
        sum(t.matches(b, n) for t in choices),
        gain,
        loss,
        sum(d > 0 for d in pages.values()),
        sum(d < 0 for d in pages.values()),
        max([0, *pages.values()]),
        min([0, *pages.values()]),
    )


def events(t: Trial) -> tuple[list[str], tuple[int, ...]]:
    """Distinguish an actual repeated spelling from a confirmed transfer."""
    mask, x = t.row[4:6]
    j = (mask & -mask).bit_length() - 1
    truth, generated = t.choices[-1][j], t.choices[10][j]
    real = generated not in {SILENCE, 0}
    result = (
        1,
        int(real),
        int(truth == x),
        int(generated == x),
        (t.row[6] >> j) & 1,
        (t.row[7] >> j) & 1,
        int(real and generated == truth),
        int(truth != 0),
    )
    if j == 0:
        return ["immediate"], result
    scopes = [
        "later",
        STATUS[t.trace[3]],
        "later_full_support" if t.trace[1] else "later_position_only",
        "later_same_prefix"
        if t.choices[4][:j] == t.choices[10][:j]
        else "later_changed_prefix",
    ]
    if t.trace[2]:
        scopes.append("later_unknown")
    return scopes, result


def add(t: Trial, a: dict[str, str], groups: Report) -> None:
    """Compare the shifted and free replies only where the target is defined."""
    j = int(a["j"])
    truth = t.choices[-1][j] if j <= t.left else None
    x = t.row[5]
    offered = int(a["proposed"])
    right, prior, free = truth == offered, truth == x, truth == t.choices[10][j]
    scores = (
        1,
        int(t.left > j),
        int(a["later"]),
        int(a["confirmed"]),
        int(offered == x),
        int(prior),
        int(right),
        int(right and not prior),
        int(prior and not right),
        int(free),
        int(right and not free),
        int(free and not right),
    )
    scopes = [
        "all",
        "same_prefix" if t.choices[4][:j] == t.choices[10][:j] else "changed_prefix",
        "exact" if t.trace[1] else "position_only",
        "unknown" if t.trace[2] else "known",
        "status_" + STATUS[t.trace[3]],
    ]
    if t.trace[6] > 30:
        scopes.append("beyond_budget")
    for group in scopes:
        key = (group, "all" if int(a["shifted"]) else "prior", a["window"])
        groups[key] = tuple(
            i + j
            for i, j in zip(groups.get(key, (0,) * len(scores)), scores, strict=True)
        )


def check(name: str, expected: Report) -> None:
    """Reject each missing, duplicate, extra or different result."""
    length = len(next(iter(expected.values())))
    with (DATA / name).open(encoding="utf-8") as f:
        rows = csv.reader(f, delimiter="\t")
        next(rows)
        for row in rows:
            key = tuple(row[:-length])
            if expected.pop(key) != tuple(map(int, row[-length:])):
                raise ValueError((name, key))
    if expected:
        raise ValueError(f"Missing {name} rows")
    print(name, "matched")


def score() -> None:
    """Independently check every numeric cell in the pilot score tables."""
    all_trials = trials()
    contrasts = [(i, i + 6) for i in range(6)]
    contrasts.extend((i, i + 2) for i in (*range(4), *range(6, 10)))
    contrasts.extend((i, i + 1) for i in range(0, 12, 2))
    summary: Report = {}
    pairs: Report = {}
    movement: Report = {}
    for k in range(6):
        group = SCOPES[k % 3] + ("_clear" if k >= 3 else "")
        use = [
            t
            for t in all_trials.values()
            if t.row[1] & (1 << (k % 3)) and (k < 3 or t.clear)
        ]
        for i, name in enumerate(NAMES):
            summary[(group, name)] = totals(use, i)
        for a, b in contrasts:
            for label, n in LIMITS.items():
                pairs[(group, NAMES[a], NAMES[b], label)] = compare(use, a, b, n)
        series: dict[str, list[tuple[int, ...]]] = defaultdict(list)
        for t in use:
            if t.row[4]:
                scopes, scores = events(t)
                for scope in scopes:
                    series[scope].append(scores)
        for scope in EVENTS:
            movement[(group, scope)] = tuple(
                sum(t) for t in zip((0,) * 8, *series[scope], strict=True)
            )
    check("summary", summary)
    check("pairs", pairs)
    check("events", movement)
    effects: Report = {}
    with (DATA / "intervals").open(encoding="utf-8") as f:
        for item in csv.DictReader(f, delimiter="\t"):
            add(all_trials[int(item["request"])], item, effects)
    check("effects", effects)


if __name__ == "__main__":
    score()
