"""Complete up to 36 positions with an optional check on self-displacement."""

from __future__ import annotations

import argparse
import sys

from ai.training.prose.free.echo.alternatives import ORIGINAL, POLICIES
from ai.training.prose.free.echo.run import Trials
from ai.training.prose.free.echo.witness import Evidence, Training
from ai.training.prose.free.questions import Prompt
from ai.training.prose.live.engine import Reader


def supported(checks: Evidence) -> str:
    """Give the names of successful tests for one source."""
    return (
        ",".join(k for k, ok in zip(Evidence._fields, checks, strict=True) if ok) or "-"
    )


def display(
    trials: Trials, q: Prompt, methods: tuple[str, ...], *, trace: bool
) -> None:
    """Trace only decisions on the chosen path and report unsupported attempts."""
    replies, events = trials.draft(q, methods)
    show = trials.reader.names.show
    for tag, answer in replies.items():
        print(tag, show(answer.words), f"[{answer.stop}]", sep="\t")
        if trace:
            by_step = {event.offset: event for event in events if event.method == tag}
            for i, s in enumerate(answer.steps):
                if event := by_step.get(6 * i):
                    print(
                        f"  {6 * i}  {event.pick.cause} declined {event.before.via} {show(event.before.reply)}"
                    )
                    for p, d, t, h in event.hits:
                        print(
                            f"      starts {p - d},{p}  training {supported(t)}  given {supported(h)}"
                        )
                    if event.pick.retained:
                        print("      no alternative passed, kept original offer")
                print(f"  {6 * i}  {s.decision.via} {show(s.taken)}")


def main() -> None:
    """Reset the generated text at each new input."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("prompt", nargs="*", help="one opening per argument or stdin line")
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--rule", choices=POLICIES, action="append")
    p.add_argument("--earlier", action="append", default=[])
    p.add_argument("--trace", action="store_true")
    args = p.parse_args()
    methods = tuple(args.rule or [ORIGINAL, "signed", "observed"])
    with Reader(pilot=args.pilot) as r:
        t = Trials(r, Training(r))
        rows = tuple(r.names.encode(x) for x in args.earlier)
        for line in args.prompt or sys.stdin:
            if line.strip():
                display(
                    t, Prompt(rows, r.names.encode(line)), methods, trace=args.trace
                )


if __name__ == "__main__":
    main()
