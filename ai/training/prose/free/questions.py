"""Supply only the visible paragraphs. Give new spellings arbitrary fresh IDs."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.sample import Opening
    from ai.training.prose.live.names import Names, Words


class Prompt(NamedTuple):
    """Only supplied text, with no articles referenced by title or number."""

    earlier: tuple[Words, ...]
    prefix: Words


class Surface:
    """Keep the original development/test IDs only on disk, outside the writer."""

    def __init__(self, folder: Path, names: Names) -> None:
        """Read the text. The only operation on unknown spellings is lookup."""
        self.words = memoryview(mapped(folder / "text")).cast("I")
        self.starts = memoryview(mapped(folder / "starts")).cast("I")
        self.pages = memoryview(mapped(folder / "pages")).cast("I")
        self.new = (folder / "new").read_text(encoding="utf-8").splitlines()
        self.names = names
        self.inward: dict[int, int] = {}
        self.outward: dict[int, int] = {}

    def visible(self, start: int, end: int) -> Words:
        """Assign a new ID only on encountering the spelling in a permitted span."""
        out = []
        threshold = self.names.known
        for w in self.words[start:end]:
            if not w:
                raise ValueError("Unexpected End")
            if w >= threshold:
                if w not in self.inward:
                    t = self.names.number(self.new[w - threshold])
                    if t < threshold or t in self.outward:
                        raise ValueError("Non-unique additional spelling")
                    self.inward[w] = t
                    self.outward[t] = w
                out.append(self.inward[w])
                continue
            out.append(w)
        return tuple(out)

    def original(self, words: Words) -> Words:
        """Convert the answer to original evaluation IDs after issuing it."""
        return tuple(self.outward[w] if w >= self.names.known else w for w in words)

    def show(self, o: Opening) -> Prompt:
        """Supply preceding rows and the specified number of positions."""
        k = o.row
        cut = self.starts[k] + o.cut
        if (
            self.pages[k] != o.page
            or o.n != cut - k - 3
            or o.cut < 1
            or cut >= self.starts[k + 1]
        ):
            raise ValueError("Invalid opening")
        while k > 0 and self.pages[k - 1] == o.page:
            k -= 1
        earlier = tuple(
            self.visible(self.starts[r], self.starts[r + 1] - 1)
            for r in range(k, o.row)
        )
        return Prompt(earlier, self.visible(self.starts[o.row], cut))
