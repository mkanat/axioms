# Lean checks for How to Prove a Lower Bound

[Paper](../how_to_prove_a_lower_bound.md) · [Source](ReasonBounds.lean) ·
[Audit](BoundsAudit.lean)

The checks use the [space formalization](../../../space/formalized.md). Run the
following commands from this directory with the pinned Lean toolchain.

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v ReasonBounds
```

- `Tiny` gives an interval form of the small-output hypothesis. It requires
  small outputs somewhere in every open subinterval of the unit interval. The
  [GCD application](../../gcd/lean/README.md) verifies this stronger condition.
- `isolated` uses the intermediate value property to show that the input
  coordinate is constant on any connected set of realizations with output
  bounded away from zero and satisfying the goal. Off the promise the goal may
  permit every output.
- `factors` uses the space definition of an admissible question to prove the
  factorization test of §5. `interpolate` transports every Collection mark along
  a linear interpolation. `line_count` checks the finite count given the
  injection into padded pairs of signs.
- `count_roots` bounds the number of distinct inputs covered by a family of
  nonzero univariate polynomials, one for each padded read record. Unused
  records can take the constant polynomial 1.

The derivation of the sign injection from histories, the construction of the
polynomials in Appendix B, the use of Milnor's theorem and the dimension
reduction are proofs in the paper. In particular, the Lean root count takes the
degree and coverage properties as hypotheses.

The audit checks the transitive dependencies of declarations in `ReasonBounds`,
allowing propositional extensionality, classical choice and quotient soundness.
