"""Issue complete answers, record the competing replies and verify reachability."""

from __future__ import annotations

import argparse
import json
import shutil
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.verify.ahead.write import TAGS, live
from ai.training.prose.free.echo.verify.audit import Visible, verify_files
from ai.training.prose.free.echo.verify.paths.run import explore
from ai.training.prose.free.sample import GROUPS, read
from ai.training.prose.live.engine import Reader

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.prose.free.echo.verify.ahead.write import Action, Session
    from ai.training.prose.free.echo.verify.offers import Words
    from ai.training.prose.free.echo.verify.paths.run import Draft


class Choice(NamedTuple):
    """Indices on the ordinary and provisional ballots. Minus one means absent."""

    start: int
    direct: int
    chosen: int
    warned: int
    next_index: int

    @property
    def switched(self) -> bool:
        """Determine whether the advance check actually changed the choice."""
        return self.next_index >= 0


def encode(s: Session, d: Draft, a: Action) -> Choice:
    """Retain index numbers in the original offer order."""
    words = d.words[: a.start]
    current = s.cache[words]
    next_index = -1
    if a.witness:
        following = s.cache[words + a.after.offer.reply]
        next_index = following.index(a.witness)
    return Choice(
        a.start,
        current.index(a.before),
        current.index(a.after),
        int(bool(a.warning)),
        next_index,
    )


def reachable(s: Session, drafts: dict[str, Draft]) -> None:
    """Test actual successes against the full enumeration of possible choices."""
    baseline = drafts["combined6"]
    k = baseline.repeat()
    if k < 0:
        if any(baseline != d for tag, d in drafts.items() if tag != "length"):
            raise ValueError("Trigger without a repeat")
        return

    def offers(words: Words) -> tuple[Words, ...]:
        return tuple(p.offer.reply for p in s.offers(words))

    tree = explore(offers)
    for tag, draft in drafts.items():
        earliest = max(6, k - 6)
        if tag in {"hold", "never"}:
            earliest = k
        if tag == "length":
            earliest = 6
        if draft.shared(baseline) < earliest:
            raise ValueError((tag, "Earlier step changed"))
        if draft.repeat() < 0 and draft not in tree.stops:
            raise ValueError((tag, "Unreachable outcome"))


def decide(s: Session, n: int, files: dict[str, TextIO], trace: TextIO) -> None:
    """Save only the requested states before expanding the separate reachability tree."""
    actions = {}
    drafts = {}
    for tag in TAGS:
        draft, decisions = s.write(tag)
        drafts[tag] = draft
        actions[tag] = [encode(s, draft, x) for x in decisions]
        print(n, draft.stop, " ".join(map(str, draft.words)), sep="\t", file=files[tag])
    states = [(w, [p.offer.reply for p in offers]) for w, offers in s.cache.items()]
    print(json.dumps((n, states, actions), separators=(",", ":")), file=trace)
    reachable(s, drafts)


def issue(reader: Reader, inputs: Visible, part: str, group: str) -> None:
    """Publish only after reproducing the sealed controls on this panel."""
    free = reader.base / "prose" / "free"
    split = "dev" if part == "pilot" else part
    previous = free / "echo" / split / group
    verify_files(previous, free / split / group)
    target = free / "echo" / "verify" / "ahead" / part / group
    target.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target) as tmp:
        stage = Path(tmp)
        shutil.copyfile(previous / "openings.tsv", stage / "openings.tsv")
        with ExitStack() as stack:
            streams: dict[str, TextIO] = {
                tag: stack.enter_context(
                    (stage / f"{tag}.tsv").open("w", encoding="ascii")
                )
                for tag in TAGS
            }
            trace = stack.enter_context(
                (stage / "trace.jsonl").open("w", encoding="ascii")
            )
            for opening in read(stage / "openings.tsv"):
                q = inputs.get(*opening)
                decide(live(reader, q), opening.n, streams, trace)
        for tag in ("combined6.tsv", "never.tsv"):
            if (previous / tag).read_bytes() != (stage / tag).read_bytes():
                raise ValueError((group, tag, "Different answers"))
        paths = [p.replace(target / p.name) for p in sorted(stage.iterdir())]
        stamp(paths, stage / "issued.sha256")
        (stage / "issued.sha256").replace(target / "issued.sha256")
    print(group, "issued", flush=True)


def run(part: str) -> None:
    """Write each panel using the same raw training and supplied text."""
    with Reader(pilot=part == "pilot") as reader:
        vis = Visible(reader, "dev" if part == "pilot" else part)
        for group in GROUPS:
            issue(reader, vis, part, group)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", choices=("pilot", "dev", "test"))
    run(p.parse_args().part)
