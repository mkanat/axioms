"""Keep or decline a proposed answer using only the supplied opening."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import training
from ai.training.inquiries.silence.learn import Inventory
from ai.training.inquiries.silence.rows import Rows

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.silence.rows import Columns, Positions


METHODS = (
    "all",
    "none",
    "conflict",
    "missing",
    "bag",
    "somewhere",
    "elsewhere",
    "independent",
    "either",
    "adjacent",
    "without_one",
    "mirror",
    "unsigned",
    "previous",
    "following",
    "any",
    "unseen",
    "always",
    "common",
    "rotated",
    "local",
    "exchange",
    "mutual",
    "joint",
)


def conflict(sites: Positions, word: Positions) -> bool:
    """Test whether a nonempty set of agreed sites excludes an entire Mass."""
    return bool(sites and sites.isdisjoint(word))


class Trial(NamedTuple):
    """The distinct question positions that cause a refusal for each rule."""

    refusals: dict[str, tuple[int, ...]]
    counts: dict[str, int]

    def allow(self) -> dict[str, bool]:
        """Permit a reply if no retained position supplies a veto."""
        return {k: not v for k, v in self.refusals.items()}


class Gate:
    """Measure agreement of a passage and a question before deciding to answer."""

    def __init__(self, record: Inventory) -> None:
        """Use the same observed populations for all decisions."""
        self.record = record

    @classmethod
    def fit(cls, prompts: Iterable[Prompt] | None = None) -> Gate:
        """Collect the supplied observations without looking at the answers."""
        source = (e.prompt for e in training()) if prompts is None else prompts
        return cls(Inventory.count(source))

    def _exceptions(self, x: str, rows: Rows, c: Columns) -> set[str]:
        flags = set()
        r = self.record
        y = {rows.p[k] for k in c.common}
        if not any(r.alternate[(x, m)] >= 2 for m in y):
            flags.add("exchange")
        if not any(r.alternate[(x, m)] >= 2 and r.alternate[(m, x)] >= 2 for m in y):
            flags.add("mutual")
        return flags

    def _placement(self, x: str, rows: Rows, c: Columns) -> set[str]:
        p = rows.positions(x)
        left = not p.isdisjoint(c.left)
        right = not p.isdisjoint(c.right)
        flags = {"conflict", "joint", "elsewhere" if p else "somewhere"}
        if not (left and right):
            flags.add("independent")
        if not (left or right):
            flags.add("either")
        flags.update(self._exceptions(x, rows, c))
        return flags

    def _training(self, x: str) -> set[str]:
        r = self.record
        flags = {"any"}
        if x not in r.exposure:
            flags.add("unseen")
        if r.exposure[x] >= 2:
            flags.add("common")
        if x in r.local:
            flags.add("local")
        if x in r.swapped:
            flags.add("rotated")
        return flags

    def _flag(self, i: int, rows: Rows, c: Columns) -> set[str]:
        r = self.record
        x = rows.q[i]
        p = rows.positions(x)
        active = conflict(c.common, p)
        flags = self._training(x) if active else set()
        if x not in r.keep:
            return flags
        v = rows.variants(i)
        if not p:
            flags.update(("missing", "joint"))
            if v.bag:
                flags.add("bag")
        for tag, sites in (
            ("adjacent", v.adjacent),
            ("without_one", v.without_one),
            ("mirror", v.mirror),
            ("unsigned", v.unsigned),
        ):
            if conflict(sites, p):
                flags.add(tag)
        if c.common:
            for tag, d in (("previous", -1), ("following", 1)):
                if all(k + d not in p for k in c.common):
                    flags.add(tag)
        if active:
            flags.update(self._placement(x, rows, c))
            if r.present[x] == r.exposure[x]:
                flags.add("always")
        return flags

    def inspect(self, prompt: Prompt) -> Trial:
        """Report the exact veto locations, including disagreement among checks."""
        rows = Rows(prompt)
        refused = {m: list[int]() for m in METHODS}
        refused["none"].append(-1)
        counts = Counter(
            n=len(rows.q),
            absent=0,
            distinct=len(set(rows.q)),
            retained=0,
            missing=0,
            origins=0,
            eligible=0,
            multiple=0,
            novel=0,
            active=0,
            displaced=0,
            joint_failed=0,
            indiv_failed=0,
            order_changed=0,
        )
        for i, x in enumerate(rows.q):
            c = rows.sides(i)
            flags = self._flag(i, rows, c)
            for m in flags:
                refused[m].append(i)
            counts["absent"] += x not in rows.at
            counts["retained"] += x in self.record.keep
            counts["missing"] += "missing" in flags
            counts["origins"] += bool(c.common)
            counts["eligible"] += bool(c.common) and x in self.record.keep
            counts["multiple"] += len(c.common) > 1
            counts["novel"] += x not in self.record.exposure
            counts["active"] += "any" in flags
            counts["displaced"] += "elsewhere" in flags
            counts["joint_failed"] += "conflict" in flags
            counts["indiv_failed"] += "independent" in flags
            counts["order_changed"] += (x in self.record.keep) != (
                x in self.record.swapped
            )
        return Trial({k: tuple(v) for k, v in refused.items()}, dict(counts))

    def allow(self, prompt: Prompt) -> dict[str, bool]:
        """Check shared positions without considering any proposed words."""
        return self.inspect(prompt).allow()

    def decide(self, prompt: Prompt, answer: Words) -> dict[str, Words]:
        """Return a previously supplied answer unchanged or decline it."""
        return {k: answer if yes else () for k, yes in self.allow(prompt).items()}
