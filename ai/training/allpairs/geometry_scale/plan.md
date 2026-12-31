# Before enumeration

Repeat the named-anchor comparison from [Brown](../recursive/README.md) on all
prepared WikiText-103 training paragraphs. Compute the 16 most frequent
casefolded whitespace tokens in this source (lexical tie break), retaining
punctuation. Use sliding windows of 4, 8 and 16 consecutive occurrences of these
Masses inside a paragraph, at their original positions. Compare balanced halves,
then expose each successive layer of the recursive distance matrix. Require
exactly the same ordered anchor names at every level. A pair must come from two
different articles. Count all unordered matching pairs and all windows with at
least one partner.

To check whether an unchanged level can hide later distinctions, take each group
of windows matching through the current layer, including names alone. For
minimum current article support of 2, 5 and 20 separately, count groups, groups
split by the next layer, groups unchanged by the next layer but split by a
deeper layer, and groups remaining identical through the leaves. These
thresholds overlap. Look separately at each width and depth, and keep all groups
including repetitions. At each threshold also count pairs and windows in those
groups. Do not treat repetitions as independent observations. Check the
implementation against explicit matrices on small examples. This is a census of
a familiar training split. No prediction or held-out evaluation.
