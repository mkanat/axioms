"""Verify the optional longer drafts separately from the opening-by-opening test."""

from __future__ import annotations

import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from .replay import TRIAL_WIDTH
from .source import MISSING, Training, padded, same

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from .source import Files, Words

type Totals = defaultdict[tuple[str, ...], Counter[str]]
METHODS = ("three", "once", "received", "repeat", "six")
PAIRS = (
    ("once", "three"),
    ("repeat", "three"),
    ("received", "three"),
    ("repeat", "once"),
    ("received", "once"),
    ("repeat", "received"),
    ("three", "six"),
    ("once", "six"),
)


class Draft(NamedTuple):
    """Real positions and a separate reason for stopping."""

    body: Words
    stop: str

    def through(self) -> Words:
        """Represent End by a single zero and abstention by absence."""
        return (*self.body, 0) if self.stop == "End" else self.body


def sixes(words: Words) -> list[Words]:
    """Keep overlapping sixes and duplicates."""
    return [words[j - 6 : j] for j in range(6, len(words) + 1)]


def repeats(words: Words) -> bool:
    """Count even the first overlap of two equal sixes."""
    all_sixes = sixes(words)
    return len(set(all_sixes)) < len(all_sixes)


def period(words: Words) -> int:
    """Compare complete copies of a suffix, with at least six positions."""
    for width in range(1, 13):
        suffix = words[-width:] * (6 if width == 1 else 3)
        if len(suffix) >= 6 and words[-len(suffix) :] == suffix:
            return width
    return 0


def metrics(goal: Draft, draft: Draft, seen: set[Words], last: Words) -> Counter[str]:
    """Recount the scoring horizons directly, preserving shortened answers."""
    start = 0
    while (
        start < min(len(draft.body), len(goal.body))
        and draft.body[start] == goal.body[start]
    ):
        start += 1
    n, target = len(draft.body), len(goal.body)
    ended, expected = draft.stop == "End", goal.stop == "End"
    run = period(draft.body)
    written = sixes(draft.body)
    copied = sum(w in seen for w in written)
    scores: Counter[str] = Counter(
        {
            "n": 1,
            "words": n,
            "real_correct": start,
            "next": draft.through()[:1] == goal.through()[:1],
            "end": ended,
            "need_end": expected,
            "end_at_target": ended and expected and n == target,
            "end_with_text": ended and draft == goal,
            "early": ended and n < target,
            "late": expected and n > target,
            "abstain": draft.stop == "abstain",
            "limit": draft.stop == "limit",
            "immediate": ended and not n,
            "through": draft == goal,
            "six_repeated": repeats(draft.body),
            "possible_sixes": len(written),
            "copied_sixes": copied,
            "supplied": copied > 0,
            "echo": n >= 6 and written[0] == last,
            "period": bool(run),
            "period_at_cap": bool(run) and n == 36,
            "period_6": run == 6,
            "error_then_wrote": n - start > 1,
            "error_at_cap": n == 36 and start < 36,
            "continued_after": max(n - start - 1, 0),
        }
    )
    for h in (1, 3, 6, 12, 24, 36):
        scores[f"n{h}"] = target >= h
        scores[f"correct{h}"] = start >= h
        scores[f"through{h}"] = draft.through()[:h] == goal.through()[:h]
        if h != 3:
            scores[f"wrote{h}"] = n >= h
    return scores


def paired(new: Draft, old: Draft, a: Counter[str], b: Counter[str]) -> Counter[str]:
    """Match lengths before comparing repetition and cycles."""
    common = min(len(new.body), len(old.body))
    alike = new.through()[:6] == old.through()[:6]
    values: Counter[str] = Counter(
        {
            "n": 1,
            "different": new != old,
            "same_first_six": alike,
            "changed_later": alike and new != old,
            "more_correct": a["real_correct"] > b["real_correct"],
            "less_correct": a["real_correct"] < b["real_correct"],
            "longer": len(new.body) > len(old.body),
            "shorter": len(new.body) < len(old.body),
            "common7": common >= 7,
            "after_repeat": repeats(new.body[:common]),
            "before_repeat": repeats(old.body[:common]),
            "after_period": bool(period(new.body[:common])),
            "before_period": bool(period(old.body[:common])),
        }
    )
    for k in (
        "next",
        "through6",
        "correct6",
        "correct12",
        "correct24",
        "correct36",
        "through",
        "end_at_target",
        "six_repeated",
        "period",
        "period_at_cap",
        "supplied",
        "abstain",
    ):
        values[f"added_{k}"] = a[k] > b[k]
        values[f"lost_{k}"] = a[k] < b[k]
    return values


class Continuations:
    """Reconstruct the emitted words from the logged ordinary offers."""

    def __init__(self, files: Files) -> None:
        """Select only the first disjoint change in each article."""
        self.files = files
        self.train = Training(files)
        self.starts = files.read(files.target / "starts")
        self.pages = files.read(files.target / "pages")
        self.text = files.read(files.target / "text")
        self.overlap = files.read(files.prose / f"overlap/{files.split}.rows")
        self.trials = files.read(files.folder / "trials", stream=True)
        self.totals: Totals = defaultdict(Counter)
        self.pairs: Totals = defaultdict(Counter)
        self.counts: Counter[str] = Counter()
        self.reuse: dict[tuple[Words, int], bool] = {}
        self.shared: dict[Words, tuple[str, Words]] = {}

    def selected(self) -> Iterator[tuple[int, Words]]:
        """Find the first changed opening directly in the original trial order."""
        seen: set[int] = set()
        for i in range(0, len(self.trials), TRIAL_WIDTH):
            if i % (TRIAL_WIDTH * 8192) == 0:
                self.files.checkpoint()
            t = tuple(self.trials[i : i + TRIAL_WIDTH])
            if t[1:3] != (3, 0) or not t[71] & 1 or t[13:16] == t[68:71]:
                continue
            row = (
                bisect_right(
                    range(len(self.pages)), t[0], key=lambda j: self.starts[j] - 2 - j
                )
                - 1
            )
            if self.pages[row] not in seen:
                seen.add(self.pages[row])
                yield row, t

    def proposal(
        self, original: Words, body: Words, method: str
    ) -> tuple[int, int, int, Words]:
        """Look up the nearest eligible return using only the current draft."""
        if method in {"three", "six"} or (method == "once" and body):
            return 0, 0, 0, ()
        prefix = original + body
        limit = len(original) if method == "received" else len(prefix)
        start = len(prefix) - 3
        for i in range(min(start - 6, limit - 6), max(-1, start - 31), -1):
            if prefix[i : i + 3] != prefix[start:]:
                continue
            g, d = prefix[i : i + 6], start - i
            key = g, d
            if key not in self.reuse:
                self.reuse[key] = any(
                    tuple(self.train.text[p + d : p + d + 6]) == g
                    and 0 not in self.train.text[p : p + d]
                    for p in self.train.find(g)
                )
            return d, int(i + 6 > len(original)), int(self.reuse[key]), g[3:]
        return 0, 0, 0, ()

    def path(self, t: Words, prefix: Words, method: str, steps: TextIO) -> Draft:
        """Check ordinary consistency, each displacement, intervention and stop."""
        body: Words = ()
        size = 6 if method == "six" else 3
        while len(body) < 36:
            fields = next(steps).rstrip("\n").split("\t")
            same("step order", fields[:3], [str(t[0]), method, str(len(body))])
            before = tuple(map(int, fields[7].split()))
            if (
                len(before) > size
                or 0 in before[:-1]
                or (before and before[-1] and len(before) < size)
            ):
                raise ValueError(("incomplete step", fields))
            shared = fields[3], before[:3]
            same(
                ("ordinary on common prefix", t[0]),
                self.shared.setdefault(body, shared),
                shared,
            )
            d, generated, exact, alternative = self.proposal(prefix, body, method)
            same("step evidence", tuple(map(int, fields[4:7])), (d, generated, exact))
            after = alternative if exact and before[:1] != (0,) else before
            same("step reply", tuple(map(int, fields[8].split())), after)
            if not body:
                same("original offer", padded(before or MISSING, 3), t[13:16])
                initial = t[13:16] if method in {"three", "six"} else t[68:71]
                same("original change", padded(after or MISSING, 3), initial)
            self.counts["steps"] += 1
            self.counts["generated"] += generated
            self.counts["supported"] += exact
            if not after:
                return Draft(body, "abstain")
            if not after[-1]:
                return Draft(body + after[:-1], "End")
            body += after
        same("word limit", len(body), 36)
        return Draft(body, "limit")

    def score(
        self, row: int, cut: int, prefix: Words, replies: dict[str, Draft]
    ) -> None:
        """Score after reconstructing every draft at the opening."""
        visible = set(sixes(prefix))
        for j in range(row - 1, -1, -1):
            if self.pages[j] != self.pages[row]:
                break
            visible.update(
                sixes(tuple(self.text[self.starts[j] : self.starts[j + 1] - 1]))
            )
        target = tuple(self.text[cut : min(cut + 36, self.starts[row + 1] - 1)])
        goal = Draft(target, "limit" if len(target) == 36 else "End")
        replies["author"] = goal
        values = {
            key: metrics(goal, draft, visible, prefix[-6:])
            for key, draft in replies.items()
        }
        scopes = ["all"]
        if not any(self.overlap[2 * row : 2 * row + 2]):
            scopes.append("clear")
        scopes.append(
            "won_first"
            if values["once"]["through3"]
            else "lost_first"
            if values["three"]["through3"]
            else "neither_first"
        )
        for scope in scopes:
            for name, c in values.items():
                self.totals[(scope, name)].update(c)
            for new, old in PAIRS:
                self.pairs[(scope, new, old)].update(
                    paired(replies[new], replies[old], values[new], values[old])
                )

    def run(self) -> Counter[str]:
        """Compare every step, draft, paired count and score."""
        folder = self.files.folder
        with (
            (folder / "steps.tsv").open(encoding="ascii") as steps,
            (folder / "drafts.tsv").open(encoding="ascii") as drafts,
        ):
            for row, t in self.selected():
                self.files.checkpoint()
                self.shared.clear()
                self.counts["openings"] += 1
                cut = t[0] + row + 3
                prefix = tuple(self.text[self.starts[row] : cut])
                replies = {name: self.path(t, prefix, name, steps) for name in METHODS}
                for name, reply in replies.items():
                    fields = next(drafts).rstrip("\n").split("\t")
                    same("draft", fields[:3], [str(t[0]), name, reply.stop])
                    same(
                        "assembled words",
                        tuple(map(int, fields[3].split())),
                        reply.body,
                    )
                self.score(row, cut, prefix, replies)
            same("extra step", next(steps, None), None)
            same("extra draft", next(drafts, None), None)
        self.counts["scores"] = check(folder / "outcomes.tsv", self.totals, 2)
        self.counts["pairs"] = check(folder / "pairs.tsv", self.pairs, 3)
        return self.counts


def check(path: Path, totals: Totals, dimensions: int) -> int:
    """Require the exact panel and numeric columns of each outcome table."""
    count = len(totals)
    with path.open(encoding="ascii") as source:
        rows = csv.reader(source, delimiter="\t")
        names = next(rows)[dimensions:]
        for row in rows:
            key = tuple(row[:dimensions])
            actual = dict(zip(names, map(int, row[dimensions:]), strict=True))
            same((path, key), actual, dict(totals.pop(key)))
    if totals:
        raise ValueError(("missing draft statistics", list(totals)))
    return count
