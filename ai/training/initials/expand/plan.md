# First use of ambiguous initials

This is the design before opening the test articles for this experiment. I used
training and development articles to choose the rules and comparisons. The
[snapshot and splits](../../corpus/articles/README.md) already exist and are
shared with other studies. This is a prospective holdout for the present
experiment only.

## Questions and predictions

The starting point is [Similarity from Symbols](../../../symbols.md), especially
“Alignment by Mass”, “Alignment of Collections”, “A Recursive Process for
Learning” and “Changing the Origin”.

1. Can we recover a longer Collection `L` given the shorter Mass `S` and only
   the earlier passage? The main comparison is **align vs common** on the union
   of immediate and later labels. A change of context should let us recover more
   exact names than always proposing the name attested in the most training
   articles. Report ordinary first uses with a later label separately. Exact
   recovery of an author’s words is one check on identity. It cannot by itself
   establish that the underlying concepts are identical.
2. Do the exact offsets carry the gain? Compare **align vs passage** on the same
   cases and **signed vs reverse** and **signed vs near**. An improvement over
   the common name alone can arise from topical co-occurrence.
3. Can a proposed identity improve a separate open choice of the very next
   position? The main comparison is **chosen vs plain** on ordinary first uses
   with a later label and on **all bare uses**. The latter are a stress test
   containing many uppercase strings that may have no such reading. **Full_read
   vs plain** tests moving the origin all the way to the longer Collection. To
   ascribe a gain to knowing which identity, also require an advantage over
   pooling every reading of these initials and over disrupting the link. Expect
   weak or negative broad transfer based on development.
4. Construct a separate challenge by contracting a written long name and its
   parenthesized abbreviation to the abbreviation alone. Does a continuation
   licensed by other uses of the long name do better in this setting? Expect a
   difference from naturally abbreviated text. On a second, restricted test
   offer two actual followers of the same initials with different expansions.
   Check whether the proposed identities license the original allocation more
   often than the crossed one. This last test supplies the options and cannot
   establish open completion ability.

These comparisons and the controls below will all be counted. No fitted
parameters, language model, external list, syntactic class or answer-dependent
rule enters the writer. The specific spelling tests, widths, thresholds,
counting rules and tie order are choices for this experiment. The paper does not
specify them. Development showed that pooling, tie handling and the choice of
population can change the result substantially. Treat small differences between
variants as descriptive.

## What is observable

Use all training articles. Ignore titles, metadata and article IDs as cues. Keep
the corpus tokenization, including punctuation, and count a paragraph boundary
as Start or End for local offsets. A page is the unit for first use. A training
page can provide evidence for many distinct short spellings.

- `S` must consist of two to six ASCII uppercase letters. Look for `L ( S )` and
  `S ( L )` within one paragraph. Start at the opening parenthesis and read
  outward on the side containing `L`. Each letter of `S`, in the corresponding
  direction, must occupy the initial position of an alphabetic token. Up to four
  other alphabetic tokens with lowercase beginnings may intervene in total.
  Require the closing mark and no extra positions inside. This is an operational
  restriction on Mass and arrangement. The resulting links can be incomplete,
  ambiguous or accidental.
- Within a page retain one name for `S` if all its links agree after case
  folding. Conflicts supply no label. A spelling is eligible if at least two
  different names each have two or more unambiguous **training pages**. Include
  every training reading of eligible spellings, even ones seen once. Keep cases
  with a previously unattested true name in the denominator.
- Locate the first occurrence of exact `S` on a page. If within `L ( S )`
  contract that entire span, including instances where a component of `L` itself
  spells `S`. If the first use starts `S ( L )`, this is an immediate label. If
  a link comes later on that page, use the first `S` unchanged and the later
  pairing as the check. Otherwise preserve the first use as plain or
  conflicting.
- The writer receives `S`, the preceding **96 corpus tokens** at most, folded
  and in article order, and how many of these come from the same paragraph. For
  the contraction this ends **before** the entire span. The label, article, cut,
  next word, presence of parentheses and kind of case are unavailable. Every
  eligible prompt goes through the same writer, even if we later lack a way to
  check its name. Record and digest these answers before scoring. The extractor
  necessarily visits the full article to prepare the checks.
- Screen the expansion panels for a complete earlier literal occurrence of the
  reference name in any paragraph or in the joined visible passage, ignoring
  case. This applies to evaluation, including the constructed panel. It does not
  screen out partial cues such as one component of the name.
- Score a following Mass exactly after case folding, including punctuation and
  paragraph End. For contraction this is the position after the closing
  parenthesis. Omit immediate labels from continuation tests because their next
  position is fixed by construction. **Bare** includes plain and later uses,
  even where a label was seen before. It excludes conflicting cases. The
  separate **later** panel always applies the earlier-name screen.

## Reading a short Mass

Use the same first-use procedure on training examples. For each eligible `S`,
align every consistently paired page to that Mass. Compare the following ways to
choose among the previously observed names.

- **Common** selects the most widely attested. **Literal** counts how many
  distinct words from the name occur in the preceding passage.
- **Passage** counts distinct alphanumeric spellings shared with one training
  passage, allowing any earlier offset within the visible 96 positions. Keep all
  training pages tied for the largest count.
- **Align** breaks that page tie by the number of exact signed matches among
  offsets −1 through −8 in this paragraph, including Start when in range. Count
  punctuation here. Choose the name supplied by the largest number of the
  remaining pages. Break name ties by the overall training page count, then by
  lexicographic order of folded names.
- **Signed** uses the offset stage alone. **Reverse** reverses the order of up
  to eight visible tokens for this stage, leaving Start fixed. **Near** counts
  distinct shared spellings over those tokens without offsets or Start.
- **Phrase** first compares distinct ordered pairs of adjacent alphanumeric
  tokens in the 96 positions, then uses passage. Positions from successive
  paragraphs abut in this view. **Separate** gives credit for any visible
  alphanumeric word seen anywhere among the training passages of a name,
  allowing each match to come from a different page. **Exclusive** counts
  visible words seen with that name on at least two pages and with no other name
  for this `S`. **Omit** runs passage after dropping every word that is part of
  any candidate name for `S`.
- **Rotate** gives each aligned training page the reading of the next page in a
  fixed order by SHA-256 of the zero-based split page number in decimal,
  wrapping around within the same `S`. Counts of names stay fixed. When a name
  is frequent many assignments may happen to stay the same.

Independently find the first occurrence of each candidate name in each training
article **without** its exact short spelling anywhere on the page. Require an
exact case variant previously found in a consistent link. **Volume** uses counts
of these pages. **Position** uses the longest matching left interval of one to
three positions with at least one name witnessed on two pages, including Start
where applicable. Use the leading name by count there, breaking ties
lexicographically. Fall back to volume and then common if needed. **Confirmed**
restricts align’s tied pages to those whose reading has two such witnesses at
that longest positive length when this leaves at least one page.

## Moving the origin

- **Raw** records the right neighbor of the untouched first `S` in each training
  page. **Plain** omits conflicting pages and first occurrences explicitly
  paired with an adjacent name. Take the longest matching preceding interval of
  up to three positions in which one follower appeared on at least two pages.
  Include Start when in range. Fall back to the counts without preceding
  positions, then to raw if needed. Propose the most attested follower, breaking
  ties lexicographically with End first.
- Record the first subsequent use of the same `S` after the complete first link
  and outside every such link. Assign it that page’s consistent reading.
  **Chosen** keeps plain’s proposal if it has ever followed such a subsequent
  use with the reading inferred by align. Otherwise choose the leading plain
  candidate with at least two such witnesses, retaining plain if none. Check the
  same rule pooling all these uses, taking the common name, rotating the labels
  within subsequent uses, looking one position before the subsequent use, or
  using the follower of contracted definitions. Also report direct choices from
  subsequent counts and using these counts just to resolve plain ties.
- **Full_read** uses the full names in independent training articles without
  `S`. Use the same interval rule as raw and move the origin to the whole name
  inferred by align. Use plain if the name has no such witnesses. Compare with
  pooling all names, taking the common, rotated, position or confirmed reading.
  For a pooled count each page votes at most once per preceding interval and
  follower. **Closer** switches from plain only for a strictly longer supported
  interval lacking plain’s proposal. **Ties** uses the new counts only to choose
  between equal plain counts.
- As a diagnostic after writing, rerun the chosen restriction with the supplied
  reference label. Missing evidence falls back to plain. The correct label is
  unavailable to the open writer.

## Checks and sensitivity

Report exact counts and paired gains and losses. For the primary comparisons
also give the difference weighting short spellings equally and the range of net
gains after dropping any one spelling. Repeated spellings, related pages,
formulaic passages and overlapping panels prevent treating all rows as
independent draws.

- For two different reference names of the same `S`, see how often the two open
  proposals are both right or both crossed. Use at most one pair per spelling
  and panel. Order by SHA-256 of the decimal `page/row/cut` positions. Take the
  first case and the first subsequent case with a different name.
- For the restricted continuation test choose the first pair in that order with
  both different names and different next tokens, considering all combinations.
  Separate later and contracted cases. Give one point for each offered next
  token observed at +1 relative to the assigned name in an article without `S`.
  Compare original and swapped allocations on these same names. Report more,
  tied and fewer, including when both readings or both permissions coincide.
  Repeat at −1, on subsequent short uses, with rotated links, and with two
  witnesses required. Show inferred, supplied and rotated names separately. Also
  report the subset of those pairs with both followers alphabetic.
- Inspect cases with at least five earlier positions in the paragraph. Search
  **every** training paragraph irrespective of letter case for those five
  immediately followed by either `S` or the reference `L`. Also examine
  alphabetic next tokens never found immediately after `S` anywhere in training.
  These post-scoring overlap checks never inform a proposal. Report the smaller
  checks for a five-token match in just the aligned training pages, complete
  absence of any candidate component, changed names, recoverable references and
  alphabetic targets separately.
- To check the later labels themselves, take the first 120 eligible later cases
  by the same hash order, skipping repeated spellings and articles. Show a
  reader one candidate at a time, with up to 24 tokens on either side in that
  paragraph. Clip the passage at surrounding literal options and before any
  later link. Test the later label, the most frequent different training name,
  align and common. Reuse identical judgments within a case. Assign two fresh AI
  reader sessions per distinct display, with no session seeing another proposal
  for that case. Readers see no method or reference flags. Record likely same
  identity (Y), incompatible (N), uncertain (U) and unreadable (X). Report
  ratings and agreements including uncertainty, using every selected item. These
  readers may have prior knowledge and share a model. Their judgments check
  plausibility only and never enter training or selection.
