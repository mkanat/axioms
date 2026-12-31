"""Write all replies using training positions and visible text alone."""

from __future__ import annotations

import argparse
import shutil
import time
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.continue_text import advance
from ai.training.prose.free.questions import Prompt, Surface
from ai.training.prose.free.run import Outputs, single
from ai.training.prose.free.sample import read
from ai.training.prose.run import home
from ai.training.prose.scale.shared import TAGS, sample, training
from ai.training.prose.scale.write.choices import (
    DIRECT,
    FREE,
    LITERAL,
    Decisions,
    direct,
    fixed,
    issue,
    placement,
)
from ai.training.prose.scale.write.ledger import (
    Position,
    fingerprint,
    manifest,
    parents,
    placements,
    root,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.prose.free.sample import Opening
    from ai.training.prose.scale.write.choices import Issued


class Destinations(NamedTuple):
    """Keep each issued decision and its corresponding support on separate lines."""

    answers: dict[str, Outputs]
    details: TextIO

    def record(self, source: Surface, p: Position, b: Issued) -> None:
        """Report the original request and answer IDs even for unseen words."""
        print(*p, sep="\t", file=self.details)
        store(p.n, source, b, self.answers)


def store(n: int, source: Surface, b: Issued, streams: dict[str, Outputs]) -> None:
    """Preserve the literal sites as well as their transferred answers."""
    for name, d in b.answers.items():
        streams[name].record(n, direct(b.evidence, d), source)


def open_file(stack: ExitStack, folder: Path, name: str) -> TextIO:
    """Hold the stream until every answer is written."""
    folder.mkdir(parents=True, exist_ok=True)
    return stack.enter_context((folder / f"{name}.tsv").open("w", encoding="ascii"))


def streams(stack: ExitStack, path: Path, names: tuple[str, ...]) -> dict[str, Outputs]:
    """Keep a separate record of the exact spelling draft and the decisions."""
    return {
        name: Outputs(
            open_file(stack, path, name), open_file(stack, path, name + ".steps")
        )
        for name in names
    }


def fresh(source: Surface, o: Opening) -> Prompt:
    """Reuse distinct fresh IDs between prompts, never within a single prompt."""
    source.inward.clear()
    source.outward.clear()
    source.names.new.clear()
    source.names.unknown.clear()
    return source.show(o)


def relabel(r: Decisions, q: Prompt, original: Issued) -> tuple[int, int]:
    """Reissue all sixteen responses with absent masses renamed to fresh IDs."""
    names = r.names
    renaming: dict[int, int] = {}

    def new(x: int) -> int:
        if x + 1 < len(r.counts) and r.counts[x + 1] > r.counts[x]:
            return x
        if x not in renaming:
            alias = len(names.letters) - 2 * (len(renaming) + 1) + names.letters[x]
            if alias < names.known or alias in names.unknown:
                raise ValueError("Too many fresh spellings in a check")
            renaming[x] = alias
            names.unknown[alias] = names.spelling(x)
        return renaming[x]

    now = Prompt(
        tuple(tuple(map(new, row)) for row in q.earlier), tuple(map(new, q.prefix))
    )
    b = issue(r, now)
    if (
        original.evidence.one != b.evidence.one
        or original.evidence.three != b.evidence.three
    ):
        raise ValueError("Literal witnesses depend on the labels")
    for rule, d in original.answers.items():
        expected = d._replace(reply=tuple(renaming.get(x, x) for x in d.reply))
        if b.answers[rule] != expected:
            raise ValueError(("Spelling ID sensitivity", rule, d, b.answers[rule]))
    for alias in renaming.values():
        del names.unknown[alias]
    inside = sum(x < names.known for x in renaming)
    return inside, len(renaming) - inside


class Controls(NamedTuple):
    """Constrain the new corpus to the width observed in the previous one."""

    previous: Iterator[Position]
    sink: dict[str, Outputs]

    def record(self, r: Decisions, surface: Surface, p: Position, b: Issued) -> None:
        """Apply only the earlier width, never the earlier answer."""
        old = next(self.previous)
        if p.n != old.n or p.missing_prefix > old.missing_prefix:
            raise ValueError(("Incompatible inputs", p, old))
        limited = fixed(r, b.evidence, old.width)
        a = limited.evidence.one
        if (
            a.sites < old.sites
            or a.pages < old.pages
            or a.votes < old.whole_votes
            or a.first_votes < old.column_votes
        ):
            raise ValueError(("Lost site at fixed width", p, old))
        store(p.n, surface, limited, self.sink)


def controls(stack: ExitStack, path: Path, prior: Path) -> Controls:
    """Load only support counts from the sealed earlier writer."""
    identity = fingerprint(prior / "placements.tsv")
    where = "placements.tsv" if prior.name != "dense" else "dense/placements.tsv"
    record = prior if prior.name != "dense" else prior.parent
    rows = (record / "issued.sha256").read_text(encoding="ascii").splitlines()
    if f"{identity}  {where}" not in rows:
        raise ValueError("Earlier widths changed")
    return Controls(
        placements(prior), streams(stack, path / f"from-{record.name}", LITERAL)
    )


def longer(
    p: Panel,
    q: Prompt,
    b: Issued,
    sinks: dict[str, Outputs],
    requested: tuple[int, bool],
) -> None:
    """Run each free writer until End, abstention or 36 positions."""
    n, verify = requested
    out = advance(p.reader, q, list(FREE))
    for w in FREE:
        d = out[w.name]
        first = b.answers["alone" if w.omit_previous else w.rule]
        if d.steps[0].decision != first:
            raise ValueError(("First free step changed", w.name))
        if verify and d != single(p.reader, q, w):
            raise ValueError(("Failed independent replay", w.name))
        sinks[w.name].record(n, d, p.source)


class Panel(NamedTuple):
    """An opening set shared by the two disjoint training ladders."""

    source: Surface
    reader: Decisions
    path: Path
    prior: tuple[Path, ...]
    free: dict[int, Opening]


def generate(p: Panel) -> None:
    """Finish the complete panel before publishing the files."""
    start = time.monotonic()
    n = seen = 0
    with ExitStack() as stack:
        info = open_file(stack, p.path, "placements")
        print(*Position._fields, sep="\t", file=info)
        main = Destinations(streams(stack, p.path, DIRECT), info)
        short = [controls(stack, p.path, d) for d in p.prior]
        free = (
            streams(stack, p.path / "free", tuple(w.name for w in FREE))
            if p.free
            else {}
        )
        verification = open_file(stack, p.path, "checked")
        print("n", "absent", "unknown", "free_replay", sep="\t", file=verification)
        for i, o in enumerate(read(p.path / "openings.tsv")):
            q = fresh(p.source, o)
            b = issue(p.reader, q)
            pos = placement(p.reader, o.n, b.evidence)
            main.record(p.source, pos, b)
            for arm in short:
                arm.record(p.reader, p.source, pos, b)
            replay = False
            if o.n in p.free:
                if p.free[o.n] != o:
                    raise ValueError("Free and ordinary openings disagree")
                replay = seen % 97 == 0
                longer(p, q, b, free, (o.n, replay))
                seen += 1
            if i % 251 == 0 or replay:
                print(
                    o.n,
                    *relabel(p.reader, q, b),
                    int(replay),
                    sep="\t",
                    file=verification,
                )
            n += 1
            if n % 10000 == 0:
                print(n, seen, round(time.monotonic() - start, 2), "s", flush=True)
        if len(p.free) != seen or any(
            next(c.previous, None) is not None for c in short
        ):
            raise ValueError("Unmatched openings")
    print(n, seen, round(time.monotonic() - start, 2), "s finished", flush=True)


def run(base: Path, split: str, tag: str) -> None:
    """Publish each training size atomically with its own manifest."""
    parent = root(base, split)
    parent.mkdir(parents=True, exist_ok=True)
    target = parent / tag
    old = tuple(parent / k for k in parents(tag))
    print("Issuing", split, tag, flush=True)
    with (
        TemporaryDirectory(dir=parent) as tmp,
        Decisions(prepared=training(base, tag)) as r,
    ):
        surface = Surface(base / "prose" / split, r.names)
        stage = Path(tmp)
        free = list(read(sample(base, split, "free")))
        q = {o.n: o for o in free}
        if len(q) != len(free) or list(q) != sorted(q):
            raise ValueError("Invalid free draw order")
        shutil.copyfile(sample(base, split), stage / "openings.tsv")
        generate(Panel(surface, r, stage, old, q))
        d = stage / "dense"
        d.mkdir()
        shutil.copyfile(sample(base, split, "dense"), d / "openings.tsv")
        generate(Panel(surface, r, d, tuple(p / "dense" for p in old), {}))
        if q:
            shutil.copyfile(
                sample(base, split, "free"), stage / "free" / "openings.tsv"
            )
        seal = manifest(stage)
        (stage / "issued.sha256").write_text(seal, encoding="ascii")
        if target.exists():
            if seal != (target / "issued.sha256").read_text(
                encoding="ascii"
            ) or seal != manifest(target):
                raise ValueError(("Different reissue", target))
            print("Identical reread", target)
        else:
            stage.rename(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--tag", action="append", choices=TAGS)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use development for the small rehearsal")
    for tag in args.tag or TAGS:
        run(home(pilot=args.pilot), args.split, tag)
