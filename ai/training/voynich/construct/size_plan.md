# A fixed-size English comparison and a coverage curve

The main Voynich results were already known when the corpus-size question arose.
Use [the English samples](english/README.md) as comparisons on a known language,
with fixed folds. No English/Folio pooling in training. The controls address
sampling, and cannot identify a language.

Before scoring the English rows, select the following additional comparisons on
the matched line lengths. Keep all original budget, boundary and tie rules.

- Grow the training sets through 1, 2, 4, 6, 7 and 8 eighths of the available
  folio groups, rounding up. Repeat four deterministic nested orders, identical
  in both corpora. Keep the entire held group fixed. Measure missing words, all
  words known, all contacts known and full signed acceptance. Count positions in
  the spellings still new at the largest size.
- Ask the original letter-bag solver and the original order solver about the
  same eligible cases as on Voynich. Include the two-sign extension.
- For the same training and test texts, compare the preselected frequency,
  exchange and strict spelling rules at 1,000 and 10,000. Try the original word
  contact and triple constructions. Count all outputs, including when a rule
  exhausts its inventory. Compare exact divisions with added spellings.
- Remove spaces in both training and test. Compare the same English Books
  settings and sensitivity to the initial column width. Contrast a raw
  word-count match with the effect of inferred boundaries. Preserve the original
  alpha-only projection.

Use one summary per document sample, aggregating the five withheld groups. The
independent English samples estimate variability across different pieces of
English. Overlapping training sets and nested orders are sensitivity checks. The
two row conventions, shuffled controls and alternate Voynich readings are
separate views of the same material.
