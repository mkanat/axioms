"""Independently validate the sealed whole-description answers and opportunities."""

from __future__ import annotations

from contextlib import ExitStack
from hashlib import file_digest
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

DATA = Path("tmp/symbols/descriptions")
HOUSE = DATA / "checks" / "reading"
HERE = Path(__file__).parent
EXPOSURE = ("train_description", "inside_description", "prose", "local")
HEADER = ("ordinal", "cut", *EXPOSURE, *("truth_" + name for name in EXPOSURE))


class Role(NamedTuple):
    """A reading role and its prediction path relative to the description study."""

    name: str
    directory: str = "write"
    stem: str = ""

    def file(self, split: str) -> Path:
        """Bind the dev-selected association to the current split."""
        return Path(self.directory) / f"{split}.{self.stem or self.name}.blank.tsv"


ROLES = (
    Role("shared"),
    Role("donor"),
    Role("repeated"),
    Role("selected"),
    Role("selected_raw"),
    Role("meaning", "meaning"),
    Role("meaning_raw", "meaning"),
)


class Proposal(NamedTuple):
    """Readers see the surface text only. Scoring also requires completion."""

    state: str
    text: str

    def complete(self) -> bool:
        """Count a nonempty explicit End as completed."""
        return self.state == "end" and bool(self.text)


class Article(NamedTuple):
    """One source paragraph, including pages without published descriptions."""

    index: int
    page: int
    qid: str
    text: str
    label: str
    methods: dict[str, Proposal]
    novel: bool
    status: str = "present"

    def key(self) -> str:
        """Avoid reusing an identified entity under two page IDs."""
        return self.qid if self.qid != "-" else f"p{self.page}"


def tokens(s: str) -> str:
    """Require the common tokenization with one space between tokens."""
    if s != " ".join(s.split()):
        raise ValueError("Expected tokens separated by single spaces")
    return s


def answer(line: str, index: int) -> Proposal:
    """Require a zero-cut answer in the original article order."""
    n, cut, state, text = line.removesuffix("\n").split("\t")
    if n != str(index) or cut != "0":
        raise ValueError(f"Unexpected answer at request {index}")
    if state not in {"end", "limit", "pass"} or (state == "pass" and text):
        raise ValueError(f"Invalid answer state at request {index}")
    return Proposal(state, tokens(text).casefold())


def inside(needle: str, source: str) -> bool:
    """Check contiguous positions including the first or last token."""
    return bool(needle) and " " + needle + " " in " " + source + " "


def unfamiliar(line: str, article: Article, role: str = "repeated") -> bool:
    """Check visible local exposure independently, plus article and field order."""
    n, cut, *data = map(int, line.split("\t"))
    if n != article.index or cut or len(data) != 2 * len(EXPOSURE):
        raise ValueError("Mismatched exposure record")
    r = article.methods[role]
    for i, t in enumerate((r.text, article.label)):
        k = i * len(EXPOSURE)
        count, desc, prose, local = data[k : k + len(EXPOSURE)]
        if (
            count < 0
            or (count and not desc)
            or min(desc, prose) < 0
            or local != int(inside(t, article.text.casefold()))
        ):
            raise ValueError(f"Inconsistent exposure at {n}")
    return r.complete() and " " in r.text and not any(data[: len(EXPOSURE)])


def _article(
    row: tuple[str, ...], i: int, roles: tuple[Role, ...], seen: set[int]
) -> Article:
    meta, paragraph, description, exposure, *answers = row
    p, _, qid, status = meta.removesuffix("\n").split("\t")
    text = tokens(paragraph.removesuffix("\n"))
    label = tokens(description.removesuffix("\n")).casefold()
    if (
        status not in {"present", "null", "empty", "held", "removed", "cleaned"}
        or (status in {"present", "cleaned"}) != bool(label)
        or (status == "held" and text)
        or int(p) in seen
    ):
        raise ValueError(f"Invalid metadata at row {i}")
    seen.add(int(p))
    methods = {role.name: answer(a, i) for role, a in zip(roles, answers, strict=True)}
    source = Article(i, int(p), qid, text, label, methods, novel=False, status=status)
    return source._replace(novel=unfamiliar(exposure, source))


def fingerprint(path: Path) -> str:
    """Match the source archive's SHA-256 record with its repository path."""
    with path.open("rb") as f:
        return f"{file_digest(f, 'sha256').hexdigest()}  {path}\n"


def sources(split: str, roles: tuple[Role, ...] = ROLES, data: Path = DATA) -> str:
    """Bind every split input, including answers that produce no display."""
    exposure = {
        r: data / "checks" / f"{split}.{r.name}.exposure.tsv"
        for r in roles
        if r.name in {"repeated", "selected"}
    }
    paths = [
        data / f"{split}.clean.meta",
        data / f"{split}.clean.txt",
        data / f"{split}.first.txt",
        *exposure.values(),
        data / "write" / f"{split}.evidence.tsv",
        *(data / r.file(split) for r in roles),
    ]
    digests = {p: fingerprint(p) for p in paths}
    for role, ledger in exposure.items():
        checkpoint = ledger.with_suffix(".sha256").read_text(encoding="utf-8")
        if digests[data / role.file(split)] + digests[ledger] != checkpoint:
            raise ValueError(f"Stale {role.name} answers or exposure counts")
    return "".join(digests.values())


def selected_novel(split: str, rows: Iterable[Article], data: Path = DATA) -> set[int]:
    """Inspect the selected writer's novelty only on already enrolled pages."""
    wanted = {a.index: a for a in rows}
    novel = set()
    with (data / "checks" / f"{split}.selected.exposure.tsv").open(
        encoding="utf-8"
    ) as f:
        if tuple(next(f, "").rstrip("\n").split("\t")) != HEADER:
            raise ValueError("Bad selected exposure header")
        for i, line in enumerate(f):
            a = wanted.pop(i, None)
            if a and unfamiliar(line, a, "selected"):
                novel.add(i)
    if wanted:
        raise ValueError("Missing selected exposure")
    return novel


def read(
    split: str, roles: tuple[Role, ...] = ROLES, data: Path = DATA
) -> Iterator[Article]:
    """Join by ordinal with strict length checks and unique page IDs."""
    seen: set[int] = set()
    paths = [
        Path(f"{split}.clean.meta"),
        Path(f"{split}.first.txt"),
        Path(f"{split}.clean.txt"),
        Path(f"checks/{split}.repeated.exposure.tsv"),
        *(r.file(split) for r in roles),
    ]
    with ExitStack() as stack:
        inputs = [
            stack.enter_context((data / path).open(encoding="utf-8")) for path in paths
        ]
        header = next(inputs[3], "").removesuffix("\n")
        if tuple(header.split("\t")) != HEADER:
            raise ValueError("Unexpected exposure header")
        for i, row in enumerate(zip(*inputs, strict=True)):
            yield _article(row, i, roles, seen)
    if not seen:
        raise ValueError("Empty input")
