"""Write from visible prompts only. Compare with the induction after all drafts exist."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.prose.combined.chains import adaptive
from ai.training.prose.combined.chains.run import parse, records
from ai.training.prose.combined.chains.verify import References, Replay, Start
from ai.training.prose.combined.live import selected
from ai.training.prose.live.engine import Reader
from ai.training.prose.live.write import Length, write

if TYPE_CHECKING:
    from ai.training.prose.combined.chains.run import Case
    from ai.training.prose.live.engine import Decision, Evidence
    from ai.training.prose.live.names import Words


class Writer(Reader):
    """Expose one extra repetition control, using the same free writer."""

    def __init__(self, *, pilot: bool) -> None:
        """Share identical observations between writers at the same opening."""
        super().__init__(pilot=pilot)
        self.observations: dict[Words, Evidence] = {}
        self.answers: dict[tuple[Words, str], Decision] = {}
        self.earlier: tuple[Words, ...] = ()

    @override
    def inspect(self, prompt: Words) -> Evidence:
        """Cache only complete, identical visible inputs."""
        if prompt not in self.observations:
            self.observations[prompt] = super().inspect(prompt)
        return self.observations[prompt]

    @override
    def decide(
        self, e: Evidence, rule: str, earlier: tuple[Words, ...] = ()
    ) -> Decision:
        """Reuse identical answers only for exactly the same supplied text."""
        if earlier is not self.earlier:
            self.earlier = earlier
            self.answers.clear()
        key = (e.prompt, rule)
        if key not in self.answers:
            self.answers[key] = self._choice(e, rule, earlier)
        return self.answers[key]

    def _choice(self, e: Evidence, rule: str, earlier: tuple[Words, ...]) -> Decision:
        """Discard an exact repeat of the last six in the guarded comparison."""
        if rule.startswith("guarded"):
            prior = super().decide(e, rule.replace("guarded", "history"), earlier)
            if len(e.prompt) >= 6 and prior.reply == e.prompt[-6:]:
                return self.literal(e, rule.replace("guarded", "one"))
            return prior
        return super().decide(e, rule, earlier)


class Translation:
    """Translate previously unseen spellings to the live writer's own numbers."""

    def __init__(self, data: Case, reader: Reader) -> None:
        """Use the shared spelling file only to read the words in supplied passages."""
        self.names = reader.names
        self.words = (data.text / "new").read_text(encoding="utf-8").splitlines()
        self.back: dict[int, int] = {}

    def visible(self, source: Words) -> Words:
        """Look up only the current prefix and previous paragraphs."""
        result: list[int] = []
        for w in source:
            if w < self.names.known:
                result.append(w)
            else:
                fresh = self.names.number(self.words[w - self.names.known])
                if fresh < self.names.known or self.back.setdefault(fresh, w) != w:
                    raise ValueError("Changed spelling identity")
                result.append(fresh)
        return tuple(result)

    def original(self, reply: Words) -> Words:
        """Restore the exact source ID only after generation."""
        return tuple(self.back[w] if w >= self.names.known else w for w in reply)


def rule(name: str, *, pilot: bool) -> str:
    """Translate the study labels into free writer options."""
    method, voice, _ = name.split("_")
    suffix = "_col" if voice == "column" else ""
    if method == "strong":
        if pilot:
            return "short_one" + suffix
        return selected()["next" if suffix else "six"]
    return method + suffix


class Prompt(NamedTuple):
    """A request selected before the writer sees it."""

    number: int
    why: str
    limit: int


def openings(data: Case) -> list[Prompt]:
    """Select a fixed phase sample, then add long and short test cases separately."""
    chosen: dict[int, Prompt] = {}
    short: Prompt | None = None
    every = 2357 if data.pilot else 32771 * 31
    for row in records(data.out / "sample.tsv"):
        n = int(row["number"])
        if n % every == 17:
            chosen[n] = Prompt(n, "fixed", 24)
        if not short and row["combined_whole_6"] in {"1.4", "2.4", "3.4", "4.4", "5.4"}:
            short = Prompt(n, "early_correct", 24)
    if short:
        chosen.setdefault(short.number, short)
    for row in records(data.out / "longest.tsv"):
        if (
            row["writer"] in {"combined_whole_6", "combined_column_1"}
            and row["scope"] in {"any", "clear", "absent"}
            and row["request"] != "-"
        ):
            n = int(row["request"])
            chosen.setdefault(n, Prompt(n, row["scope"], 120))
    return list(chosen.values())


class Written(NamedTuple):
    """One draft. The replies include any explicit End and abstention."""

    number: int
    why: str
    limit: int
    route: str
    stop: str
    replies: list[Words]

    @classmethod
    def load(cls, row: str) -> Written:
        """Restore a saved draft after writing."""
        n, why, limit, route, stop, answers = json.loads(row)
        return cls(n, why, limit, route, stop, [tuple(a) for a in answers])


class Visible(NamedTuple):
    """Exactly the positions offered to the live reader."""

    prompt: Words
    earlier: tuple[Words, ...]


def generate(
    reader: Writer,
    ids: Translation,
    p: Prompt,
    route: str,
    visible: Visible,
) -> Written:
    """Save fixed proposals or adaptive commitments before comparison."""
    prompt, earlier = visible
    if route.endswith(("_1", "_6")):
        draft = write(
            reader,
            prompt,
            rule(route, pilot=reader.pilot),
            earlier=earlier,
            length=Length(p.limit, int(route[-1])),
        )
        replies = [ids.original(step.decision.reply) for step in draft.steps]
        return Written(p.number, p.why, p.limit, route, draft.stop, replies)
    other = adaptive.write(reader, prompt, route, earlier=earlier, limit=p.limit)
    return Written(
        p.number,
        p.why,
        p.limit,
        route,
        other.stop,
        [ids.original(x) for x in other.actions],
    )


def issue(data: Case, out: Path) -> None:
    """Write all drafts with no target, stopping information or scores."""
    positions = References(data)
    cases = openings(data)
    routes = [
        row["writer"]
        for tab in ("runs.tsv", "adaptive.tsv")
        for row in records(data.out / tab)
        if row["h"] == "1"
    ]
    with Writer(pilot=data.pilot) as reader, out.open("w", encoding="utf-8") as dest:
        ids = Translation(data, reader)
        for p in cases:
            reader.observations.clear()
            reader.answers.clear()
            start = positions.locate(p.number)
            earlier = tuple(ids.visible(x) for x in positions.earlier(start))
            prompt = ids.visible(positions.prefix(start))
            for route in routes:
                line = generate(reader, ids, p, route, Visible(prompt, earlier))
                print(json.dumps(line), file=dest)
    print(
        "Issued",
        len(cases) * len(routes),
        "complete drafts at",
        len(cases),
        "openings",
        flush=True,
    )


class Count(NamedTuple):
    """Consecutive real matches, first event and number of comparable decisions."""

    real: int
    reason: int
    checked: int


def compare(replay: Replay, draft: Written) -> Count:
    """Stop using ledger answers at the first error. Check all offers up to that point."""
    start = replay.ref.locate(draft.number)
    given = replay.ref.future(start)
    writer, form = draft.route.split("_", 1)
    pending: Words = ()
    i = 0
    for count, answer in enumerate(draft.replies, 1):
        next_start = Start(start.n + i, start.row, start.visible + i)
        if draft.route.endswith(("_1", "_6")):
            voice, k = form.split("_")
            ledger = replay.answer(next_start, writer, voice)
            stride = int(k)
        else:
            whole = replay.answer(next_start, writer, "whole")
            column = replay.answer(next_start, writer, "column")
            ledger, pending = adaptive.choose(
                form, whole, column, pending, first=i == 0
            )
            stride = len(ledger)
        if answer != ledger:
            raise ValueError(
                f"At request {start.n}+{i} for {draft.route}, live {answer} differs from sealed {ledger}"
            )
        if not answer:
            return Count(i, 3, count)
        for w in answer[: min(stride, draft.limit - i)]:
            if w != given[i]:
                return Count(i, 1 if w == 0 else 2 if given[i] == 0 else 0, count)
            if w == 0:
                return Count(i, 4, count)
            i += 1
    if draft.stop != "limit" or i != draft.limit:
        raise ValueError("Unexplained end of draft")
    return Count(i, 5, len(draft.replies))


def columns(outputs: Path) -> None:
    """Compare the two strides even after a mismatch, using actual free drafts."""
    trajectories: dict[tuple[int, str], tuple[Words, str]] = {}
    with outputs.open(encoding="utf-8") as source:
        for row in source:
            draft = Written.load(row)
            if not draft.route.endswith(("_1", "_6")):
                continue
            method, voice, stride = draft.route.split("_")
            if method in {"one", "history"} and voice == "column":
                words = tuple(w for a in draft.replies for w in a[: int(stride)])[
                    : draft.limit
                ]
                key = (draft.number, method)
                if key in trajectories:
                    if trajectories.pop(key) != (words, draft.stop):
                        raise ValueError(
                            f"Reopening a column changed the free path at {key}"
                        )
                else:
                    trajectories[key] = (words, draft.stop)
    if trajectories:
        raise ValueError("Incomplete free comparisons")


def verify(data: Case, outputs: Path, dest: Path) -> None:
    """Check all runs through the limit, plus one early stop and a second commitment."""
    replay = Replay(data)
    total = comparable = extended = stopped = 0
    with (
        outputs.open(encoding="utf-8") as source,
        dest.open("w", encoding="utf-8", newline="") as report,
    ):
        writer = csv.writer(report, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "number",
                "group",
                "route",
                "limit",
                "stop",
                "moves",
                "matched",
                "reason",
                "compared",
            )
        )
        for row in source:
            draft = Written.load(row)
            observed = compare(replay, draft)
            start = replay.ref.locate(draft.number)
            scorer = (
                replay.score if draft.route.endswith(("_1", "_6")) else replay.adaptive
            )
            expected = scorer(start, draft.route, replay.ref.future(start))
            if (observed.real, observed.reason) != (
                min(draft.limit, expected.real),
                5 if expected.real >= draft.limit else expected.reason,
            ):
                raise ValueError(
                    f"At {draft.number} in {draft.route} got {observed}, expected {expected}"
                )
            total += 1
            comparable += observed.checked
            if draft.route == "combined_whole_6":
                extended += observed.real >= 12
                stopped += 0 < observed.real < 6 and observed.reason == 4
            writer.writerow(
                (
                    draft.number,
                    draft.why,
                    draft.route,
                    draft.limit,
                    draft.stop,
                    len(draft.replies),
                    *observed,
                )
            )
    if not extended or not stopped:
        raise ValueError("The live checks missed an early End or a long commitment")
    print("Checked", comparable, "on-prefix decisions from", total, "free drafts")


def live(data: Case) -> None:
    """Finish all writing before reading any reference continuation."""
    with TemporaryDirectory(dir=data.out) as tmp:
        stage = Path(tmp)
        answers = stage / "generated.jsonl"
        report = stage / "live.tsv"
        issue(data, answers)
        columns(answers)
        verify(data, answers, report)
        for f in (answers, report):
            f.replace(data.out / f.name)


if __name__ == "__main__":
    live(parse(__doc__))
