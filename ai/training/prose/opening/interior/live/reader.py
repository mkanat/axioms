"""Resolve whole and column ties on a supplied prefix, including generated words."""

from __future__ import annotations

from collections import Counter
from functools import cached_property
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.prose.live.engine import Decision, Reader, numbers, short
from ai.training.prose.live.write import explain
from ai.training.prose.opening.interior.live.offers import (
    Frame,
    Training,
    best,
    placements,
)
from ai.training.prose.opening.interior.mutual.ledger import MISSING

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.live.engine import Evidence
    from ai.training.prose.live.names import Words
    from ai.training.prose.live.write import Step
    from ai.training.prose.opening.interior.live.offers import Residual
    from ai.training.prose.opening.interior.mutual.ledger import Alignment, Literal

RULES = ("edge", "tie", "keep", "both_tie", "common", "prefix", "pair")
CROSS = {"common", "prefix", "pair"}


class Matched(NamedTuple):
    """One surviving alignment reply and an outside contributor if available."""

    selected: Alignment
    depth: int = 0
    witness: int = 0


def reconcile(g: list[Alignment], d: list[Literal], rule: str) -> Matched:
    """Keep surviving whole offers. A partial match never writes a hybrid."""
    if rule == "pair":
        depth = 0
        for k in range(1, 7):
            left = Counter(x.words[:k] for x in g)
            right = Counter(x.words[:k] for x in d)
            counts = {x: left[x] * right[x] for x in left.keys() & right.keys()}
            if not counts:
                break
            depth = k
            n = max(counts.values())
            keep = {x for x, c in counts.items() if c == n}
            g = [x for x in g if x.words[:k] in keep]
            d = [x for x in d if x.words[:k] in keep]
    elif rule in {"common", "prefix"}:
        depth = 0
        for k in range(6, 5 if rule == "common" else 0, -1):
            keys = {x.words[:k] for x in d}
            shared = [x for x in g if x.words[:k] in keys]
            if shared:
                g = shared
                depth = k
                break
    else:
        raise ValueError("Unknown comparison")
    chosen = best(g)
    if not depth:
        return Matched(chosen)
    first = min(x.outside for x in d if x.words[:depth] == chosen.words[:depth])
    return Matched(chosen, depth, first)


class Ballot:
    """Compute possible continuations only if an active tie needs resolution."""

    def __init__(self, train: Training, e: Evidence, frame: Frame, r: Residual) -> None:
        """Keep the visible text and original training addresses."""
        self.train = train
        self.e = e
        self.f = frame
        self.r = r

    @cached_property
    def g(self) -> list[Alignment]:
        """Collect every co-leader, preserving distinct position symbols."""
        return self.train.aligned(self.e, self.f, self.r)

    @cached_property
    def d(self) -> list[Literal]:
        """Require support outside all retained training documents."""
        return [v for v in self.train.literals(self.e, self.r) if v.outside != MISSING]

    def pick(self, rule: str) -> Matched:
        """Pass beyond the original Tie only on double ties."""
        if rule in CROSS:
            return reconcile(self.g, self.d, rule)
        return Matched(best(self.g))

    def result(self, rule: str, m: Matched) -> Decision:
        """Attach the actual displacement evidence and chosen physical site."""
        v = m.selected
        f, r = self.f, self.r
        site = self.train.matrix.site(v.best)
        x = r.inside(self.e.prompt[f.width :])
        y = r.inside(self.train.middle(v.best))
        hits = placements(x, y)
        offsets = sorted(i for i, n in hits.items() if n == v.score[0])
        details = (
            f"L={f.extent}, X width={f.width}, B={f.left}, C={f.right}, "
            f"J=[{f.width + r.a},{f.width + r.a + len(x)}), "
            f"{len(self.g)} leading proposals with {f.support} votes each, "
            f"S={v.score[0]}, F={hits[0]}, R={hits[len(y) - len(x)]}, "
            f"best donor shifts {offsets}"
        )
        if site.step < 6:
            details += f", return X at +{site.step + 1}"
        if rule in CROSS:
            agreement = "no admitted agreement"
            if m.depth:
                agreement = (
                    "complete agreement"
                    if m.depth == 6
                    else f"shared through +{m.depth}"
                )
            details += f", {len(self.d)} outside proposals, {agreement}"
        via = rule if m.depth else "tie"
        return Decision(short(v.words), via, self.train.origin(v.best), details)


class Interior(Reader):
    """Use the standard live reader for training lookup and feedback."""

    def __init__(self, base: Path, *, trace: bool = False) -> None:
        """Take a prepared, training-only local directory."""
        super().__init__(prepared=base)
        self.last_prompt: Words = ()
        self.current: Decision | Ballot | None = None
        self.tracing = trace
        self.other: dict[tuple[Words, str], int] = {}

    @cached_property
    def training(self) -> Training:
        """Load the frame and posting tables on the first eligible tie."""
        return Training(self.base)

    def offer(self, e: Evidence) -> Decision | Ballot:
        """Recreate the initial vote and check exactly the earlier switch condition."""
        if self.current is not None and self.last_prompt == e.prompt:
            return self.current
        flags = "".join(str(self.names.letters[i]) for i in e.prompt[:5])
        request = f"{e.one.width} {len(e.prompt)} {flags} {numbers(e.prompt)}"
        frame = Frame.parse(self.opening.ask(request))
        if not frame or not frame.active:
            result: Decision | Ballot = self.literal(e, "one")
        else:
            result = frame.ordinary()
            if frame.tied and frame.extent < len(e.prompt) - frame.width:
                r = self.training.retained(e, frame)
                if frame.width + r.a + r.z < len(e.prompt):
                    result = Ballot(self.training, e, frame, r)
        self.last_prompt = e.prompt
        self.current = result
        return result

    @override
    def decide(
        self, e: Evidence, rule: str, earlier: tuple[Words, ...] = ()
    ) -> Decision:
        """Select the current reply without any reference or future length."""
        return self.choose(e, rule, earlier)[0]

    def choose(
        self, e: Evidence, rule: str, earlier: tuple[Words, ...] = ()
    ) -> tuple[Decision, int]:
        """Return the proposal and any shared prefix depth used to select it."""
        if rule not in RULES:
            return super().decide(e, rule, earlier), 0
        vote = self.offer(e)
        if isinstance(vote, Decision):
            return vote, 0
        if rule == "edge":
            return vote.f.ordinary(), 0
        if rule == "keep" or (rule != "tie" and not e.one.flags & 1):
            return self.literal(e, "one")._replace(
                details="Defer on tied opening to the continuous suffix"
            ), 0
        result = vote.pick(rule)
        if self.tracing and result.witness:
            self.other[(e.prompt, rule)] = result.witness
        return vote.result(rule, result), result.depth

    def trace(self, step: Step) -> dict[str, str | int]:
        """Read source metadata only after writing and include the other witness."""
        details = explain(self, step)
        other = self.other.get((step.evidence.prompt, step.decision.via))
        if other:
            details["outside_origin"] = other
            details["outside_source"] = self.sources.locate(other)
            details["outside_offer"] = self.names.show(
                short(tuple(self.text[other + 1 : other + 7]))
            )
        return details
