"""Try the repeated-word interventions with one custom source passage."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import EDITIONS
from ai.training.editions.write.repeat.cases import (
    Case,
    Question,
    positions,
    split_words,
)
from ai.training.editions.write.repeat.roles.matrix import train
from ai.training.editions.write.repeat.roles.pivot.order.align import (
    METHODS as GROUPS,
)
from ai.training.editions.write.repeat.roles.pivot.order.align import rarity
from ai.training.editions.write.repeat.roles.pivot.order.run import ARMS as ORDER
from ai.training.editions.write.repeat.roles.pivot.order.run import plans
from ai.training.editions.write.repeat.roles.pivot.origins import Origins
from ai.training.editions.write.repeat.roles.pivot.run import Rules
from ai.training.editions.write.repeat.roles.run import (
    ARMS,
    Interventions,
    Request,
    command,
    compile_tools,
)
from ai.training.editions.write.repeat.roles.twins.columns import METHODS, Table
from ai.training.editions.write.repeat.roles.twins.run import ARMS as WIDER
from ai.training.editions.write.repeat.roles.twins.run import Programs
from ai.training.editions.write.repeat.roles.verify import OUTPUT
from ai.training.editions.write.repeat.run import Response
from ai.training.editions.write.run import Direction, training

if TYPE_CHECKING:
    from ai.training.editions.write.repeat.roles.run import Plan
    from ai.training.editions.write.run import Seq


def question(x: Seq, word: str, prior: str, *, early: bool) -> Question:
    """Replace the source's first use in the supplied opening."""
    at = next(((i, j) for i, j in positions(x) if x[i] == word), None)
    if at is None:
        raise ValueError(
            "Use a word twice with two or more positions between its first two uses"
        )
    if prior == word or split_words(prior) != (prior,) or not prior[0].isalnum():
        raise ValueError(
            "Supply an earlier change of one word to a different single word"
        )
    i, j = at
    end = i + 3 if early else j
    return Question(i, j, i, end, x, (*x[:i], prior, *x[i + 1 : end]))


def prepare(
    folder: Path, d: Direction, word: str, *, align: bool
) -> tuple[Programs, Origins | None]:
    """Build training observations for the chosen editions in a private folder."""
    base, extra = compile_tools(folder)
    path = training(folder, d.a, d.b, words_only=False)
    data = path.read_text(encoding="utf-8")
    terms = {w for _, y in d.examples("train") for w in y if w[0].isalnum()}
    (folder / "lexical").write_text(" ".join(sorted(terms)) + "\n", encoding="utf-8")
    cuts = command([extra, path, "align"])
    matrix = train(data, cuts, {word})
    forms = sorted(
        (word, y, z)
        for y in matrix.partners.get(word, {})
        if (z := matrix.other(word, y)) and y < z
    )
    table = Table({(x, w) for x, y, z in forms for w in (y, z)})
    table.enter(data.splitlines(), cuts.splitlines())
    alignment = table.align(forms)
    for x, y, z in forms:
        print(
            f"Training paired {y} and {z} for {x} in {matrix.partners[x][y][z]} rows."
        )
    for x, y, z, a, b, s, t in alignment:
        if y < a:
            print(
                f"For {x}, {y}/{a} and {z}/{b} shared {s} positions, {y}/{b} and {z}/{a} shared {t}."
            )
    origins = Origins.train(data, cuts, matrix) if align else None
    return Programs(base, extra, Interventions(matrix), table), origins


def explain(trace: str) -> None:
    """Interpret immediate counts and the proposed change of ending."""
    values = trace.split("\t")
    word, depth, chosen, sites = values[6:10]
    if int(depth):
        print(f"The local vote chose {word} with {chosen} of {sites} sites.")
    else:
        print(f"No local decision. Keep {word}.")
    if values[13]:
        print(f"The direct spelling is {values[13]}.")
    elif values[14]:
        spelling, width, k, n, u, v = values[14:20]
        unit = "letter" if width == "1" else "letters"
        print(
            f"After matching {width} final {unit}, {k} of {n} other words suggest {spelling}."
        )
        print(f"Two examples are {u} and {v}.")


def alignments(rules: Rules, request: Request) -> dict[str, Plan]:
    """Inspect the earlier positions used for the optional comparisons."""
    q = request.q
    group = rules.origins.intervals.get(q.x[q.j])
    if group is None or q.j + 1 >= len(q.x):
        print(
            "Comparing two aligned pairs needs both pairs and a position after the repeat."
        )
        return {}
    extra, marks = plans(rules, request, rarity(group), -1)
    _, trace = rules.predictions(request, -1)
    if trace not in {"?", "-"}:
        p, e, d, g, n = trace.split()
        print(f"Scan selected {p} {e} at distance {d}, with group {g} and support {n}.")
    else:
        print("Scan found no supported pair.")
    for method in ("both", "former", "left", "right"):
        k = marks[GROUPS.index(method)]
        if k < 0:
            print(method, "found no alignment")
        else:
            print(method, "used", q.x[k], "at distance", q.j - k)
    return {
        k: extra[ORDER.index(k)]
        for k in ("wider", "scan", "presence", "both", "former", "left", "right")
    }


def show(programs: Programs, q: Question, origins: Origins | None) -> None:
    """Print each continuation separately, retaining all intervening errors."""
    source = programs.base.with_name("train")
    first = command([programs.base, source, source.with_name("lexical")], q.message())
    prior = Response.parse(first, Case(0, "near", q, ()))
    request = Request(q, prior)
    simple, trace = programs.study.plans(request)
    answers = {
        name: simple[ARMS.index(name)]
        for name in ("base", "memory", "carry", "direct", "pooled", "letters")
    }
    print("Given", *q.prefix)
    if trace != "-":
        wider, evidence = programs.proposals(request)
        for name in ("joined", "joined_left"):
            answers[name] = wider[WIDER.index(name)]
        explain(trace)
        decision = evidence[METHODS.index("joined")]
        print(
            f"With {decision.depth} wider positions, {decision.same} sites support the earlier form and {decision.other} the alternative."
        )
        if origins is not None:
            answers.update(alignments(Rules(programs.study, origins), request))
    else:
        print("No usable position or reciprocal partner")
    todo = dict.fromkeys(p.prompt for p in answers.values() if p.prompt)
    completed = command([programs.extra, source, "finish"], "".join(todo))
    results = dict(zip(todo, completed.splitlines(), strict=True))
    for label, p in answers.items():
        text = (p.done or results[p.prompt]).split()
        print(label, *text[len(q.prefix) :])


def run() -> None:
    """Choose a source, a target and one or more supplied first forms."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", choices=EDITIONS, help="source edition")
    parser.add_argument("b", choices=EDITIONS, help="edition to write")
    parser.add_argument("text", help="complete source passage")
    parser.add_argument("word", help="a repeated source word")
    parser.add_argument("prior", nargs="+", help="supply each earlier change in turn")
    parser.add_argument(
        "--early", action="store_true", help="start just two positions past that change"
    )
    parser.add_argument(
        "--align",
        action="store_true",
        help="also compare earlier alignments within the source",
    )
    args = parser.parse_args()
    if args.a == args.b:
        parser.error("Choose two different editions")
    x = split_words(args.text)
    w = args.word.casefold()
    try:
        tasks = [question(x, w, z.casefold(), early=args.early) for z in args.prior]
    except ValueError as error:
        parser.error(str(error))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT) as folder:
        programs, origins = prepare(
            Path(folder), Direction(args.a, args.b), w, align=args.align
        )
        for q in tasks:
            show(programs, q, origins)


if __name__ == "__main__":
    run()
