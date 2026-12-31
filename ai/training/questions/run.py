"""Transfer observed movements of words and their final letters to a new row."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.questions.discover import MIN_MOVE, PREFIX, VARIANTS
from ai.training.questions.panel import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.questions.panel import Words

MIN_LETTERS = 5
MIN_PAIR = 3


class Edit(NamedTuple):
    """The Mass after A in the statement, and those before and after it in the question."""

    x: str
    h: str
    y: str


def letter_edit(x: str, h: str, y: str) -> Edit | None:
    """Count endings when the first two or more letters agree."""
    common = 0
    for a, b in zip(x, y, strict=False):
        if a != b:
            break
        common += 1
    return Edit(x[common:], h, y[common:]) if common >= 2 else None


def material(path: Path) -> Iterator[tuple[Words, Edit, Words]]:
    """Read one change per retained Collection and shared ending."""
    with path.open(encoding="utf-8") as src:
        for line in src:
            opening, x, h, y, tail, _, _ = line.rstrip("\n").split("\t")
            yield tuple(opening.split()), Edit(x, h, y), tuple(tail.split())


def strongest(scores: Counter[str]) -> str:
    """Choose the most witnessed, then the alphabetically first."""
    return max(sorted(scores), key=scores.__getitem__, default="")


def best_changes(observed: dict[Edit, set[str]]) -> dict[str, str]:
    """Ask which first word has the most distinct spellings for a final deletion."""
    affected: dict[str, Counter[str]] = defaultdict(Counter)
    for (end, first, new), variations in observed.items():
        if end.isalpha() and not new and len(variations) >= MIN_LETTERS:
            affected[end][first] = len(variations)
    return {k: strongest(values) for k, values in affected.items()}


def leading(source: Words, edit: str) -> Words:
    """Carry any attached apostrophe-bound ending with the preceding word."""
    if not edit:
        return source
    if edit.startswith("'"):
        return (*source[:-1], source[-1] + edit)
    return (*source, edit)


class Observations:
    """Keep the exact exchanges and their shared word and letter positions."""

    def __init__(self, variant: str, *, folder: Path | None = None) -> None:
        """Record prefix and spelling witnesses from this training sample."""
        root = folder if folder is not None else WORK / variant
        self.moves: Counter[str] = Counter()
        self.adds: Counter[str] = Counter()
        self.changes: Counter[Edit] = Counter()
        self.attachments: dict[str, Counter[str]] = defaultdict(Counter)
        self.letters: dict[Edit, set[str]] = defaultdict(set)
        self.forward: dict[Words, Counter[Words]] = defaultdict(Counter)
        self.back: dict[Words, Counter[Words]] = defaultdict(Counter)
        self.folder = root
        self.swaps: dict[Words, set[str]] = defaultdict(set)
        self.condition: Counter[tuple[Edit, str]] = Counter()
        self.kept: Counter[tuple[str, str, str]] = Counter()
        for group, edit, tail in material(root / "alignments.tsv"):
            self.record(group, edit, tail)
        self.frequent = {k for k, n in self.moves.items() if n >= MIN_MOVE}
        self.openings = {g for g, movers in self.swaps.items() if len(movers) >= 2}
        self.mobile = {h for g in self.openings for h in self.swaps[g]}
        self.add = strongest(self.adds)
        self.suffixes = best_changes(self.letters)
        self.ends = set(self.suffixes.values())
        self.starts: dict[Words, tuple[int, int]] = {}
        self.usage: Counter[str] = Counter()
        self.before: Counter[str] = Counter()
        self.after: Counter[str] = Counter()
        self.locations(root)

    def record(self, group: Words, edit: Edit, tail: Words) -> None:
        """Retain both directions before comparing similar changes."""
        x, h, y = edit
        left = leading(group, x)
        right = leading((h, *group), y)
        self.forward[left][right] += 1
        self.back[right][left] += 1
        if not x and not y:
            self.adds[h] += 1
            if len(tail) >= 2:
                self.kept[(h, tail[0], tail[1])] += 1
        if x:
            self.condition[(edit, tail[0])] += 1
        if x == h and not y:
            self.moves[h] += 1
            self.swaps[group].add(h)
        if x.startswith("'") and not y:
            self.attachments[x][h] += 1
        if x and y and x.isalpha() and y.isalpha():
            self.changes[edit] += 1
            pattern = letter_edit(x, h, y)
            if pattern:
                self.letters[pattern].add(x)

    def locations(self, folder: Path) -> None:
        """Count first Collections and neighbors of Masses that moved."""
        with (folder / "starts.tsv").open(encoding="utf-8") as stream:
            for line in stream:
                start, n, k = line.split("\t")
                self.starts[tuple(start.split())] = (int(n), int(k))
        with (folder / "frequencies.tsv").open(encoding="utf-8") as stream:
            for line in stream:
                word, n, prev, after = line.split("\t")
                self.usage[word] = int(n)
                self.before[word] = int(prev)
                self.after[word] = int(after)

    def report(self) -> None:
        """Show the origins, exact movements and spelling changes that emerged."""
        print("Movement", self.moves.most_common(30))
        print("Shared movements", sorted(self.mobile))
        print("Added at Start", self.adds.most_common(10))
        print("Changes by distinct spelling")
        for (suffix, first, new), forms in sorted(
            self.letters.items(), key=lambda kv: (-len(kv[1]), kv[0])
        )[:20]:
            print(first, suffix, "->", new, len(forms))
        print("Most frequent addition", self.add, "final changes", self.suffixes)


def reciprocal(changes: Counter[Edit], heads: set[str], *, mutual: bool) -> set[Edit]:
    """Check maximal support in the two directions of each attested change."""
    left: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    right: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for (x, h, y), count in changes.items():
        if h in heads:
            left[(x, h)][y] += count
            right[(h, y)][x] += count
    return {
        edit
        for edit, count in changes.items()
        if edit.h in heads
        and count >= MIN_PAIR
        and strongest(left[(edit.x, edit.h)]) == edit.y
        and (not mutual or strongest(right[(edit.h, edit.y)]) == edit.x)
    }


def realign(table: Observations, extra: str) -> Counter[Edit]:
    """Count transfers from other statements after a change of origin."""
    changes: Counter[Edit] = Counter()
    with (table.folder / "expanded.tsv").open(encoding="utf-8") as src:
        for line in src:
            x, k, h, y, _, _ = line.split("\t")
            if x in table.mobile or y in table.mobile:
                continue
            if extra == "again" and k not in table.mobile:
                continue
            if extra == "same" and k != h:
                continue
            changes[Edit(x, h, y)] += 1
    return changes


class Transfer:
    """Select a boundary, then apply its witnessed movement or spelling change."""

    def __init__(
        self, observations: Observations, *, mutual: bool = True, extra: str = ""
    ) -> None:
        """Retain each strong correspondence in both directions."""
        self.table = observations
        self.match: dict[str, Edit] = {}
        self.inverse: dict[tuple[str, str], Edit] = {}
        self.retain(observations.changes, mutual=mutual)
        self.located: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.join: dict[str, Counter[str]] = defaultdict(Counter)
        if extra and extra != "attached":
            self.retain(realign(observations, extra), mutual=mutual)
        if extra in {"again", "attached", "same", "broad"}:
            with (self.table.folder / "attached.tsv").open(encoding="utf-8") as src:
                for line in src:
                    v, h, following, _, _ = line.split("\t")
                    self.located[(v, following)][h] += 1
                    self.join[v][h] += 1

    def retain(self, counts: Counter[Edit], *, mutual: bool) -> None:
        """Keep the strongest change before extending with a different source."""
        pairs = reciprocal(counts, self.table.ends, mutual=mutual)
        for edit in sorted(pairs, key=lambda e: (-counts[e], e)):
            if edit.x[:1] == edit.y[:1] or counts[edit] >= 10:
                self.match.setdefault(edit.x, edit)
                self.inverse.setdefault((edit.h, edit.y), edit)

    def joined(self, word: str, following: str) -> Edit | None:
        """Inspect the end of an opening word for an attached mobile Mass."""
        left, apostrophe, right = word.partition("'")
        if not left or not apostrophe or not right:
            return None
        suffix = apostrophe + right
        short = self.located.get((suffix, following))
        if short:
            return Edit(suffix, strongest(short), "")
        broad = self.join.get(suffix)
        if broad and sum(broad.values()) >= MIN_MOVE:
            return Edit(suffix, strongest(broad), "")
        counts = self.table.attachments.get(suffix, Counter())
        matches = Counter({h: n for h, n in counts.items() if h.endswith(right)})
        first = strongest(matches or counts)
        if not first or counts[first] < MIN_MOVE:
            return None
        return Edit(suffix, first, "")

    def shorten(self, word: str) -> Edit | None:
        """Prefer a witnessed spelling after removing a productive ending."""
        choices = []
        for suffix, first in self.table.suffixes.items():
            if word.endswith(suffix) and len(word) >= len(suffix) + 2:
                base = word.removesuffix(suffix)
                if self.table.after[base] > self.table.after[word] or (
                    len(base) >= 4 and self.table.usage[base]
                ):
                    choices.append(
                        (
                            self.table.after[base],
                            self.table.usage[base],
                            Edit(word, first, base),
                        )
                    )
        return max(choices)[-1] if choices else None

    def extend(self, first: str, word: str) -> Edit | None:
        """Compare observed spellings after appending each licensed ending."""
        options = []
        for suffix, head in self.table.suffixes.items():
            if head == first and self.table.usage[word + suffix]:
                options.append(
                    (self.table.usage[word + suffix], Edit(word + suffix, first, word))
                )
        return max(options)[1] if options else None

    def literal(self, words: Words) -> Words:
        """Apply the most witnessed complete change of opening to a new row."""
        ask = words[-1] == "."
        examples = self.table.forward if ask else self.table.back
        proposals: Counter[Words] = Counter()
        for i in range(1, min(PREFIX + 2, len(words) - 2) + 1):
            for target, count in examples.get(words[:i], Counter()).items():
                proposal = (*target, *words[i:-1], "?" if ask else ".")
                proposals[proposal] += count
        return max(sorted(proposals), key=proposals.__getitem__, default=())

    def cut(self, words: Words, mode: str, *, ask: bool) -> int:
        """Prefer an opening that has exchanged positions with two different Masses."""
        if mode == "first":
            return 1
        if mode != "ratio":
            for i in range(min(PREFIX, len(words) - 1), 0, -1):
                if words[:i] in self.table.openings:
                    return i
            if ask:
                return self.find(words, mode)
        return self.edge(words)

    def find(self, words: Words, mode: str) -> int:
        """Search for the earliest individual Mass that can shift the boundary."""
        options = []
        for i in range(1, len(words)):
            candidate = words[i]
            attached = self.joined(words[i - 1], candidate)
            if attached and (
                (attached.x, candidate) in self.located
                or self.table.condition[(attached, candidate)]
            ):
                return i
            if candidate in self.table.mobile or (
                candidate in self.match and mode not in {"move", "plain", "suffix"}
            ):
                return i
            if attached or (
                mode not in {"move", "plain", "exact"} and self.shorten(candidate)
            ):
                options.append(i)
        return options[0] if options else self.edge(words)

    def edge(self, words: Words) -> int:
        """Find the opening whose next position most often admits a mover."""
        choices = []
        for i in range(1, min(PREFIX, len(words) - 1) + 1):
            count, actual = self.table.starts.get(words[:i], (0, 0))
            if actual >= MIN_MOVE:
                choices.append((actual / count, -i))
        if choices:
            return -max(choices)[1]
        return 1

    def interpret(self, words: Words, p: int) -> Words:
        """Resolve competing movements using the first unchanged Mass after them."""
        if p >= len(words) - 1 or not self.table.add:
            return ()
        x, r = words[p : p + 2]
        move = self.table.condition[(Edit(x, x, ""), r)]
        same = self.table.kept[(self.table.add, x, r)]
        edit = self.match.get(x)
        other = self.table.condition[(edit, r)] if edit else 0
        if edit and other > max(same, move):
            return (edit.h, *words[:p], edit.y, *words[p + 1 :], "?")
        if same > move:
            return (self.table.add, *words, "?")
        return ()

    def ask(self, words: Words, mode: str) -> Words:
        """Write a question after selecting a movable Mass in a statement."""
        p = self.cut(words, mode, ask=True)
        attached = self.joined(words[p - 1], words[p])
        if mode != "move" and attached:
            root = words[p - 1].removesuffix(attached.x)
            return (attached.h, *words[: p - 1], root, *words[p:], "?")
        x = words[p]
        if x in (self.table.frequent if mode == "raw" else self.table.mobile):
            if mode in {"joint", "exact", "first", "ratio", "raw"}:
                alternative = self.interpret(words, p)
                if alternative:
                    return alternative
            return (x, *words[:p], *words[p + 1 :], "?")
        if mode == "move":
            return ()
        changed = None
        if mode not in {"plain", "suffix"}:
            changed = self.match.get(x)
        if not changed and mode not in {"plain", "exact"}:
            changed = self.shorten(x)
        if changed:
            return (changed.h, *words[:p], changed.y, *words[p + 1 :], "?")
        return (self.table.add, *words, "?") if self.table.add else ()

    def placement(self, _h: str, rest: Words, mode: str, /) -> int:
        """Choose a return position for a moved question word."""
        return self.cut(rest, mode, ask=False)

    def tell(self, words: Words, mode: str) -> Words:
        """Put the first question Mass after a Collection or change the next spelling."""
        h = words[0]
        rest = words[1:]
        p = self.placement(h, rest, mode)
        if mode != "move" and h == self.table.add:
            return (*rest, ".")
        if mode not in {"move", "plain"} and h in self.table.ends:
            y = rest[p]
            changed = self.inverse.get((h, y)) if mode != "suffix" else None
            if not changed and mode != "exact":
                changed = self.extend(h, y)
            if changed:
                return (*rest[:p], changed.x, *rest[p + 1 :], ".")
        if h in (self.table.frequent if mode == "raw" else self.table.mobile):
            return (*rest[:p], h, *rest[p:], ".")
        return ()

    def rewrite(self, source: Words, mode: str = "joint") -> Words:
        """Change End, retaining ordinary punctuation spacing and folding case."""
        words = tuple(w.casefold() for w in source)
        if len(words) < 4 or words[-1] not in {".", "?"}:
            return ()
        new = "?" if words[-1] == "." else "."
        if mode == "end":
            return (*words[:-1], new)
        if mode == "swap":
            return (words[1], words[0], *words[2:-1], new)
        if mode == "literal":
            return self.literal(words)
        if new == "?":
            return self.ask(words[:-1], mode)
        return self.tell(words[:-1], mode)


METHODS = (
    "end",
    "swap",
    "literal",
    "move",
    "plain",
    "suffix",
    "exact",
    "direct",
    "joint",
    "first",
    "ratio",
    "raw",
)


def main() -> None:
    """Print the observations and compare changes for user-supplied rows."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=VARIANTS, default="full")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("sentences", nargs="*")
    args = parser.parse_args()
    table = Observations(args.variant)
    direct = Transfer(table)
    transfer = Transfer(table, extra="again")
    if args.details or not args.sentences:
        table.report()
        print("Direct exchanges", sorted(direct.match.values()))
        print(
            "Additional exchanges",
            sorted(set(transfer.match.values()) - set(direct.match.values())),
        )
    for sentence in args.sentences:
        words = tuple(tokenize(sentence).split())
        print(sentence)
        for mode in METHODS if args.details else ("joint",):
            print(mode, " ".join(direct.rewrite(words, mode)) or "—")
        print("again", " ".join(transfer.rewrite(words)) or "—")


if __name__ == "__main__":
    main()
