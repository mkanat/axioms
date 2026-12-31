"""Carry movement choices back to independent positions, before opening the new text."""

from __future__ import annotations

import argparse
import json
from typing import TYPE_CHECKING

from ai.training.revisions.movement.neighbor.moving import Changes
from ai.training.revisions.movement.neighbor.positions import (
    ZERO,
    Positions,
    collect,
    side,
)
from ai.training.revisions.movement.run import Experiment

if TYPE_CHECKING:
    from ai.training.revisions.movement.data import Words


def train(trial: Experiment) -> None:
    """Find the leading competing words and form positions from other training pages."""
    shifts = Changes(trial.movements)
    print(
        "Labels",
        shifts.label,
        "origins",
        sorted(shifts.task.origins),
        "Collections",
        sorted(shifts.task.active),
        flush=True,
    )
    collect(trial.paired("train"), shifts, trial.directory / "neighbor.tsv")


def issue(trial: Experiment) -> None:
    """Release both reordered phrases and a context-free spelling lookup."""
    folder = trial.directory
    change = Changes(trial.movements)
    profile = Positions(folder / "neighbor.tsv")
    lexicon: set[str] = set()
    n = 0
    with (
        trial.input.open(encoding="utf-8") as source,
        (folder / f"{trial.split}.shifts").open("w", encoding="ascii") as out,
    ):
        for i, line in enumerate(source):
            if "\t" in line:
                raise ValueError("Only old paragraphs are valid")
            words = tuple(line.split())
            lexicon.update(w.casefold() for w in words if w.isalpha())
            captures = []
            for s in change.ask(words):
                captures.append(
                    [
                        s.at,
                        len(s.x),
                        len(s.y),
                        s.prior,
                        s.exact,
                        s.votes,
                        s.total,
                        s.same,
                        s.seen_y,
                        *profile.ask(s.y[0]),
                    ]
                )
            print(json.dumps([i, *captures], separators=(",", ":")), file=out)
            n += len(captures)
    with (folder / f"{trial.split}.letters").open("w", encoding="utf-8") as out:
        for w in sorted(lexicon):
            print(w, *profile.ask(w), file=out)
    print(n, "possible movements and", len(lexicon), "spellings")


def demo(trial: Experiment, source: Words) -> None:
    """Answer a new tokenized prompt. Keep exact training counts visible."""
    change = Changes(trial.movements)
    profile = Positions(trial.directory / "neighbor.tsv")
    print("Alternatives", *change.label)
    n = 0
    for s in change.ask(source):
        answers = profile.ask(s.y[0])
        p = s.parts(change.label, answers.combined)
        print("Earlier", *source)
        print("Reordered", *source[: s.at], *p.new, *source[s.at + len(p.old) :])
        print("Moved X", *s.x, "with Y", *s.y)
        print("X with this Y in movement training", s.same, "times")
        print(
            "Prior order chose",
            change.label[s.prior],
            "new origin",
            change.label[answers.combined],
        )
        print("Counts at -1, +1, -2", profile.rows.get(s.y[0].casefold()))
        n += 1
    if not n:
        print("No observed movement matches")


def words(trial: Experiment, prompt: Words) -> None:
    """Show the competing signed counts and votes from other spellings for each word."""
    change = Changes(trial.movements)
    profile = Positions(trial.directory / "neighbor.tsv")
    a, b = change.label
    print(
        "Mass",
        a + "(-1)",
        b + "(-1)",
        a + "(+1)",
        b + "(+1)",
        a + "(-2)",
        b + "(-2)",
        "prefix",
        a + "-votes",
        b + "-votes",
        "initial",
        "front",
        "combined",
        sep="\t",
    )
    for term in prompt:
        key = term.casefold()
        counts = profile.rows.get(key, ZERO)
        own = side(*counts[:2])
        _, width = profile.front.decide(key, own)
        prefix = key[:width]
        votes = list(profile.front.count[prefix]) if prefix else [0, 0]
        if width and own:
            votes[int(own > 0)] -= 1
        response = profile.ask(term)
        labels = (
            change.label[r]
            for r in (response.initial, response.front, response.combined)
        )
        print(term, *counts, prefix or "-", *votes, *labels, sep="\t")


def main() -> None:
    """Keep scoring separately callable after release of both ledgers."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", choices=["train", "issue", "ask", "words"])
    p.add_argument("prompt", nargs="?")
    p.add_argument("--split", choices=["dev", "test"], default="dev")
    p.add_argument("--pilot", action="store_true")
    a = p.parse_args()
    if a.pilot and a.split == "test":
        p.error("The pilot is development only")
    trial = Experiment("leads", a.split, a.pilot)
    if a.step == "train":
        train(trial)
    elif a.step == "issue":
        issue(trial)
    elif not a.prompt:
        p.error("Give one tokenized old paragraph")
    elif a.step == "words":
        words(trial, tuple(a.prompt.split()))
    else:
        demo(trial, tuple(a.prompt.split()))


if __name__ == "__main__":
    main()
