# Are repeated substitutions evidence of shared Meaning?

Two writers may put two different words in exactly the same positions. A later
version of a paragraph offers a stronger possibility. One writer may have
replaced one word with the other **in that use**. What does this extra evidence
buy? Does a third occupant let us align two spellings that never exchanged
places in our observations? Can the result help write a changed passage?

This is an experiment in
[Similarity from Symbols](../../../symbols.md#alignment-by-mass). All support
comes from observed Masses, positions relative to the ends of Collections, and
numbers of articles or distinct shared positions. The choice of which alignments
to examine, their size limits, data selection and tie decisions are
experimental. We use no supplied grammar, definitions, senses or list of
permitted changes. We treat paragraph correspondence in
[two snapshots](../../corpus/revisions/README.md) as an observed document
boundary. Article numbers separate independent witnesses.

The plan follows a rehearsal using **only development pages** for training and
evaluation, then a full training run and development checks of writing,
assignment and transfer. Earlier studies of
[alternative names](../../alternates/README.md) and
[opposition](../../lexicon/opposites/README.md) informed the spelling tests and
evaluation questions. We have seen their findings. This study reserves the
dictionary, link comparisons and blinded readings for evaluation only. Keep the
final test pages closed until all rules and the evaluation program have been
fixed. Record proposals before joining external labels.

## What counts as improvement?

Use the following comparisons first. The rest diagnose coverage, matched
exposure, repetition or sensitivity to the particular position rule. The
indirect inventory has a different set of possible answers and is always scored
separately. Comparing its percentages directly with the observed inventory would
confound the mechanism with the questions.

| Question                                                               | Primary comparison                                                                                                              | Unit                                                                          |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| Does exchange evidence distinguish dictionary synonyms from opposites? | Page count, or shared substitutes for indirect proposals, against signed agreement                                              | Average within each original spelling, then average across original spellings |
| Do two displays point to one page?                                     | Same comparison on test displays with unambiguous targets                                                                       | Original spelling                                                             |
| Does the proposed change preserve the claim?                           | Both readers choose E for the preferred exchange versus both choosing E for the stronger positional rival                       | One article and three expressions whose words are never reused                |
| Which replacements actually occurred?                                  | Direct pages against signed agreement in the strict two-neighbor panel                                                          | Pair of articles                                                              |
| Can a proposed partner license a new position?                         | Partner's signed evidence in the fresh panel against the forced tie and the ordinary partner control                            | Pair of articles                                                              |
| Can we supply the actual replacement?                                  | Ranked versus common at equal coverage on all changes. For unobserved pairs, joint versus intermediary count at equal coverage. | Exact changed span, also broken down by source spelling and page              |

Keep abstentions in the denominator. A paired assignment or a preference between
two labeled partners gives half credit for ties. A tied or missing response in
open writing receives zero. A substitution earns full preservation credit only
when both readers judge it equivalent. Report the raw denominators, including
unknowns on the open evaluations. Repeated use of a word, author or editorial
convention can correlate observations across different articles. Report disjoint
spellings, agreement and concentration checks instead of treating each
observation as independent.

## Finding two different Masses in the same positions

Use the high-confidence matched paragraph rows, omitting the separate
first-paragraph inventory. Keep all positions, including punctuation. Mark Start
and End once each. Find exchanges of this form in the two versions of one
paragraph, allowing arbitrary text outside these positions.

| Version       | −2 | −1 | Occupant | +1 | +2 |
| ------------- | -- | -- | -------- | -- | -- |
| November 2023 | L  | M  | X        | N  | O  |
| May 2026      | L  | M  | Y        | N  | O  |

1. Let X and Y each occupy one through three Masses. Express the left positions
   from their first Mass and the right positions from their last. Thus a
   Collection can change width. L, M, N and O match literally including case.
   The first Mass of X differs from the first of Y and likewise the last. The
   four exterior Masses must specify **one** such interval in each paragraph,
   counting possible widths before checking the occupants. Reject both proposals
   in any overlap or crossing.
2. Require alphabetic words in X and Y both before and after folding case, at
   least two characters per occupant and no word common to X and Y after
   folding. Compare the retained spellings and surrounding Masses with case
   folded from now on. Keep separate counts for changes with both occupants
   lowercase, both capitalized, of different widths, at the same distance from
   Start, and where the entire rest of the paragraph matches. For the **strict**
   subset require at least four letters in each and no common run of three
   consecutive letters even across word boundaries after removing spaces.
3. Count different **pages** supporting the unordered exchange, both directions
   separately and uses regardless of page. Also count different surroundings,
   first using all four positions, then only M and N. Cap this evidence at the
   number of pages. For mutual support take the minimum of the two directional
   page counts and half the total distinct pages rounded down. This is the
   largest number that can be supported in each direction with all pages
   distinct. A stricter two-order test requires witnesses on separate pages with
   no shared exterior word. A reversed lookup of the same observation supplies
   no extra direction.
4. Use each possible substitute Z as a new origin. Count how many such Z's
   support **both** X and Y, restricting each arm to at least two pages. Require
   at least four pages in their union so two per arm can all be independent.
   Restrict Z to at most 64 partners with this support. Exclude every pair X, Y
   observed in either order even once. Apply the same spelling screens to X and
   Y. Keep separate counts for X and Y replacing Z, X and Y replaced by Z,
   either order of a chain like X → Z → Y, or both directions on both arms. A
   specific order needs witnesses on at least two distinct pages for the two
   stated directions. Mutual support on both arms requires four different pages,
   one for each direction on each arm. Also compare the largest value of the
   weaker arm's page count. An indirect pair is new under **this search**, which
   can miss occurrences elsewhere.

## Independent Mobility evidence

Separate out every article that contributed even one eligible change, including
those omitted by the strict spelling screen. Use only completely unchanged
paragraphs from the remaining paired articles. Count the number of pages where
each candidate spelling occurs. On each page keep its first use, on at most 64
different pages per spelling chosen by a fixed permutation of the article
numbers. For every comparison remove **all** pages common to the two samples
before looking at the positions.

For X and Y count how many distinct pairs of a Mass and a signed offset occur in
both sets at −2, −1, +1 and +2. A token is counted at most once per offset. This
is the primary ordinary-position comparison. Also count shared words without
positions, exact pairs of immediate neighbours or of outer neighbours from one
occurrence on each side, and reflection of the columns. Retain prevalence in
this separate sample as another control. This comparison uses ordinary positions
away from any detected substitution, with less evidence for many rare words. It
can be affected by the kinds of articles that remained unchanged.

## Checking inferred Meaning

Save support for **every** pair and a single partner per X and rule, abstaining
on zero or tied top counts. Score the direct and indirect inventories
separately. Use the complete alphabetic inventories first, then the strict
subsets. Also report how many starting words have multiple options.

- Use [English Wiktionary](../../corpus/entries/README.md) to check proposed
  synonyms against explicit antonyms. Take exact lowercase, case-sensitive
  spellings at a sense in either direction, excluding any separate source on the
  entry or relation and any conflict in unmarked senses or whole entries. Repeat
  the comparison for assignments with both relations outgoing in one sense.
  Check the subset where the same directed relation in each pair also has a
  [literal marker in the source](../../corpus/entries/markup/README.md).
  Additionally require both outgoing markers at a single definition and
  extraction at a single sense. Missing or conflicting links are unresolved.
- Use [2026 editorial references](../../corpus/links/README.md) independently on
  held-out articles. Require every retained display of a spelling in the split
  to resolve to one exact page. A conflicting or unresolved display disqualifies
  it. Remove repeated paragraphs as witnesses, retaining their conflicts.
  Require two distinct witnessing articles for the two spellings and three
  across any triple. Compare a partner linked to X's destination with one linked
  elsewhere. Repeat requiring two witnesses per spelling, and where neither pair
  was checkable on development pages. Shared destination and lexical equivalence
  are different checks. Names may share a broader topic, redirect to different
  pages, or have many senses.

For each starting X compare each positively labeled partner with each negatively
labeled one, awarding one point when support is higher, half when equal and zero
when lower. **Average first within X, then across X's**. Report raw wins and
ties too. Direct primary support is page count, indirect primary support is the
number of shared substitutes, both against ordinary signed positions. Compare
subsets where the rivals' ordinary exposures agree within twofold and both are
positive, then likewise for signed overlap. Separately keep one comparison per
distinct triple of unused spellings in fixed hash order. Subgroup counts can
overlap. List both the coverage and known outcomes of open choices. No success
rate is inferred for unchecked spelling pairs.

Control for the opportunity to be exchanged. Compare rivals with positive
numbers of other partners within twofold, counting possible intermediaries in
the indirect study. Also pair this restriction with matched ordinary frequencies
or with a full 64 ordinary pages for **all three words**, with neither
comparison losing any pages to the joint article exclusion. Report a lowercase
panel requiring a lowercase exchange for each pair directly, or for each of the
three words separately in the indirect study.

## Preserving an assertion outside the revisions

Draw separate [blind readings](rubric.md) for direct and indirect pairs. For
each X consider only partners passing the strict screen with X, with at least
eight ordinary pages and lowercase evidence as above. From this pool choose the
unique leader by the primary support. Require at least two support units for the
winner, including two different near surroundings for a direct winner. Require
the rival to have **higher** signed agreement with X, strict spelling separation
from the leader, ordinary pages within a factor of four of the leader's and the
same word count. Choose the strongest signed rival satisfying these conditions,
breaking ties by its primary support, then earlier spelling ID.

Take an **unchanged** held-out paragraph clear of the shared repetition screen,
X in lowercase once, no occurrence of either rival, and four words or more on
each side counting punctuation. Exclude any immediate pair of neighbours
previously observed at an exchange involving X. Draw one context per comparison
by a fixed hash, then up to 128 direct and 96 indirect comparisons in hash
order, without reusing an article or any word in X or the rival Collections
anywhere in the two panels. Show up to 14 positions on each side. Randomize the
alternatives and packet order by separate fixed hashes. Two fresh agents judge
each single substitution. No session sees both alternatives for an item. The
primary outcome requires **both readers to accept fluent expression and
preservation of the assertion**. They are independent sessions in the same model
family. Report agreement, paired wins and losses, and effects on fluent
expression and partial overlap separately.

## Testing a corresponding position

Pair two actual held-out changes A → X and B → Y on different pages. Require
four distinct terms, with A, B having the same width and capitalization pattern,
likewise X, Y, and matching immediate neighbour words on the two pages. Require
the same spelling eligibility for all four possible changes. Ask which pairing
occurred, giving the four terms in randomized arrangement and no other text.
Each interpretation preserves **every word total and both adjacent positions**.
Choose the larger sum of supports. A pure prevalence vote must tie. Keep the
strict spelling panel as primary, with one use per article in hash order. Also
remove any reuse of a spelling, match all four exterior words, or loosen the
spelling restriction.

Compare sum of page support with sum of signed agreement, unsigned agreement,
other origins and count of matching letters at each end separately. The last
test counts an overlap twice if aligned from both ends. The rehearsal showed
that letters alone can do well here. Draw a further strict panel requiring both
possible assignments to agree in total letter-position support **and** total
absolute letter-length difference. Measure wins, ties and losses, with half
credit for ties. Repeat on the subset where all four spellings were in training
and no direct exchange occurred under either assignment. This tests which words
correspond in actual changes. Even perfect assignment could recover changes of
fact.

## Returning from a possible Meaning to Mobility

Use a partner suggested by the exchanges to predict positions of the original
word in ordinary unchanged paragraphs. This tests the proposed
[return step](../../../symbols.md#a-recursive-process-for-learning). The partner
is a **hypothesis** about Meaning. No dictionary, destination or reader decision
enters the choice.

For each original A, take the one partner with greatest direct page support, or
greatest number of different intermediaries in a separate indirect trial.
Require at least two units of support and a unique leader. Choose only among
strict pairs with lowercase evidence as in the reading trial. Require A and each
proposed partner to have a full ordinary sample of 64 pages and to share at most
16 sampled pages. Use A's 64 pages, then for each partner the first 48 in the
sampling order after excluding every page also in A's sample. Compare against
partners chosen by ordinary signed agreement, and by overall ordinary
prevalence. For these controls resolve ties by the exchange support then
earliest spelling ID.

Draw ordinary uses of A in lowercase with two visible words on either side,
counting punctuation. Use unchanged held-out paragraphs outside the repetition
screen, first use per article and up to 64 articles per A by hash. Match two
different articles with **identical immediate neighbors** and the same word
count for A and B. Both outer positions must differ across the articles. Require
strict spelling separation between every pair of terms in the set of A, B and
their two preferred partners. Neither outer position may equal a component of
any of these terms. Try only adjacent uses in a circle ordered by a fixed hash
within each group of matches. Select pairs in another hash order, without
reusing any articles. Repeat excluding reuse of any of the four terms.

| Site | −2 | −1 | Hidden occupant | +1 | +2 |
| ---- | -- | -- | --------------- | -- | -- |
| 1    | L  | M  | A or B          | N  | R  |
| 2    | U  | M  | B or A          | N  | V  |

Predict the assignment from the four variable outer words and the two original
terms, after randomizing arrangement. For both possible assignments, count
signed positions occupied by each original's preferred partner, giving at most
one vote to each of the four positions. Choose the assignment with more votes.
Count wins, ties and losses, with ties worth half credit. **Primary panel**
requires that none of the four outer positions has occurred for **either**
original term in its 64 retained ordinary uses or any of its eligible exchanges.
This restriction applies symmetrically to both assignments. It concerns observed
positions in this inventory, with potential unseen uses elsewhere.

Also draw a panel allowing already observed positions and test using a partner
to break ties in the original's own evidence. Compare ordinary agreement and
prevalence as ways to choose a partner, wrong distance, reflected positions,
ignoring sign, and requiring both outer positions in one row. Record when the
signed preference would change the partner. For ordinary and prevalence controls
also require a different choice and enforce the same spelling exclusions on the
new partners. Check unsigned, immediate and any of the four positions for the
original terms. Keep a panel with no occurrence of any outer word in **any** of
the four retained positions of either original, including exchange observations.
Repeat that check requiring all four words in the ordinary or exchange position
vocabulary. Recheck after balancing letter agreement and absolute length
difference between the original terms and partners as in the assignment study.
Separately keep items where no outer word shares a three-letter run with any of
the four terms, then require equal counts of matching letters at either end of
the originals and outer words under either assignment.

Development suggested two additional checks. First, one informative site can
decide the pair by elimination. Require both partners separately to favor the
same assignment. Second, the original term's own exchange contexts and its
ordinary evidence at other offsets can be informative. Break ties in its own
signed positions by its observed exchanges, then by agreement anywhere in the
four ordinary positions. Measure what trying the partner after all three
decisions still contributes. Keep these last checks secondary.

## Writing an altered expression

Give the writer **X and the four exterior words only**, in their old positions.
We tell it that an exchange of the stated kind took place there. No Y, new
length or list of candidates is available. This is conditional construction, a
different problem from unmarked open completion of an arbitrary prefix. Count
exact entire Y, its first token and its width separately on **all** eligible
sites, treating abstention as a miss.

Use every earlier observed partner of X. Compare each of the four exterior
positions at each exchange with the positions in this request, counting matches
of both Mass and position in a single occurrence. Choose the highest count, then
the most distinct pages reaching it, then most pages supporting the pair, then
earliest occurrence for that pair. Compare this **ranked** rule against the same
**common** choice without the position comparisons. Both allow either order,
with identical coverage. The rehearsal showed gains when ties abstained that
shrank under equal coverage. Keep that check separate. Compare the two nearest
positions, reflected positions, shared words ignoring order, and allowing
evidence for different positions to come from different rows. Check one
direction only and restricting to ordinary positions on independent pages. Keep
the roles separate from case and spelling controls.

Independently try partners learned via a third origin. Give priority to
agreement over four positions on a single ordinary page for a partner, then to
the number of intermediaries. Compare the latter alone, reflection and
prevalence. For the first three methods compare both abstaining on ties and
breaking ties by earliest spelling ID for equal coverage. Count cases where no
direct exchange has been observed in either order, then cases where the right
answer is reachable by this mechanism. Also use the indirect rule only when
there is no untied forward aligned choice, requiring an untied winner with at
least two intermediaries.

Compare paired gains and losses, affected pages, first answers per page and per
source, shifts of position or width, new neighbours and the strict spelling
screen. Remove the ten most helpful starting terms in a concentration check.
Keep an explicit comparison of revisions dated before October 2023 with those
from January 2024 or later. Changes in an old revision can reflect only
extraction differences or dating errors. Newer versions may also differ because
of either extraction or actual writing. Check the more recent, unrepeated
paragraphs separately for writing and assignment, requiring both pages for the
latter. In the writing trial also require new immediate neighbours, strict
spelling separation, then multiple direct partners to choose from.

## Verification

Recheck all development alignments, ordinary samples and comparison fields
against independent Python calculations. Before using the large data, give the
writer a smaller rehearsal holding out one in four development article numbers
by remainder. A second implementation receives the same requests and training
observations. Compare all 38 fields on all rehearsal questions. Repeat this
comparison on 4,096 questions per final split in original order, chosen by
smallest SHA-256 of the ASCII string
`writer-v1/{split}/{zero-based decimal request index}`. Keep held-out answers
and labels away from both implementations.
