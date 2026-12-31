"""Complete a supplied prefix from observed positions. The reader has no evaluation data."""

from __future__ import annotations

import json
import subprocess
from bisect import bisect_right
from contextlib import ExitStack
from dataclasses import dataclass
from functools import cached_property
from typing import TYPE_CHECKING, NamedTuple, Self

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.combined import live as combined
from ai.training.prose.combined.agreement import live as corroboration
from ai.training.prose.history import extras
from ai.training.prose.history import live as history
from ai.training.prose.live.names import Names
from ai.training.prose.partners.agreement_reader import Reader as Agreement
from ai.training.prose.partners.reader import Reader as Partners
from ai.training.prose.prepare import DATA, HERE
from ai.training.prose.returns.fixed.live import Check
from ai.training.prose.returns.shorter.live import Check as Shorter
from ai.training.prose.run import compile_program, home

if TYPE_CHECKING:
    from pathlib import Path
    from types import TracebackType
    from typing import TypedDict

    from ai.training.prose.live.names import Words

    class Packet(TypedDict):
        """Literal and transfer ballots returned for one prefix."""

        origins: dict[str, int]
        witnesses: list[int]
        one: list[list[int]]
        three: list[list[int]]


JOINT_RULES = ("rare", "gap", "joint", "rare_col", "gap_col", "joint_col")


class Literal(NamedTuple):
    """A row of the common literal table, with ties in the last field."""

    width: int
    sites: int
    pages: int
    whole: int
    votes: int
    column: int
    first_votes: int
    flags: int


def short(words: Words) -> Words:
    """Show the first End only."""
    return words[: words.index(0) + 1] if 0 in words else words


class Decision(NamedTuple):
    """One decision. A blank reply indicates abstention and (0,) an immediate End."""

    reply: Words
    via: str
    origin: int = 0
    details: str = ""


@dataclass(frozen=True, slots=True)
class Evidence:
    """Visible input, original training ballots and any competing returns."""

    prompt: Words
    origins: dict[str, int]
    one: Literal
    three: Literal
    ballots: dict[str, list[int]]
    witnesses: Words

    def width(self, support: str) -> int:
        """Look up the training width used by an article comparison."""
        return {"one": self.one, "three": self.three}[
            support.removesuffix("_col")
        ].width


def _cached_program(name: str, base: Path) -> Path:
    # The wrapper is for use in a local training workspace. Refresh after a
    # source edit, including shared headers outside the command directory.
    path = base / "prose" / name
    if path.is_file():
        built = path.stat().st_mtime_ns
        if (HERE / (name + ".cpp")).stat().st_mtime_ns <= built and all(
            p.stat().st_mtime_ns <= built for p in HERE.rglob("*.hpp")
        ):
            return path
    return compile_program(name, base)


class Console:
    """Keep each training reader open across many requests."""

    def __init__(self, stack: ExitStack, binary: Path, *args: Path) -> None:
        """Launch one line-oriented program. Error messages stay on stderr."""
        self.program = stack.enter_context(
            subprocess.Popen(
                [binary, *args],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
            )
        )

    def ask(self, query: str) -> str:
        """Read one reply, checking for a premature writer exit."""
        source, output = self.program.stdin, self.program.stdout
        if source is None or output is None:
            raise RuntimeError("Missing writer pipes")
        source.write(query + "\n")
        source.flush()
        reply = output.readline()
        if not reply:
            raise RuntimeError(f"Writer exited with code {self.program.wait()}")
        return reply


class Sources:
    """Look up training article names only for the optional explanation."""

    def __init__(self, base: Path) -> None:
        """Use byte offsets supplied with the full corpus or count short pilot rows."""
        folder = base / "links"
        self.starts = memoryview(mapped(folder / "index" / "starts")).cast("I")
        self.pages = memoryview(mapped(base / "prose" / "train" / "pages")).cast("I")
        self.own = (folder / "files").is_file()
        self.data = mapped(folder / "train.pages")
        idx = folder / "train.pages.idx"
        if idx.exists():
            self.offsets = memoryview(mapped(idx)).cast("Q")
        else:
            ends = [0]
            with (folder / "train.pages").open("rb") as f:
                for line in f:
                    ends.append(ends[-1] + len(line))
            self.offsets = ends
        if self.offsets[-1] != len(self.data):
            raise ValueError("Invalid page offsets")

    def locate(self, origin: int) -> str:
        """Give a zero-based row and token plus the exact training revision."""
        row = bisect_right(self.starts, origin) - 1
        if row < 0 or row >= len(self.pages) or origin >= self.starts[row + 1] - 1:
            raise ValueError("Origin outside a training paragraph")
        page = self.pages[row]
        a, b = self.offsets[page : page + 2]
        record = self.data[a:b].decode().split("\t")
        if not int(record[4]) <= row < int(record[5]):
            raise ValueError("Training origin and page disagree")
        if self.own:
            return f"file {page + 1}, row {row}, token {origin - self.starts[row]}"
        return (
            f"{record[6]} (row {row}, token {origin - self.starts[row]}) "
            f"https://en.wikipedia.org/w/index.php?oldid={record[1]}"
        )


def numbers(words: Words) -> str:
    """Send only visible IDs to the writer."""
    return " ".join(map(str, words))


class Reader:
    """Expose the same decisions used in batch experiments at arbitrary prefixes."""

    def __init__(self, *, pilot: bool = False, prepared: Path | None = None) -> None:
        """No request ledger, source article label or held-out outcome is needed."""
        if pilot and prepared is not None:
            raise ValueError("Choose one training source")
        self.base = prepared or home(pilot=pilot)
        self.stack = ExitStack()
        self.names = Names(self.base)
        self.text = memoryview(mapped(self.base / "links" / "index" / "text")).cast("I")
        self.counts = memoryview(mapped(self.base / "links" / "index" / "counts")).cast(
            "I"
        )
        self.pilot = pilot
        self.last_extra: tuple[Evidence, tuple[Words, ...], dict[str, Words]] | None = (
            None
        )
        self.last_joint: tuple[Evidence, tuple[int, ...]] | None = None
        self.reader = Console(
            self.stack, _cached_program("live/inspect", self.base), self.base
        )

    def __enter__(self) -> Self:
        """Keep repeated prompts in one process."""
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Close the input pipes so child processes exit cleanly."""
        self.stack.close()

    @cached_property
    def sources(self) -> Sources:
        """Only used when a reader requests a trace."""
        return Sources(self.base)

    @cached_property
    def partners(self) -> Partners:
        """Load independent positions only if requested."""
        return Partners(self.base)

    @cached_property
    def agreement(self) -> Agreement:
        """Use the stricter first-column comparison."""
        return Agreement(self.base)

    @cached_property
    def opening(self) -> Console:
        """Load the first-Collection experiment only if requested."""
        args = [DATA / "opening" / "pilot"] if self.pilot else []
        return Console(
            self.stack, _cached_program("opening/live", self.base), self.base, *args
        )

    def inspect(self, prompt: Words) -> Evidence:
        """Count all witnesses. Every decision here is a function of the prompt."""
        if not prompt or min(prompt) <= 0 or max(prompt) >= len(self.names.letters):
            raise ValueError("Supply at least one visible token and no End")
        packet: Packet = json.loads(self.reader.ask(numbers(prompt)))
        ballots: dict[str, list[int]] = {}
        for kind, rows in (("one", packet["one"]), ("three", packet["three"])):
            if len(rows) == 3:
                ballots[kind], ballots[kind + "_col"] = rows[1:]
            elif len(rows) != 1:
                raise ValueError("Incomplete ballots")
        return Evidence(
            prompt,
            packet["origins"],
            Literal(*packet["one"][0]),
            Literal(*packet["three"][0]),
            ballots,
            tuple(packet["witnesses"]),
        )

    def literal(self, e: Evidence, rule: str) -> Decision:
        """Read from the winning training site, with no words crossing End."""
        if rule not in e.origins:
            raise ValueError(
                f"Unknown rule {rule!r}. Literal options include {', '.join(e.origins)}"
            )
        p = e.origins[rule]
        if not p:
            return Decision((), "abstain")
        return Decision(short(tuple(self.text[p + 1 : p + 7])), rule, p)

    @cached_property
    def placement(self) -> Check:
        """Look for the limiting case in which Y goes with its neighbors."""
        return Check(self.base)

    def _fixed(self, e: Evidence, *, whole: bool) -> Decision:
        other = self._return(e, "return" if whole else "return_col")
        if not other.via.startswith("return"):
            return other
        counts = self.placement.count(
            e.prompt, e.ballots["one" if whole else "one_col"]
        )
        if counts.retain():
            p = other.origin
            return Decision(
                short(tuple(self.text[p + 1 : p + 7])),
                "fixed",
                p,
                f"keep donor, {counts.summary()}",
            )
        return other._replace(details=other.details + ", " + counts.summary())

    def _return(self, e: Evidence, rule: str) -> Decision:
        method = (
            rule.replace("return", "one")
            .replace("supported", "three")
            .replace("confirmed", "one")
        )
        ballot = e.ballots.get(method)
        if ballot and ballot[11] & 1:
            if rule.startswith("confirmed") and not ballot[35]:
                return self.literal(e, method)
            p, x, y, left, right, w, v, h, flags, n, count, state = ballot[:12]
            details = (
                f"move {self.names.show(e.prompt[x : x + w])!r} from [{x},{x + w}) "
                f"in place of {self.names.show(self.text[y : y + v])!r} at +{h + 1}, "
                f"agreement left {left} right {right}, Start {bool(flags & 1)}, "
                f"whole gap {bool(flags & 2)}, final support {count}/{n}, "
                f"tie {bool(state & 2)}, ambiguous {bool(state & 4)}"
            )
            if rule.startswith("confirmed"):
                details += (
                    f", placement support {ballot[32]}, "
                    f"distinct replacements on separate pages {ballot[33] == 3}"
                )
            return Decision(short(tuple(ballot[12:18])), rule, p, details)
        return self.literal(e, "one_col" if method.endswith("_col") else "one")

    def _opening(self, e: Evidence, *, whole: bool) -> Decision:
        bits = "".join(str(self.names.letters[i]) for i in e.prompt[:5])
        packet = self.opening.ask(
            f"{e.one.width} {len(e.prompt)} {bits} {numbers(e.prompt)}"
        )
        record = list(map(int, packet.split()))
        if record != [0] and len(record) != 28:
            raise ValueError("Invalid opening decision")
        if record != [0] and record[0 if whole else 16]:
            extent, w, b, c = record[1:5]
            h, support, tie, p, v, *chosen = record[5:16] if whole else record[17:]
            details = (
                f"opening width {w} against {v}, alignment {b}, {c}, total {extent}, "
                f"support {support}, tie {bool(tie)}, "
                + (f"return at +{h + 1}" if h < 6 else "no return")
            )
            return Decision(
                short(tuple(chosen)), "opening" if whole else "opening_col", p, details
            )
        return self.literal(e, "one" if whole else "one_col")

    def _history(
        self, e: Evidence, earlier: tuple[Words, ...], *, whole: bool
    ) -> Decision:
        fallback = history.SIX_FALLBACK if whole else history.FALLBACK
        literal = fallback if whole else fallback.removesuffix("_col") + "_col"
        d = self.literal(e, literal)
        previous = history.complete(
            e.prompt, earlier, e.width(fallback), d.reply, whole=whole
        )
        if previous.position is None:
            return d
        return Decision(
            short(previous.reply),
            previous.source,
            0,
            f"width {previous.width}, paragraph {previous.paragraph}, "
            f"token {previous.position}, {previous.witnesses} witnesses",
        )

    @cached_property
    def joint(self) -> Console:
        """Load the optional searches with several fixed positions."""
        return Console(self.stack, _cached_program("live/joint", self.base), self.base)

    def _joint(self, e: Evidence, rule: str) -> Decision:
        if self.last_joint is None or self.last_joint[0] is not e:
            packet = self.joint.ask(numbers((*e.one, *e.prompt)))
            fields = tuple(map(int, packet.split()))
            if len(fields) != len(JOINT_RULES):
                raise ValueError("Incomplete joint votes")
            self.last_joint = e, fields
        fields = self.last_joint[1]
        p = fields[JOINT_RULES.index(rule)]
        if not p:
            return self.literal(e, "one_col" if rule.endswith("_col") else "one")
        joint = 3 if rule.endswith("_col") else 0
        rare, gap = fields[joint : joint + 2]
        source = "both" if p == rare == gap else ("rare" if p == rare else "gap")
        return Decision(
            short(tuple(self.text[p : p + 6])), rule, p - 1, f"proposed by {source}"
        )

    @cached_property
    def shorter(self) -> Shorter:
        """Check returned occupants against shorter ending witnesses."""
        return Shorter(self.stack, self.base)

    def _elected(self, e: Evidence, earlier: tuple[Words, ...]) -> Decision:
        revised = extras.elected(
            e.prompt,
            earlier,
            e.one.column,
            e.witnesses,
            self.text,
            self.names.letters,
            self.counts,
        )
        if revised:
            return Decision(short(revised), extras.ELECTED)
        return self._other(e, "J-full", earlier)

    def _other(self, e: Evidence, rule: str, earlier: tuple[Words, ...]) -> Decision:
        if rule in corroboration.RULES:
            return corroboration.choose(self, e, earlier, rule)[0]
        if rule == extras.ELECTED:
            return self._elected(e, earlier)
        if rule == "shorter":
            return self.shorter.offer(e) or self._return(e, "confirmed")
        if rule in JOINT_RULES:
            return self._joint(e, rule)
        return self._column_or_literal(e, rule, earlier)

    def _column_or_literal(
        self, e: Evidence, rule: str, earlier: tuple[Words, ...]
    ) -> Decision:
        if rule in extras.LABELS:
            if (
                self.last_extra is None
                or self.last_extra[0] is not e
                or self.last_extra[1] is not earlier
            ):
                self.last_extra = (
                    e,
                    earlier,
                    extras.live(
                        e.prompt,
                        earlier,
                        e.one.column,
                        e.witnesses,
                        self.text,
                        self.names.letters,
                        self.counts,
                    ),
                )
            answer = self.last_extra[2].get(rule)
        elif rule == "partners":
            answer = self.partners.complete(e.prompt)
        elif rule in {"agreement", "unseen"}:
            answer = self.agreement.proposals(e.prompt).get(rule)
        else:
            return self.literal(e, rule)
        if answer is None:
            return self.literal(e, "one_col")
        return Decision(short(answer), rule)

    def decide(
        self, e: Evidence, rule: str, earlier: tuple[Words, ...] = ()
    ) -> Decision:
        """Choose among writers without looking at any withheld text."""
        whole = not rule.endswith("_col")
        family = rule.removesuffix("_col")
        if rule in combined.RULES:
            return combined.decide(self, e, earlier, rule)
        if family in {"return", "confirmed", "supported"}:
            return self._return(e, rule)
        if family == "fixed":
            return self._fixed(e, whole=whole)
        if family == "opening":
            return self._opening(e, whole=whole)
        if family == "history":
            return self._history(e, earlier, whole=whole)
        return self._other(e, rule, earlier)
