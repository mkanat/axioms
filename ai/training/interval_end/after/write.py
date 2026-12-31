"""Use a completed U…z as one new origin, with or without a supplied z."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.interval_end.after.evidence import Memory
from ai.training.interval_end.after.panel import DEST, group
from ai.training.interval_end.observations import Columns
from ai.training.interval_end.population import document
from ai.training.interval_end.roles import LIMIT
from ai.training.interval_end.traces import encode
from ai.training.interval_end.write import STEPS, decide, stronger

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.interval_end.after.evidence import Part
    from ai.training.interval_end.observations import Direct
    from ai.training.interval_end.roles import Key


RULES = (
    "local",
    "single",
    "force",
    "pooled",
    "any",
    "width",
    "start",
    "once",
    "wrong",
    "end",
    "role",
    "copy",
    "reverse",
    "swapped",
)
HEADER = "row p mode a b z d before opening seen full xz width_seen"


class Prompt(NamedTuple):
    """The visible words before z and the specific interval used for writing."""

    key: Key
    gap: Part
    prior: list[int]
    local: int

    def original(self) -> list[int]:
        """Return the complete U G for checking direct witnesses in B."""
        a, b, _ = self.key
        return [*([a, b] if a else [b]), *self.gap]


def made(m: Memory, before: list[int]) -> Prompt | None:
    """Keep every stronger Firm proposal, even when its spelling agrees with Local."""
    if not possible(m, before):
        return None
    chosen = decide(m.c, before)
    action = chosen.changes.get("firm")
    if not action:
        return None
    d = -action.minus_d
    a = before[-d - 1] if action.width == 2 else 0
    key = (a, before[-d], -action.minus_z)
    return Prompt(key, tuple(before[1 - d :]), before, chosen.local)


def possible(m: Memory, before: list[int]) -> bool:
    """Quickly skip prompts with no restricted origin of either length."""
    for d in range(2, min(LIMIT, len(before)) + 1):
        b = before[-d]
        if (0, b) in m.origins or (
            len(before) > d and (before[-d - 1], b) in m.origins
        ):
            return True
    return False


def visible(m: Memory, given: list[int]) -> Prompt | None:
    """Read a real closing in the prompt. Choose wider U first and nearer d next."""
    z = given[-1]
    if z not in m.ends or len(given) < 5 or given[-2] <= 0 or not m.letters[given[-2]]:
        return None
    prior = given[:-1]
    for width in (2, 1):
        for d in range(2, min(LIMIT, len(prior) + 1 - width) + 1):
            key = (prior[-d - 1] if width == 2 else 0, prior[-d], z)
            if key in m.spans and z not in prior[1 - d :]:
                return Prompt(
                    key, tuple(prior[1 - d :]), prior, m.c.nearest(prior)[1].word
                )
    return None


def stronger_word(local: Direct, choice: Direct) -> int:
    """Keep the local answer on any tie or missing column."""
    return choice.word if stronger(choice.hits, choice.size, local) else local.word


def copies(m: Memory, q: Prompt, tail: Part, local: Direct) -> tuple[int, int, int]:
    """Try the corresponding source spelling, reverse the alignment or swap the donor."""
    k = len(tail)
    if k >= len(q.gap):
        return local.word, local.word, local.word
    study = m.pattern(q.key, tail)
    x, y = q.gap[k], q.gap[-k - 1]
    yes = x > 0 and m.letters[x] and stronger(study.match.hits, study.match.size, local)
    no = (
        y > 0
        and m.letters[y]
        and stronger(study.reverse.hits, study.reverse.size, local)
    )
    return (
        x if yes else local.word,
        y if no else local.word,
        y if yes and y > 0 and m.letters[y] else local.word,
    )


def next_column(m: Memory, q: Prompt, tail: Part, role: int) -> tuple[int, ...]:
    """After the first z realign the entire continuation written since z."""
    z = q.key[2]
    local = m.c.nearest([*q.prior, z, *tail])[1]
    only = m.c.nearest([z, *tail])[1]
    study = m.pattern(q.key, tail)
    pooled = study.pooled
    gap = q.gap
    options = (
        pooled,
        m.any[z].get(tail, local),
        study.width.get(len(gap), pooled),
        study.start.get(gap[0], pooled),
        study.start.get(gap[0], pooled) if not tail else local,
        study.start.get(gap[-1], pooled),
        study.end.get(gap[-1], pooled),
        study.role.get(role, pooled),
    )
    return (
        local.word,
        only.word,
        pooled.word if pooled.size else local.word,
        *(stronger_word(local, v) for v in options),
        *copies(m, q, tail, local),
    )


def outputs(m: Memory, q: Prompt) -> list[list[int]]:
    """Share identical prefixes but let each rule continue from its own proposals."""
    cache: dict[Part, tuple[int, ...]] = {}
    runs: list[list[int]] = []
    role = m.c.roles.categories(q.gap[-1], q.key[2])[0]
    for i in range(len(RULES)):
        written: list[int] = []
        for _ in range(STEPS - 1):
            tail = tuple(written)
            if tail not in cache:
                cache[tail] = next_column(m, q, tail, role)
            written.append(cache[tail][i])
            if not written[-1]:
                break
        runs.append(written)
    return runs


def fields(m: Memory, q: Prompt) -> list[int | str]:
    """Check direct evidence before any scoring and then write without future tokens."""
    z = q.key[2]
    ug = q.original()
    table = m.c.table
    seen = table.contains(ug)
    full = seen and table.contains([*ug, z])
    xz = table.contains([ug[-1], z])
    return [
        *q.key,
        len(q.gap) + 1,
        q.local,
        encode(q.prior),
        int(seen),
        int(full),
        int(xz),
        int(len(q.gap) in m.lengths[q.key]),
        *(encode(run) for run in outputs(m, q)),
    ]


def write(m: Memory, book: str, path: Path) -> tuple[int, int, int]:
    """Start both tasks from the same prefix stream. The two writers share no answers."""
    src = document(m.c.table, book)
    all_known = n_made = n_visible = 0
    with path.open("w", encoding="utf-8") as out:
        print(*HEADER.split(), *RULES, sep="\t", file=out)
        for row, p, given in src.requests():
            if given[-1] < 0:
                continue
            all_known += 1
            if generated := made(m, given):
                print(row, p, "made", *fields(m, generated), sep="\t", file=out)
                n_made += 1
            if closed := visible(m, src.rows[row][max(0, p - LIMIT - 2) : p]):
                print(row, p, "visible", *fields(m, closed), sep="\t", file=out)
                n_visible += 1
    return all_known, n_made, n_visible


def run(panel: str) -> None:
    """Evaluate whole books with all Mass observations frozen."""
    mem = Memory(Columns())
    print(
        len(mem.spans),
        sum(map(len, mem.spans.values())),
        "observed pairs and spans",
        flush=True,
    )
    folder = DEST / panel
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "requests.tsv").open("w", encoding="utf-8") as f:
        for i, name in enumerate(group(panel)):
            counts = write(mem, name, folder / (name + ".tsv"))
            print(i + 1, name, *counts, len(mem.memo), flush=True)
            print(name, *counts, sep="\t", file=f)


def show(tokens: list[str], *, supplied: bool) -> None:
    """Extend one pretokenized prefix either before or after an actual closure."""
    m = Memory(Columns())
    given = m.c.table.encode(tokens)
    if given[-1] < 1 or not m.letters[given[-1]]:
        raise ValueError("End the prompt with a word in B")
    prompt = (
        visible(m, given[-LIMIT - 2 :]) if supplied else made(m, given[-LIMIT - 1 :])
    )
    if not prompt:
        print("No qualifying interval at this position.")
        return
    z = prompt.key[2]
    print("Closing", m.c.table.words[z], "distance", len(prompt.gap) + 1)
    for name, run in zip(RULES, outputs(m, prompt), strict=True):
        print(name, *[m.c.table.words[t] or "<End>" for t in run])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("panel", choices=("dev", "next", "later", "prompt"))
    p.add_argument("tokens", nargs="*")
    p.add_argument("--visible", action="store_true")
    args = p.parse_args()
    if args.panel == "prompt":
        if len(args.tokens) < 4:
            p.error("Supply at least four words or marks.")
        show(args.tokens, supplied=args.visible)
    else:
        run(args.panel)
