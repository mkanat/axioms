"""Generate matched sets of continuations and record every declined proposal."""

from __future__ import annotations

import argparse
import shutil
import time
from collections import defaultdict
from contextlib import ExitStack
from filecmp import cmp
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.alternatives import POLICIES, Options
from ai.training.prose.free.echo.witness import Supplied, Training
from ai.training.prose.free.metrics import LIMIT
from ai.training.prose.free.questions import Surface
from ai.training.prose.free.run import Outputs
from ai.training.prose.free.sample import GROUPS, read
from ai.training.prose.free.score import check
from ai.training.prose.live.engine import Reader
from ai.training.prose.live.write import Draft, Step
from ai.training.prose.run import home

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.prose.free.echo.alternatives import Pick
    from ai.training.prose.free.echo.witness import Return
    from ai.training.prose.free.questions import Prompt
    from ai.training.prose.live.engine import Decision
    from ai.training.prose.live.names import Words


class Decline(NamedTuple):
    """A change in permission can, but need not, change the chosen text."""

    method: str
    offset: int
    before: Decision
    pick: Pick
    hits: list[Return]


class Trials(NamedTuple):
    """One writer with several independently restarted rollouts."""

    reader: Reader
    search: Training

    def draft(
        self, q: Prompt, methods: tuple[str, ...] = POLICIES
    ) -> tuple[dict[str, Draft], list[Decline]]:
        """Share a lookup only while the entire prompt and continuation match."""
        if (
            not q.prefix
            or not methods
            or not set(methods) <= set(POLICIES)
            or len(set(methods)) != len(methods)
        ):
            raise ValueError("Invalid trial")
        history = Supplied(q)
        written = {tag: list[Step]() for tag in methods}
        done: dict[str, Draft] = {}
        events: list[Decline] = []
        active: dict[Words, list[str]] = {(): list(methods)}
        while active:
            pending: dict[Words, list[str]] = defaultdict(list)
            for words, choices in active.items():
                opt = Options(self.reader, q, self.search, history, words)
                for tag in choices:
                    log = written[tag]
                    pick = opt.choose(tag, log)
                    if pick.cause:
                        events.append(
                            Decline(
                                tag,
                                len(words),
                                opt.original,
                                pick,
                                opt.returns(opt.original),
                            )
                        )
                    d = pick.decision
                    log.append(Step(opt.e, d, d.reply))
                    if not d.reply:
                        done[tag] = Draft(words, "abstain", log)
                    elif not d.reply[-1]:
                        done[tag] = Draft(words + d.reply[:-1], "End", log)
                    elif len(d.reply) != 6:
                        raise ValueError("Expected six words or End")
                    elif len(words) + 6 == LIMIT:
                        done[tag] = Draft(words + d.reply, "limit", log)
                    else:
                        pending[words + d.reply].append(tag)
            active = pending
        if done.keys() != written.keys():
            raise ValueError("Unfinished trial")
        return done, events


HEADER = (
    "n",
    "tag",
    "offset",
    "cause",
    "rejected",
    "retained",
    "via",
    "origin",
    "before",
    "changed",
    "after_via",
    "hits",
)


def record(out: TextIO, surface: Surface, n: int, events: list[Decline]) -> None:
    """Retain every first rejected offer including original word IDs and support."""
    for tag, offset, b, pick, hits in events:
        attempts = " ".join(
            ",".join(
                map(
                    str,
                    (r.start, r.distance, *map(int, r.training), *map(int, r.supplied)),
                )
            )
            for r in hits
        )
        print(
            n,
            tag,
            offset,
            pick.cause,
            pick.rejected,
            int(pick.retained),
            b.via,
            b.origin,
            " ".join(map(str, surface.original(b.reply))),
            int(b.reply != pick.decision.reply),
            pick.decision.via,
            attempts,
            file=out,
            sep="\t",
        )


def generate(stage: Path, t: Trials, surface: Surface) -> None:
    """Pass only earlier paragraphs and the visible opening to all writers."""
    group = stage.parent.name
    sample = list(read(stage / "openings.tsv"))
    start = time.monotonic()
    with ExitStack() as stack:

        def sink(key: str) -> TextIO:
            return stack.enter_context(
                (stage / f"{key}.tsv").open("w", encoding="ascii")
            )

        streams = {tag: Outputs(sink(tag), sink(tag + ".steps")) for tag in POLICIES}
        log = sink("declines")
        print(*HEADER, sep="\t", file=log)
        for i, q in enumerate(sample, 1):
            prompt = surface.show(q)
            drafts, events = t.draft(prompt)
            for tag in POLICIES:
                streams[tag].record(q.n, drafts[tag], surface)
            record(log, surface, q.n, events)
            if i % 500 == 0 or i == len(sample):
                print(
                    group,
                    i,
                    len(sample),
                    round(time.monotonic() - start, 1),
                    "s",
                    flush=True,
                )


def issue(t: Trials, surface: Surface, split: str, group: str) -> None:
    """Require an exact replay of every original step and answer before publication."""
    root = t.reader.base / "prose" / "free"
    folder = root / "echo" / split / group
    original = root / split / group
    check(original)
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        shutil.copyfile(original / "openings.tsv", stage / "openings.tsv")
        generate(stage, t, surface)
        for name in ("combined6.tsv", "combined6.steps.tsv"):
            if not cmp(stage / name, original / name, shallow=False):
                raise ValueError((group, "Failed to replay", name))
        issued = [p.replace(folder / p.name) for p in sorted(stage.glob("*.tsv"))]
        stamp(issued, stage / "issued.sha256")
        (stage / "issued.sha256").replace(folder / "issued.sha256")


def main() -> None:
    """Run all three panels by default."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--panel", choices=GROUPS, action="append")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev for pilot")
    with Reader(pilot=args.pilot) as r:
        surface = Surface(home(pilot=args.pilot) / "prose" / args.split, r.names)
        trials = Trials(r, Training(r))
        for panel in args.panel or GROUPS:
            issue(trials, surface, args.split, panel)


if __name__ == "__main__":
    main()
