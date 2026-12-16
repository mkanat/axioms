"""Reproduce the construction and proof search logs reported in the paper."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict, dataclass
from itertools import permutations
from pathlib import Path
from time import perf_counter_ns
from typing import TYPE_CHECKING

from . import cuts, families, machine, matching, prefix, resolution, traces
from .books import FREE, Formula, compatible, parse, truth
from .check import equal, require
from .compile import min_fill, positive, symbolic, table
from .tractable import horn, linear

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .books import Pins
    from .circuit import Circuit, Work
    from .compile import Order

type Record = dict[str, object]
type Times = list[tuple[str, str, int, int, int]]
RUNS = 11
SMALL_FORMULA = 16
SMALL_MATCHING = 3
BASIC = ("table", "local")


@dataclass(frozen=True)
class Case:
    """A replayable experiment. A family-specific constructor receives its parameters."""

    name: str
    f: Formula
    rules: tuple[str, ...] = BASIC
    seed: int | None = None
    side: int = 0
    equations: families.Equations = ()
    pins: Pins = ()

    def build(self, rule: str, order: Order) -> tuple[Circuit, Work]:
        """Select one specified constructor. All controls have their own rule name."""
        match rule:
            case "table":
                return table(self.f, order)
            case "local" | "global" | "factor" | "numbered":
                return symbolic(
                    self.f,
                    order,
                    local=rule in {"local", "numbered"},
                    factor=rule != "global",
                    profile=True,
                )
            case "positive":
                return positive(self.f)
            case "matching" | "shortcut":
                return matching.compile_matching(self.side, shortcut=rule == "shortcut")
            case "horn":
                return horn(self.f)
            case "linear":
                return linear(self.f.n, self.equations)
            case _:
                raise ValueError(rule)


def cases() -> Iterator[Case]:
    """Generate fixed families. Each output row also contains the full signed input."""
    yield Case("empty", Formula(0, ()))
    yield Case("isolated", Formula(3, ()), pins=(1, 2, FREE))
    yield Case("chain", families.chain(12), (*BASIC, "horn"))
    yield Case("mux", families.multiplex())
    for k in (4, 8, 12):
        yield Case(
            f"pairs{k}",
            families.pairs(k),
            (*BASIC, "numbered", "global", "factor", "horn"),
        )
    for g in (families.multiplex(), families.pairs(3)):
        literal = f"control{g.n}"
        yield Case(literal + "copy", families.copy(g))
        yield Case(literal + "rename", families.relabel(g, 31)[0], seed=31)
        yield Case(literal + "definition", families.define(g))
        yield Case(literal + "duplicate", Formula(g.n, g.clauses * 2))
    for name, g in (
        ("grid", families.grid(4)),
        ("clique", families.clique(12)),
        ("lift", families.lift(4)),
    ):
        yield Case(name, g, (*BASIC, "positive"))
    for tag, (g, eqs) in (
        ("parity", families.parity(7)),
        ("petersen", families.petersen()),
    ):
        yield Case(tag, g, (*BASIC, "linear"), equations=eqs)
    for holes in (2, 3):
        yield Case(f"pigeons{holes}", families.pigeons(holes))
    for seed in (1, 17):
        for planted in (False, True):
            g = families.random_formula(14, 60, seed, planted=planted)
            yield Case(f"random{seed}-{planted}", g, seed=seed)
    for n in (2, 3, 4, 6):
        nets = ("matching", "shortcut")
        yield Case(
            f"match{n}",
            matching.formula(n),
            (*BASIC, *nets) if n <= SMALL_MATCHING else nets,
            side=n,
        )
    u = families.universal(2, 2)
    for tag, body in (("sat", [(1,), (2,)]), ("unsat", [(1,), (-1,)])):
        f = Formula.padded(2, body)
        yield Case("universal-" + tag, u, pins=families.program(f, u))
    g = machine.as_formula(machine.TURN.unroll(3, 4))
    yield Case("machine", g, pins=(2, 1, 2) + (FREE,) * (g.n - 3))


def order_for(f: Formula, rule: str) -> tuple[Order, int]:
    """Include the greedy search cost. Controls with no variable order return none."""
    if rule in BASIC:
        return min_fill(f)
    if rule in {"numbered", "global", "factor"}:
        return tuple(range(1, f.n + 1)), 0
    return (), 0


def query(c: Circuit, pins: Pins) -> tuple[bool, int]:
    """Time only the evaluation, with all pin flags supplied."""
    start = perf_counter_ns()
    result = [c.evaluate(pins) for _ in range(RUNS)]
    duration = (perf_counter_ns() - start) // RUNS
    equal(len(set(result)), 1)
    equal(c.replay(pins), result[0])
    return result[0], duration


def record(case: Case, rule: str, times: Times) -> Record:
    """Include generation, discarded work, the final dependency graph and a query."""
    f = case.f
    tape = f.book_bits()
    start = perf_counter_ns()
    equal(parse(tape), f)
    read = perf_counter_ns()
    order, cost = order_for(f, rule)
    c, work = case.build(rule, order)
    data = c.dumps().encode("ascii")
    built = perf_counter_ns()
    pins = case.pins or f.free
    answer, elapsed = query(c, pins)
    times.append((case.name, rule, read - start, built - read, elapsed))
    witness = c.witness(pins)
    if witness is not None:
        require(compatible(witness, pins) and f.satisfies(witness), case, rule)
    equal(witness is not None, answer)
    if rule in {*BASIC, "global", "numbered", "factor"}:
        equal(c.shared_inputs(), (0, 0), case, rule)
    return {
        "name": case.name,
        "rule": rule,
        "seed": case.seed,
        **asdict(f),
        "input_bits": len(f.input_bits()),
        "book_bits": len(tape),
        "pins": pins,
        "free": pins.count(FREE),
        "pinned": f.n - pins.count(FREE),
        "answer": answer,
        "witness": witness,
        "order": order,
        "order_checks": cost,
        **asdict(work),
        "kept": len(c.gates),
        "discarded": work.created - len(c.gates),
        "not": sum(op == "~" for op, _, _ in c.gates),
        "live_bits": c.live_bits(),
        "and_overlap": c.shared_inputs(),
        "circuit_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def circuits(times: Times) -> Iterator[Record]:
    """Use the slow truth oracle when possible, otherwise compare the different rules."""
    for case in cases():
        rows = [record(case, rule, times) for rule in case.rules]
        equal(len({row["answer"] for row in rows}), 1, case.name)
        if case.f.n <= SMALL_FORMULA:
            equal(
                rows[0]["answer"],
                truth(case.f.solutions(), case.pins or case.f.free),
                case.name,
            )
        yield from rows


def proof_row(
    f: resolution.CNF, name: str, proof: bytes | None, work: resolution.Work
) -> Record:
    """Charge proof discovery and replay separately. Preserve the actual proof."""
    result: Record = {"name": name, "input": f, **asdict(work), "proof": None}
    if proof is not None:
        replay = resolution.replay(f, proof)
        result.update(
            proof=proof.decode("ascii"),
            proof_bytes=len(proof),
            lines=len(replay.lines),
            check_slots=replay.slots,
            width=replay.width,
        )
    return result


def proofs() -> Iterator[Record]:
    """Compare ordered prefix extensions and width bounds, with and without caching."""
    for n in (1, 2, 4, 8):
        f = resolution.normalize(families.decoys(n).clauses)
        for width in (None, 2):
            yield proof_row(
                f, f"decoy{n}/{width}", *resolution.saturate(f, width=width)
            )
    f = resolution.normalize(families.square().clauses)
    start = b"I 1 -1 -2 0\nI 2 -1 2 0\nR 2 1 2 -1 0\nI 3 1 -2 0\n"
    for label, suffix in (("input", b"I 4 1 2 0\n"), ("resolve", b"R 4 1 1 -2 0\n")):
        for limit in (6, 7, 8):
            for cache in (True, False):
                pref = start + suffix
                row = proof_row(
                    f,
                    f"{label}/{limit}/{cache}",
                    *resolution.finish(f, limit, pref, cache=cache),
                )
                yield {**row, "prefix": pref.decode("ascii")}
    for cache in (True, False):
        yield proof_row(f, f"square/6/{cache}", *resolution.finish(f, 6, cache=cache))
    for name, body in (("yes", [(1,), (1,)]), ("no", [(1,), (-1,)])):
        example = Formula.padded(1, body)
        task = prefix.instance(example)
        start, fallback = task.write()
        for bits in (None, *example.solutions()):
            data = fallback if bits is None else task.write(bits)[1]
            checked = resolution.replay(task.clauses, data)
            yield {
                "name": f"horn/{name}/{bits}",
                "formula": asdict(example),
                "input": task.clauses,
                "prefix": start.decode("ascii"),
                "budget": task.budget,
                "minimum_suffix": task.minimum(),
                "suffix_lines": len(checked.lines) - len(task.active),
                "proof": data.decode("ascii"),
                "proof_bytes": len(data),
                "lines": len(checked.lines),
                "width": checked.width,
                "check_slots": checked.slots,
            }


def minima() -> Iterator[Record]:
    """Minimize joint construction over all earlier functions simultaneously."""
    for mask in range(16):
        f = Formula.padded(
            2,
            [
                (1 - 2 * (v & 1), 2 - 4 * (v >> 1))
                for v in range(4)
                if not (mask >> v) & 1
            ],
        )
        t = cuts.permission_table(f)
        slices = cuts.target_slices(f, t)
        goals = {"target": frozenset({t}), "cuts": slices, "joint": slices | {t}}
        data: Record = {"name": f"relation{mask}", **asdict(f)}
        for k, goal in goals.items():
            out = cuts.optimum(4, goal, 9)
            if out is None:
                raise ArithmeticError("Missing minimum")
            data[k] = asdict(out)
        yield data
    x, y, z = cuts.inputs(3)
    for n, t, name in (
        (2, 6, "xor"),
        (2, 9, "xnor"),
        (3, (x & y) | ((255 ^ x) & z), "mux"),
        (3, (x & y) | (x & z) | (y & z), "majority"),
    ):
        yield {
            "name": name,
            "n": n,
            "table": t,
            **{k: asdict(v) for k, v in cuts.trial(n, t).items()},
        }
    for f, name in ((families.pairs(4), "pairs4"), (families.grid(3), "grid3")):
        cut = (1 << (f.n // 2)) - 1
        mat = cuts.matrix(f, cut)
        yield {
            "name": name,
            **asdict(f),
            "cut": cut,
            "distinct": len(set(mat)),
            "rank": cuts.rank(mat),
            "best": cuts.best_order(f),
        }


def certificates() -> Iterator[Record]:
    """Report row reuse and negative tests for the chosen accepting traces."""
    for n in range(1, 6):
        for shortcut in (False, True):
            c = matching.compile_matching(n, shortcut=shortcut)[0]
            scores = [traces.trace(c, perm).score() for perm in permutations(range(n))]
            yield {
                "name": f"match{n}",
                "shortcut": shortcut,
                "gates": len(c.gates),
                "scores": scores,
            }


def main() -> None:
    """Compare deterministic counters or regenerate the logs. Timings are samples."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="replace the checked-in logs and timings"
    )
    args = parser.parse_args()
    root = Path(__file__).with_name("results")
    times: Times = []
    if args.write:
        root.mkdir(exist_ok=True)
    for name, data in (
        ("circuits", circuits(times)),
        ("proofs", proofs()),
        ("cuts", minima()),
        ("traces", certificates()),
    ):
        content = "".join(
            json.dumps(r, separators=(",", ":"), sort_keys=True) + "\n" for r in data
        )
        path = root / (name + ".jsonl")
        if args.write:
            path.write_text(content, encoding="utf-8")
        elif path.read_text(encoding="utf-8") != content:
            raise ArithmeticError(f"Mismatch in {path}")
        print(name, content.count("\n"))
    if args.write:
        header = "name,rule,parse_ns,build_and_print_ns,query_ns\n"
        (root / "timing.csv").write_text(
            header + "".join(",".join(map(str, t)) + "\n" for t in times),
            encoding="ascii",
        )


if __name__ == "__main__":
    main()
