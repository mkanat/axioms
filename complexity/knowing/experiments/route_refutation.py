"""Construct a short ordered proof using only the cells along a satisfying prefix."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .check import equal, require
from .prefix_proofs import Proof, row
from .regular_proofs import force
from .route_formula import Routed, chain, links, literal
from .route_network import ROOT_NODE

if TYPE_CHECKING:
    from .books import Clause
    from .regular_proofs import Regular
    from .route_formula import Site


class Refutation:
    """Produce each required exclusion once and retain it for all parents."""

    def __init__(self, g: Routed, bits: int) -> None:
        """Receive only a satisfying assignment in addition to the formula."""
        self.g = g
        self.bits = bits
        require(g.satisfies(bits))
        self.proof = Proof(g.cnf)
        self.done: dict[int, Clause] = {}

    def read(self, v: Site, c: Clause) -> Clause:
        """Recover an unsplit clause only where the proof needs it."""
        d = row((-v.enabled, *c))
        if d in self.g.split and d not in self.proof.refs:
            left, right, z = self.g.split[d]
            equal(self.proof.resolve(left, right, z), d)
        return d

    def off(self, x: int) -> Clause:
        """Use just the path from a negative unit down to this particular leaf."""
        if x in self.g.up and (-x,) not in self.proof.refs:
            parent = self.g.up[x]
            self.proof.resolve(self.off(parent), row((-x, parent)), -parent)
        return (-x,)

    def wrong_tag(self, v: Site) -> Clause | None:
        """Resolve away intermediate wires while retaining the input mismatches."""
        values = {x: (self.bits >> j) & 1 for j, x in enumerate(v.bits)}
        reasons: dict[int, Clause] = {}
        for gate in v.gates:
            pattern = tuple(values[x] for x in gate.inputs)
            r = gate.reason(pattern)
            d = self.read(v, r)
            for x in gate.inputs:
                if x in reasons:
                    d = self.proof.resolve(d, reasons[x], -literal(x, values[x]))
            values[gate.out] = int(r[0] > 0)
            reasons[gate.out] = d
        for x in v.tests:
            if (x > 0) != values[abs(x)]:
                return self.proof.resolve(
                    self.read(v, (-v.live, x)), reasons[abs(x)], x
                )
        return None

    def leaf(self, site: int, a: int, j: int) -> Clause:
        """Use a missing guard or one literal made true by the witness."""
        v = self.g.nodes[site]
        guard = self.g.guard[(site, j)]
        if not self.g.controls[guard]:
            return self.proof.resolve(self.read(v, (guard, -a)), self.off(guard), guard)
        for x in self.g.menu.clauses[j]:
            if bool(self.bits & (1 << (abs(x) - 1))) == (x > 0):
                return self.read(v, (literal(v.bits[abs(x) - 1], x < 0), -a))
        raise ArithmeticError("The witness falsifies a present clause")

    def which(self, i: int) -> int:
        """Select the challenge that follows this witness."""
        v = self.g.nodes[i]
        return (self.bits >> len(v.bits)) & 1 if len(v.lists) > 1 else 0

    def forbid(self, i: int, a: int, j: int) -> Clause:
        """Exclude a single choice using the previously stored child proof."""
        v = self.g.nodes[i]
        arcs = self.g.graph.arcs[i // 2]
        if not arcs:
            return self.leaf(i, a, j)
        add, targets = arcs[self.which(i)]
        target = targets[j]
        d = self.done[target]
        for c in links(v, self.g.nodes[target], add):
            if -c[0] in d:
                d = self.proof.resolve(d, self.read(v, (*c, -a)), -c[0])
        return d

    def exclude(self, i: int) -> Clause:
        """Eliminate choices before flags, in the fixed order."""
        v = self.g.nodes[i]
        spec = v.lists[self.which(i)]
        choices, flags = spec
        d: Clause = ()
        for j, (a, c) in enumerate(zip(choices, chain(v, spec), strict=True)):
            reason = self.forbid(i, a, j)
            cut = self.proof.resolve(self.read(v, c), reason, a)
            d = self.proof.resolve(d, cut, flags[j - 1]) if j else cut
        return d

    def schedule(self) -> list[int]:
        """Visit valid candidates and their immediate children. Stop at a wrong tag."""
        layer = {ROOT_NODE}
        order: list[int] = []
        while layer:
            following: set[int] = set()
            for i in sorted(layer):
                v = self.g.nodes[i]
                direct = self.wrong_tag(v)
                if direct is not None:
                    self.done[i] = direct
                    continue
                order.append(i)
                arcs = self.g.graph.arcs[i // 2]
                if arcs:
                    following.update(arcs[self.which(i)][1])
            layer = following
        return order

    def finish(self) -> Proof:
        """Close the root without using weakening."""
        for i in reversed(self.schedule()):
            v = self.g.nodes[i]
            d = self.exclude(i)
            allowed = {-v.enabled, -v.live}
            allowed.update(
                -literal(x, (self.bits >> j) & 1) for j, x in enumerate(v.bits)
            )
            require(set(d) <= allowed)
            self.done[i] = d
        d = self.done[ROOT_NODE]
        for x in (self.g.start.enabled, self.g.start.live):
            if -x in d:
                d = self.proof.resolve(d, (x,), -x)
        equal(d, ())
        return self.proof


class Instance(Routed):
    """Supply the proof interface of the four-occurrence converter."""

    def short(self, proof: Proof, witness: int) -> None:
        """Derive the contradiction on the original variable names."""
        task = Refutation(self, witness)
        task.proof = proof
        task.finish()


def slice_proof(pi: Proof) -> Proof:
    """Keep just the ancestors of the last line, with corrected references."""
    stack = [len(pi.lines)]
    need: set[int] = set()
    while stack:
        i = stack.pop()
        if i in need:
            continue
        need.add(i)
        line = pi.lines[i - 1]
        if line.right:
            stack.extend((line.left, line.right))
    out = Proof(pi.cnf)
    for i in sorted(need):
        z = pi.lines[i - 1]
        if z.right:
            a, b = (pi.lines[t - 1].row for t in (z.left, z.right))
            equal(out.resolve(a, b, z.pivot), z.row)
        else:
            out.get(z.row)
    return out


def sparse_copy(h: Regular, pi: Proof) -> Proof:
    """Restore exactly the cited master clauses and replay the derivation."""
    proof = Proof(h.cnf)
    table = dict(h.padded)
    rank = {x: i for i, x in enumerate(h.order)}

    def supply(c: Clause) -> None:
        if c in proof.refs:
            return
        d = table[c]
        proof.get(d)
        for y in table[c][len(c) :]:
            force(proof, y - 1)
            d = proof.resolve(d, (-y,), y)
        equal(d, c)

    needed = {abs(x) for z in pi.lines if not z.right for x in z.row}
    for x in sorted(needed):
        for sign, copies in (
            (x, h.signs[-x]),
            (-x, list(reversed(h.signs[x]))),
        ):
            prev = sign
            for v in copies:
                target = v if sign > 0 else -v
                edge = row((-prev, target))
                supply(edge)
                if prev != sign:
                    proof.resolve(row((-sign, prev)), edge, prev)
                prev = target
    for z in pi.lines:
        if z.right:
            a, b = (pi.lines[t - 1].row for t in (z.left, z.right))
            equal(proof.resolve(a, b, z.pivot), z.row)
        else:
            copy = h.copies[z.left - 1]
            supply(copy)
            d = copy
            for v, x in sorted(
                zip(copy, z.row, strict=True), key=lambda pair: rank[abs(pair[0])]
            ):
                d = proof.resolve(d, row((-v, x)), v)
            equal(d, z.row)
    return slice_proof(proof)
