"""Write the same held-out openings after multiplying the training observations."""

from __future__ import annotations

import argparse
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.prose.combined.run import stamp
from ai.training.prose.free.questions import Surface
from ai.training.prose.free.sample import read
from ai.training.prose.live.engine import Decision, short
from ai.training.prose.live.names import Names
from ai.training.prose.run import home
from ai.training.prose.scale.compact import Renumber
from ai.training.prose.scale.copies.prepare import ARMS, SMALL, root
from ai.training.prose.scale.draw import publish
from ai.training.prose.scale.shared import folder, sample, training
from ai.training.prose.scale.write.choices import Decisions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.free.questions import Prompt
    from ai.training.prose.live.engine import Evidence
    from ai.training.prose.live.names import Words


FAMILIES = (
    "one",
    "short_one",
    "three",
    "history",
    "confirmed",
    "joint",
    "text",
    "no_joint",
    "no_confirmed",
)
METHODS = ("earliest", *(f + s for f in FAMILIES for s in ("", "_col")))
MISSING = 2**32 - 1


class Site(NamedTuple):
    """Literal support and two requests to use an earlier occupant."""

    n: int
    width: int
    sites: int
    pages: int
    votes: int
    first_votes: int
    flags: int
    three_width: int
    three_sites: int
    three_pages: int
    three_votes: int
    three_first: int
    three_flags: int
    whole: int
    column: int


HEADER = struct.Struct(f"<{len(Site._fields)}I")
ANSWER = struct.Struct("<6I")
SPAN = HEADER.size + ANSWER.size * len(METHODS)


class Earliest:
    """Keep the first physical witness, independently of its frequency."""

    def __init__(self, source: Path) -> None:
        """Search the posting lists using the compact spelling IDs."""
        self.index = Index(source / "links" / "index")
        self.sites: dict[Words, int] = {}

    def first(self, key: Words) -> int:
        """Recover the earliest member at the full matching width."""
        n = len(key)
        sites = self.index.witnesses(key, min(n, 3))
        if n <= 3:
            return min(sites)
        for p in sites:
            if p >= n + 1 and tuple(self.index.text[p - n + 1 : p + 1]) == key:
                return p
        raise ValueError("A witnessed suffix has no site")

    def choose(self, e: Evidence) -> Decision:
        """Use the greatest width with any witness, then follow its first occurrence."""
        if not e.one.width:
            return Decision((), "abstain")
        key = e.prompt[-e.one.width :]
        if key not in self.sites:
            self.sites[key] = self.first(key)
        p = self.sites[key]
        return Decision(short(tuple(self.index.text[p + 1 : p + 7])), "earliest", p)


def status(e: Evidence, kind: str) -> int:
    """Record movement, permission, boundary, other page and other occupant."""
    ballot = e.ballots.get(kind)
    if not ballot or not ballot[11] & 1:
        return 0
    start, joined = bool(ballot[8] & 1), bool(ballot[8] & 2)
    boundary = (start and joined) or (ballot[5] == ballot[6] and (start or joined))
    if ballot[35] != int(boundary or ballot[33] == 3):
        raise ValueError("Different transfer permission")
    return 1 + 2 * ballot[35] + 4 * boundary + 8 * ballot[33]


def reduced(r: Decisions, q: Prompt, e: Evidence, name: str) -> Decision:
    """Skip joint placements alone, retaining the default and all other proposals."""
    if not name.startswith("no_joint"):
        return r.decide(e, name, q.earlier)
    if r.skip:
        raise ValueError("Unexpected nested omission")
    r.skip = frozenset({"joint"})
    try:
        return r.decide(e, name.replace("no_joint", "text"), q.earlier)
    finally:
        r.skip = frozenset()


def observation(n: int, e: Evidence) -> Site:
    """Issue counts and flags independently of the reply word numbers."""
    a, b = e.one, e.three
    return Site(
        n,
        a.width,
        a.sites,
        a.pages,
        a.votes,
        a.first_votes,
        a.flags,
        b.width,
        b.sites,
        b.pages,
        b.votes,
        b.first_votes,
        b.flags,
        status(e, "one"),
        status(e, "one_col"),
    )


def encode(reply: Words) -> bytes:
    """Keep abstention distinct from a predicted End."""
    if len(reply) > 6 or (reply and len(reply) < 6 and reply[-1]) or 0 in reply[:-1]:
        raise ValueError("Invalid reply")
    return ANSWER.pack(*(reply + (0,) * (6 - len(reply)) if reply else (MISSING,) * 6))


def decode(word: Words) -> Words:
    """Restore a reply ending at the first proposed End, or an empty refusal."""
    if word == (MISSING,) * 6:
        return ()
    if MISSING in word or (0 in word and any(word[word.index(0) :])):
        raise ValueError("Damaged answer")
    return short(word)


def rows(path: Path) -> Iterator[tuple[Site, dict[str, Words]]]:
    """Read exactly one record per request, in request order."""
    n = -1
    with path.open("rb") as f:
        while data := f.read(SPAN):
            site = Site(*HEADER.unpack_from(data))
            if site.n <= n or len(data) != SPAN:
                raise ValueError("Malformed request order")
            n = site.n
            fields = ANSWER.iter_unpack(data[HEADER.size :])
            yield (
                site,
                {k: decode(words) for k, words in zip(METHODS, fields, strict=True)},
            )


def issue(source: Path, ordinary: Names, base: Path, split: str, out: Path) -> None:
    """Only forward the translated prefix and earlier paragraphs to the reader."""
    first = Earliest(source)
    with Decisions(prepared=source) as r, out.open("wb") as f:
        alias = Renumber(Surface(base / "prose" / split, ordinary), r.names)
        for o in read(sample(base, split)):
            q = alias.show(o)
            e = r.inspect(q.prefix)
            f.write(HEADER.pack(*observation(o.n, e)))
            for k in METHODS:
                d = first.choose(e) if k == "earliest" else reduced(r, q, e, k)
                f.write(encode(alias.original(d.reply)))


def run(base: Path, split: str) -> None:
    """Seal the full panel before opening reference words or scoring tables."""
    dest = root(base) / split
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest) as tmp:
        work = Path(tmp)
        for tag in SMALL:
            ordinary = Names(training(base, tag))
            for trial in ARMS:
                source = (
                    folder(base) / "compact" / tag
                    if trial == "once"
                    else root(base) / tag / trial
                )
                issue(source, ordinary, base, split, work / f"{tag}.{trial}")
                print(tag, trial, "written", flush=True)
        paths = sorted(work.glob("*.?*"))
        if len(paths) != len(SMALL) * len(ARMS):
            raise ValueError("Wrong number of panels")
        publish(paths, dest)
        stamp([dest / p.name for p in paths], work / "issued.sha256")
        publish([work / "issued.sha256"], dest)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=("dev", "test"))
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    if args.pilot and args.split == "test":
        p.error("No pilot test")
    run(home(pilot=args.pilot), args.split)
