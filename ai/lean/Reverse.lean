import Reverse.Minimum

/-!
# Reverse Inference

Part II of [Reverse Inference](../reverse.md) asks when a set of forced
individual Similarity answers has exactly one shortest path.

* `Reverse.maximum_forced` gives the largest attainable count for n ≥ 4.
* `Reverse.possible_iff` covers every count from two through that maximum.
* `Reverse.exact_minimum` proves that `Reverse.minimumEntities k` is the
  smallest universe that works for k ≥ 2.
* `Reverse.minimum_piecewise` computes that minimum from a rounded-up cube root.

See the [proof guide](Reverse/README.md) for the definitions and constructions.
-/
