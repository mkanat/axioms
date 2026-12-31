# Decompose Exact first after the main comparison

The test [Nearest and Ends](comparison.md) choices are now available. The moving
whole answers for Exact first are already determined on every opening. The two
test counts are 15,399/67,399 on exact P and 12,190/163,602 on the other
openings. The original test search for occurrences of P is still running. A
separate sequential scan is complete. This follow-up keeps all original writing
decisions.

Rebuild those same choices from each visible prefix and its original extended
origins. Output the whole and column winners on both the literal and moving
versions of that _same_ training pool. Include the counts and training site
numbers so later work can inspect what supported each writing decision. Compare
the resulting literal proposals with their first contributing site transformed
after the vote, and with transforming the observations before voting. Treat
these as additional controls after the test. Require the same whole moving
answer and first supporting training site as the prior Nearest ledger when an
exact P exists, otherwise as Ends.

Pair gains and losses on cuts and pages against the moving whole version,
including the standard Suffix, Prefer, Nearest and Ends comparisons. All methods
here use the same Suffix fallback outside eligible openings. No further
selection among them is part of the comparison.

The [ledger programs and inputs](exact.sha256) are fixed separately from the
earlier plans. The new training-site ledger has no exposure results or
references. The comparison report reads the independently replayed prefix
positions and exposure reports at scoring time only.
