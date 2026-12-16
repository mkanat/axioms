# Lean checks for How to Find Bounds

[Paper](../how_to_find_bounds.md) · [Source](ReasonBounds.lean) ·
[Audit](BoundsAudit.lean)

The checks use the [space formalization](../../../space/formalized.md). Run the
following commands from this directory with the pinned Lean toolchain.

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v ReasonBounds
```

- `triple_upper` checks the arithmetic for the two groups of §4. `triple_lower`
  encodes a pattern of winners by its padded read history and the choices at the
  omitted triples. Given the bound on omissions and agreement on reported
  winners, it proves the matching lower bound on reads.
- `allocation_lower` uses that proof with at most the available spares that can
  be changed, plus the permitted creations. `allocation_upper` splits the
  required number of places among the three groups.
- `Reports` models the finite reporting problem of §4.7. The lower bound in
  `report_iff` allows any encoding into a padded ternary history. If no row
  fits, the answers must distinguish every pattern on the first $r+1$ triples
  using $r$ reads. The matching encoding simply retains a prefix.
  `realize_budgets` uses the product order on three natural numbers to obtain
  finitely many minimal rows for every nonempty upward closed set. The paper
  supplies their geometric implementation, including the lower bounds for the
  mutable spares and the final stock.
- `price_misses` checks the strict price inequality in §4.9.
- `Tiny` gives an interval form of the small-output hypothesis. It requires
  small outputs somewhere in every open subinterval of the unit interval. The
  [GCD application](../../gcd/lean/README.md) verifies this stronger condition.
- `isolated` uses the intermediate value property to show that the input
  coordinate is constant on any connected set of realizations with output
  bounded away from zero and satisfying the goal. Off the promise the goal may
  permit every output.
- In §9.3, `fixed_answer` gives the connected-set argument when every open
  subinterval contains a counterexample to the chosen answer. `count_labels`
  counts roots of the product of the certificates indexed by read histories and
  answers. The original `count_roots` is the one-label case.
- `factors` uses the space definition of an admissible question to prove the
  factorization test of §7. `interpolate` transports every Collection mark along
  a linear interpolation. `line_count` checks the finite count given the
  injection into padded pairs of signs.
- `mixed_count` checks §7.2 given the injection into padded read histories and
  binary choices. `CountTree.heavy` proves that some single path has the product
  of its branch counts times its leaf population at least the total population.
  This allows unequal depths and varying leaf sizes. The paper supplies the
  bounds on branch counts and on each leaf population.
- `unit_minor` proves the determinant bound for rows that are restricted
  coordinate differences. `minor_bound` expands the determinant of a sum of a
  fixed number of such terms per row, two for ordinary ties or three when
  half-distance ties are allowed. `denominator` constructs a real solution by
  Cramer's rule and bounds the reduced denominator of the fixed coordinate. Its
  inputs are an invertible integer pivot matrix, a row decomposition, an integer
  right hand side and the assertion that all solutions fix that coordinate.
  `prepare_bound` uses the rank bounds of §7.5 to bound the denominator by both
  the decisions and the placements on a straight run starting with two
  endpoints.
- The [algorithm project](../../algorithm/lean/README.md) checks the residual
  budgets of §3.4 and the special case in which every construction can finish by
  reporting existing roles.
- `basis_gap` and `basis_off_line` verify the two facts about the added
  coordinates of §7.6. Each squared distance between distinct individuals gains
  two and no three added vectors are collinear. The paper proves preservation
  across the history.
- `count_roots` bounds the number of distinct inputs covered by a family of
  nonzero univariate polynomials, one for each padded read record. Unused
  records can take the constant polynomial 1.

The derivation of the injections and pivot system from histories, the proof that
the indicated triples are feasible, the construction of the polynomials in
Appendix B, the use of Milnor's theorem and the dimension reduction are proofs
in the paper. In particular, the Lean root count takes the degree and coverage
properties as hypotheses.

The audit checks the transitive dependencies of declarations in `ReasonBounds`,
allowing propositional extensionality, classical choice and quotient soundness.

## Description limits

The proof for [§2.3](../how_to_find_bounds.md#23-bounding-the-description) is
shared with
[the algorithm project](../../algorithm/lean/README.md#description-budgets). In
`ReasonAlgorithm.Description`, `obstruction` covers the finite cutoff, and
`Example.endpoint` and `Example.no_polynomial` prove the counterexample. Run the
algorithm project's audit to check those declarations.
