# Before scoring

Use prepared Tatoeba. Previous studies, including
[relations](../relations/README.md), used its test text for different questions.
A development coverage pilot counted 7,820 distinct single and 6,021 double
insertions in dev after the adjacency and absence restrictions below, before
candidate restrictions. No test inspection for this study. Freeze the plan, code
and training proposals before test.

Case-fold without deleting punctuation. Take every distinct ordered pair of
different alphabetic Masses observed adjacent in training and never one or two
tokens apart **between** them, even punctuation. Propose an exact expansion A X
B using one or two alphabetic tokens X. Use the 128 most frequent training spans
per width between different alphabetic endpoints. Require X to exclude A and B
and to occur both in A X D and C X B in training. Donors also require distinct
alphabetic endpoints. All variants have these same options.

For each side count donor windows (N), those whose own endpoints also occurred
adjacent (J), and those with such a short witness agreeing on at least one
immediate exterior neighbor including row boundaries (E). As a placebo (P)
replace only the unshared endpoint in the adjacency check by a nearby spelling
in frequency rank, swapping successive pairs within the alphabetic vocabulary
(ties alphabetical, odd last unchanged).

Rank by direct N_left N_right / count(X), where count uses all qualifying
expanded windows. Primary change replaces each N by (J+1)N/(N+1), giving one
possible success as a fallback for sparse evidence. Compare replacing J by E and
P, requiring J on both sides (raw J in place of N), and using count(X) alone.
Resolve ties by direct then spelling. Score the first proposal per pair, also
taking only the top 10,000 pairs by each winning score (ties by direct then pair
spelling), plus a control taking most frequent short pairs with direct answers.
Count test pairs with any alphabetic expansion, any eligible expansion, correct
width of an eligible expansion and exact confirmation. Report paired exact gains
and losses against direct, single versus repeated short witnesses, single versus
double insertions, and the subset with genuine choice. All results descriptive.
A missing confirmation leaves validity open.
