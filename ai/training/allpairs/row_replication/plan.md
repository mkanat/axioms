# Plan before scoring

Repeat the [row experiment](../levels/README.md) after seeing its results. Reuse
its WikiText splits and add PG-19, previously used for other tasks. These are
separate training panels with similar token counts. Take the full Wiki training
file and the first 1,200 training books in PG-19's prepared hash order. Use
every eligible window. Apply the repository's broad PG-19 book overlap screen to
dev and test. Use dev for implementation checks. Freeze before scoring test. No
tuning.

Keep the same six-row window, four joins, minimum lengths, punctuation and case
folding. Test direct shared Mass counts using six positions, equal budgets
spaced across each row and full rows. At both six and full, test promotion of
the total and of the triple of counts by row incidence. Include a random roles
control for promotion of triples in training (seed 83, per source). Compare the
triple transferred from the other corpus. The main comparison is in-domain
whole-row triples versus whole-row shared counts. Report lookup coverage. This
study omits the expensive tables over each individual lexical pair. The purpose
is to test whether more support for each promoted key closes the gap with direct
counting.

Report the numbers of eligible windows and documents, strict and half-credit
changes, directions by document and macro averages with each contributing
document weighted equally. Also score a disjoint subset taking starts 0,6,12,...
within each document before eligibility checks. Windows can share rows and even
disjoint windows share books. Report the number of equally weighted documents
that would give the same sum of squared document weights as micro averaging.
This measures concentration only.
