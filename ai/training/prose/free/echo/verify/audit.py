"""Verify all issued steps from the original openings, including failed interventions."""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.echo.verify.offers import Offer, order
from ai.training.prose.free.echo.verify.policy import (
    LIMIT,
    WRITERS,
    Ballot,
    choose,
    local,
    pairs,
    search,
)
from ai.training.prose.free.echo.verify.shared import Shared, compare
from ai.training.prose.live.engine import Reader

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.prose.free.echo.verify.offers import Rows, Words
    from ai.training.prose.free.echo.verify.policy import Observed, Verdict


class Computed(NamedTuple):
    """One independent ballot at a particular visible prefix."""

    counts: tuple[int, int, int]
    ballot: Ballot


class Prompt:
    """Separate the observed paragraphs from all later material."""

    def __init__(self, rows: Rows, known: int, letters: memoryview) -> None:
        """Assign unfamiliar spellings new IDs in reverse order for this prompt."""
        self.rows = rows
        self.known = known
        unknown = dict.fromkeys(x for row in rows for x in row if x >= known)
        self.fresh = {
            x: known + 2 * i + letters[x] for i, x in enumerate(reversed(unknown))
        }
        self.back = {y: x for x, y in self.fresh.items()}
        self.prior = tuple(self.translate(row) for row in rows[:-1])
        self.matches: dict[Words, Observed] = {}

    def translate(self, row: Words) -> Words:
        """Allow only IDs in training or this supplied article."""
        return tuple(x if x < self.known else self.fresh[x] for x in row)

    def restore(self, o: Offer) -> Offer:
        """Decode for comparison only after generating the ballot."""
        return o._replace(
            reply=tuple(x if x < self.known else self.back[x] for x in o.reply)
        )

    def next(self, reader: Reader, written: Words) -> Computed:
        """Build the complete independent ballot before testing any policy."""
        e = reader.inspect(self.translate(self.rows[-1] + written))
        offers = tuple(
            self.restore(o) for o in order(reader, e, self.prior, len(self.rows[-1]))
        )
        compare = tuple(pairs(written, o.reply) for o in offers)
        for tests in compare:
            for _, _, query in tests:
                if query not in self.matches:
                    self.matches[query] = local(self.rows, query)
        return Computed(
            (e.one.width, e.one.sites, e.one.pages),
            Ballot(offers, compare, self.matches),
        )


class Visible:
    """Read the prefix and earlier paragraphs by their recorded boundaries."""

    def __init__(self, reader: Reader, split: str) -> None:
        """Map the paragraph files, without reading scoring data."""
        folder = reader.base / "prose" / split
        self.text = memoryview(mapped(folder / "text")).cast("I")
        self.starts = memoryview(mapped(folder / "starts")).cast("I")
        self.pages = memoryview(mapped(folder / "pages")).cast("I")
        self.letters = memoryview(mapped(folder / "letters"))
        self.known = reader.names.known

    def get(self, n: int, page: int, row: int, cut: int) -> Prompt:
        """Take exactly the visible positions for this opening."""
        stop = self.starts[row] + cut
        if not (
            cut > 0
            and stop < self.starts[row + 1]
            and n == stop - row - 3
            and self.pages[row] == page
        ):
            raise ValueError("Invalid opening")
        rows = [tuple(self.text[self.starts[row] : stop])]
        for r in range(row - 1, -1, -1):
            if self.pages[r] != page:
                break
            rows.append(tuple(self.text[self.starts[r] : self.starts[r + 1] - 1]))
        return Prompt(tuple(reversed(rows)), self.known, self.letters)


class Case(NamedTuple):
    """One observed choice and all its possible offers."""

    n: int
    tag: str
    offset: int
    ballot: Ballot
    previous: frozenset[int]
    chosen: Offer
    log: str

    def check(self, training: dict[Words, Observed], totals: Counter[str]) -> None:
        """Verify the chosen words, the winning site and any rejection record."""
        v = choose(self.tag, self.ballot, self.previous, training)
        winner = self.ballot.choices[v.winner]
        if winner._replace(uses="") != self.chosen:
            raise ValueError((self.n, self.tag, self.offset, winner, self.chosen))
        event = self.describe(v, training) if v.cause else ""
        if event != self.log:
            raise ValueError((self.n, self.tag, self.offset, event, self.log))
        totals["steps"] += 1
        totals["drafts"] += int(self.offset == 0)
        totals["declines"] += int(bool(event))
        totals["rejected"] += v.rejected
        totals["exhausted"] += v.exhausted
        totals["changed"] += int(self.ballot.choices[0].reply != winner.reply)
        totals["pairs"] += len(self.ballot.repetitions[0]) if event else 0

    def describe(self, v: Verdict, training: dict[Words, Observed]) -> str:
        """Recover all fields in one line of the decline log."""
        before = self.ballot.choices[0]
        after = self.ballot.choices[v.winner]
        before_words = " ".join(map(str, before.reply))
        observations = " ".join(
            ",".join(map(str, hit)) for hit in self.ballot.evidence(0, training)
        )
        fields = (
            v.cause,
            v.rejected,
            v.exhausted,
            before.via,
            before.origin,
            before_words,
            int(before.reply != after.reply),
            after.via,
            observations,
        )
        return "\t".join(map(str, fields))


def declines(folder: Path) -> dict[tuple[int, str, int], str]:
    """Require one line at most for any writer making a particular decision."""
    answer = {}
    with (folder / "declines.tsv").open(encoding="ascii") as source:
        header = next(source).split()
        if header != [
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
        ]:
            raise ValueError("Unexpected decline header")
        for line in source:
            n, tag, k, entry = line.removesuffix("\n").split("\t", 3)
            key = (int(n), tag, int(k))
            if key in answer or not entry:
                raise ValueError("Duplicate or empty decline")
            answer[key] = entry
    return answer


def verify_files(folder: Path, source: Path) -> None:
    """Verify every file and exact agreement on the three original inputs."""

    def manifest(path: Path) -> dict[str, str]:
        lines = (path / "issued.sha256").read_text(encoding="ascii").splitlines()
        return {
            Path(name).name: digest
            for digest, name in (s.split("  ", 1) for s in lines)
        }

    signed = manifest(folder)
    before = manifest(source)
    for name in ["combined6.tsv", "combined6.steps.tsv", "openings.tsv"]:
        if before[name] != signed[name]:
            raise ValueError("Different baseline")
    expect = {"openings.tsv", "declines.tsv"}
    for tag in WRITERS:
        expect.update((f"{tag}.tsv", f"{tag}.steps.tsv"))
    if set(signed) != expect:
        raise ValueError("Incomplete ledger")
    for name, digest in signed.items():
        with (folder / name).open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                raise ValueError(name)


class Logs(NamedTuple):
    """One writer's commitments and complete drafts."""

    steps: TextIO
    final: TextIO

    def next(self, n: int, offset: int, counts: tuple[int, int, int]) -> Offer:
        """Check every logged field against the current decision."""
        label, k, via, p, width, n_sites, n_pages, used, text = (
            next(self.steps).removesuffix("\n").split("\t")
        )
        reply = tuple(map(int, text.split()))
        if (int(label), int(k), int(used)) != (n, offset, len(reply)) or counts != (
            int(width),
            int(n_sites),
            int(n_pages),
        ):
            raise ValueError("Wrong site, step count or evidence")
        if (
            0 in reply[:-1]
            or len(reply) > 6
            or (reply and reply[-1] and len(reply) != 6)
        ):
            raise ValueError("Invalid commitment")
        return Offer(via, int(p), reply)

    def finish(self, n: int, written: Words) -> None:
        """Track an explicit End even when it occurs at position 36."""
        if written and written[-1] == 0:
            stop = "End"
            words = written[:-1]
        else:
            stop = "limit" if len(written) == LIMIT else "abstain"
            words = written
        label, reason, text = next(self.final).removesuffix("\n").split("\t")
        if (int(label), reason, tuple(map(int, text.split()))) != (n, stop, words):
            raise ValueError("Wrong final draft")


class Replay:
    """Reuse a ballot only for identical supplied and written positions."""

    def __init__(self, reader: Reader, split: str) -> None:
        """Set aside only those decisions requiring the independent text scan."""
        self.vis = Visible(reader, split)
        self.reader = reader
        self.free = reader.base / "prose" / "free"
        self.split = split
        self.waiting: list[tuple[str, Case]] = []
        self.totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.addresses: dict[str, Counter[str]] = defaultdict(Counter)
        self.queries: set[Words] = set()

    def opening(
        self,
        address: tuple[int, int, int, int],
        panel: str,
        logs: dict[str, Logs],
        reasons: dict[tuple[int, str, int], str],
    ) -> None:
        """Check a whole draft at a time, allowing paths to diverge and reconverge."""
        n = address[0]
        q = self.vis.get(*address)
        cache: dict[Words, Computed] = {}
        for tag, log in logs.items():
            words: Words = ()
            origins: frozenset[int] = frozenset()
            while len(words) < LIMIT:
                k = len(words)
                if words not in cache:
                    cache[words] = q.next(self.reader, words)
                counts, ballot = cache[words]
                choice = log.next(n, k, counts)
                case = Case(
                    n, tag, k, ballot, origins, choice, reasons.pop((n, tag, k), "")
                )
                if any(ballot.repetitions):
                    self.waiting.append((panel, case))
                else:
                    case.check({}, self.totals[(panel, tag)])
                if not choice.reply:
                    break
                if choice.origin:
                    origins |= {choice.origin}
                words += choice.reply
                if not words[-1]:
                    break
            log.finish(n, words)
        self.queries.update(q.matches)
        self.addresses[panel].update(
            {
                "openings": 1,
                "prefixes": len(cache),
                "offers": sum(len(row.ballot.choices) for row in cache.values()),
                "unknowns": len(q.back),
                "intervals": len(q.matches),
            }
        )

    def panel(self, name: str) -> None:
        """Reconstruct a panel, reading only the questions and issued texts."""
        folder = self.free / "echo" / self.split / name
        verify_files(folder, self.free / self.split / name)
        reasons = declines(folder)
        with ExitStack() as box:

            def stream(file: str) -> TextIO:
                return box.enter_context((folder / file).open(encoding="ascii"))

            logs = {
                tag: Logs(stream(f"{tag}.steps.tsv"), stream(f"{tag}.tsv"))
                for tag in WRITERS
            }
            for line in stream("openings.tsv"):
                n, p, r, k = map(int, line.split())
                self.opening((n, p, r, k), name, logs, reasons)
            if reasons or any(f.read(1) for pair in logs.values() for f in pair):
                raise ValueError("Unconsumed records")

    def collect(self) -> None:
        """Take every offer before opening the order-based scanner."""
        for panel in ("move", "dispute", "random"):
            self.panel(panel)
            print(panel, "ballots ready", file=sys.stderr, flush=True)

    def verify(self, path: Path | None) -> None:
        """Check all pending decisions before publishing any totals."""
        training = search(self.reader.base / "links" / "index" / "text", self.queries)
        shared = Shared()
        for panel, case in self.waiting:
            case.check(training, self.totals[(panel, case.tag)])
            if case.tag == "combined6" and case.ballot.repetitions[0]:
                shared.observe(
                    panel, case.n, compare(case.ballot, case.previous, training)
                )
        if path is not None:
            shared.write(path)
        titles = (
            "drafts",
            "steps",
            "declines",
            "rejected",
            "exhausted",
            "changed",
            "pairs",
        )
        print("sample", "tag", *titles, sep="\t")
        for key, data in sorted(self.totals.items()):
            print(*key, *(data[name] for name in titles), sep="\t")
        for name, stats in sorted(self.addresses.items()):
            print(
                name,
                *(f"{key}={value}" for key, value in stats.items()),
                sep="\t",
                file=sys.stderr,
            )
        print("all", f"distinct_intervals={len(training)}", sep="\t", file=sys.stderr)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("part", choices=("pilot", "dev", "test"))
    args.add_argument("--shared", type=Path)
    config = args.parse_args()
    with Reader(pilot=config.part == "pilot") as reader:
        audit = Replay(reader, "dev" if config.part == "pilot" else config.part)
        audit.collect()
    audit.verify(config.shared)
