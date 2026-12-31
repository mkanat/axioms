# Can positions in one pair of articles identify an answer in another?

The [earlier comparison of phrasings](../plan.md) got 15 of the 120 political
prefixes right and 15 crossed. It never changed answers when the requested role
changed. We use all 120 here for **development**. An independent writer selected
30 more people and supplied four prefixes for each with the same wording. We
know the design and that some names have initials. We have yet to read those
prefixes or answers. We will record the prediction files for both English
Wikipedia snapshots before opening the new key.

Our primary test is **how many of the 30 people get all four answers right** on
Structured. Count each first answer by exact folded spelling with the
encyclopedia tokenization. Also report hits, crossed answers, abstentions, pairs
correct on both phrasings, and changes giving both correct answers. Keep all
subjects, including missing titles. The earlier snapshot checks sensitivity to
the source. It shares articles with Structured.

## The rule

Read one prefix independently. Begin with the earlier subject choice. Extend to
the longest run of capitals and dots if it has more capitals. Try the original
introduction and any whose first ten positions include all known alphanumeric
Masses in that span. Prefer an opening with another distinctive prompt Mass,
then the earlier exact title, then title and opening agreement.

Find the distinctive origin nearest the visible span using the four rare Masses
outside it. Distinctive here means alphanumeric and occurring at most once per
thousand positions in the training text. At each occurrence look for the first
other eligible title up to eight places to the right before a stop. The row
heading supplies the second title. Assign them to the two prompt positions by
these conventions.

- With the visible span on the left, require the same Mass immediately before
  the origin if there was an intervening Mass. Require the last prompt Mass
  immediately before the observed title. Put that title in the open slot.
- With both slots on the right, check whether the Mass immediately before the
  visible span occurs between the origin and the observed title. If so, put the
  observed title in the visible slot. Otherwise put it in the open slot.

These are guesses about alignment. They require no vocabulary of roles.
Deduplicate the resulting ordered pairs of articles. Remove pairs containing the
selected subject article on either side.

Take the first 40 positions of each introduction. For every distinctive Mass
shared by a pair, look immediately left of its first occurrence on each side.
Count the distinct shared Masses giving each ordered pair of different left
neighbors. Take the pair with the largest count minus the count in reverse. No
numerical values or chronological order are supplied.

Return to the selected introduction. Retrieve any other eligible short title
with a shared distinctive prompt cue and a shared distinctive Mass one to five
places after either learned neighbor in both openings. Use the first 50
positions. Allow dots inside headings and require at least one usually
capitalized Mass. Exclude headings containing all the visible Masses or
contained in them.

The ordered prediction requires a shared Mass after the first learned neighbor
in the subject and after the second in the answer. Prefer a name mentioned
within 24 positions of the visible span. Then count the first occurrences of the
neighbors and intervals clear of either neighbor, up to four conditions in
total. Break ties by shared cue count, the best match within five signed places
around a shared cue, earlier joint position, shorter gaps and lexical order.
Abstain when there is no qualifying placement.

## Checks and development choices

Compare the previous joint rule and the same new candidate set with opposite
order, either order, identical neighbors, any placement, no preference for
nearby names, immediate adjacency only, or neighbors learned by rotating one
side of the witnessed pairs halfway. Also intersect the new candidates with the
original shortlist. Rotation keeps both lists of titles but changes which
introductions contribute together.

Separately, compare the saved ranks of the two references where both names are
in the candidate set. Keep ties distinct. This is a conditional diagnostic. The
key is never an input to generation. Audit repeated subjects, answers and
starts, heading availability and complete prompt occurrences.

We saw recurring shared Masses and different neighbors while reading the
development articles. We explored several rules for aligning the visible slot,
opening lengths of 30, 40 and 50, different filters for distinctive Masses,
title variants, direct and expanded retrieval and dozens of priority orders. The
final development count is 76 of 120 and 13 complete subjects. We do not claim
that these choices or their cutoffs follow uniquely from
[Similarity from Symbols](../../../symbols.md).
