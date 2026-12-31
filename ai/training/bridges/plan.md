# Do inferred Meanings help us predict a new position?

## What would change our minds?

[Similarity from Symbols](../../symbols.md) suggests using shared positions to
propose similar Meanings, then using those Meanings as origins for new
positional alignments. An easier explanation for a success is that two words
have a similar role. How much of the result can we obtain that way alone?

1. Can we get better evidence of shared Meaning from other utterances when **all
   four words already occupy the exact same place**?
2. In unrelated books, can we predict where those four words will turn up next
   by borrowing a position from the proposed partner? Compare with every other
   possible pairing, keeping the same words, donors, positions, testing
   opportunities and number of proposals.
3. What happens if we supply an independent decision about Meaning? How much do
   the results depend on spelling, witnesses in a different sense and direct
   positional evidence in the new domain?

We planned these comparisons after inspecting the supplies and example pairings
in short English utterances and before testing transfers, reading the judgments
or inspecting independent links for the groups. Other studies in this repository
have used each of the original sources.

## What the writer sees

- **A.** English Tatoeba training rows, with punctuation and case folded. Use no
  translation, name, grammar or link information. A frame is the entire
  utterance with one letter-initial token absent at a fixed position. Require at
  least three other letter-initial tokens. Deduplicate identical occupants.
- **B.** PG-19 training books in the prepared order, up to and including the
  first book taking us to 100 million tokens. Use whole books, retaining
  paragraph boundaries. Count case-folded tokens. Keep the later books for C.
- **C.** The remaining training books, used only to check proposed positions.
  Each probe asks about an adjacency entirely absent for its recipient
  throughout A and B. This excludes plain repetition of the proposed span.
  Different books need not be independent works. Report multiple-book support.
- **D.** Separate blind judgments of how the words in A are used. As another
  check use the much sparser direct or multiply shared Tatoeba links in
  development and test. Keep these out of the primary inference.

## Freeze the four words

For each frame admitting four to twelve occupants, take all sets of four
eligible spellings. Eligible spellings have at least three ASCII letters and
nothing else, at least twenty appearances in A, more lowercase than capitalized
initial letters away from the start there, and at least fifty occurrences in the
first 100 million tokens of B (including the last paragraph). Keep the first
example frame from the enumeration per set, including any larger frames only in
raw observations.

A second, narrow frame admits just two distinct occupants in A. Count all such
frames shared by $x$ and $y$ and call the result $c$. For each pair use
$c/(f(x)+f(y)-c)$ with whole-corpus A frequencies, a special case of the
[exchange comparison](../rephrase/methods.md). Each set permits three ways to
pair up the four words. Choose the pairing with the largest **smaller** share.
Require a unique winner with evidence for both pairs.

Keep sets in descending order of that winning share. Break ties alphabetically
by the sorted four spellings. Never reuse a selected word in a different set.
This deliberately favors the proposed rule. Report its coverage and an
independent check with a less selective rule where feasible. Always keep a
word's position relative to itself out of the test.

## Predict new positions

For each of the four words as donor take its alphabetic neighbors in B, first at
+1, then separately at -1. Exclude all four spellings themselves. Require the
proposed position to have appeared in **at least two different B books** with
the donor, nowhere in B with any of the other three words, and nowhere in A with
any of the four. Rank by distinct B books, then earliest position. Keep up to
five. No confirmation from C can change this list.

Each of the three pairings gives every donor a different recipient. Transfer the
proposed position unchanged. The primary result is the number of new +1
adjacencies found in **at least two C books**, comparing the learned pairing
with the mean of the two alternatives. Report attempts, coverage, misses and
sets won, lost or tied as well. Separately check the first proposal, any single
C appearance, -1 and the signs reversed in C. Do not fold any of these back into
the primary rule.

On the very same proposed adjacencies compare pairing by frequency similarity,
shared signed neighbors, raw narrow-frame count, spelling, alignment in B, and
by the actual occurrence of the proposed words at distances two and three from
the recipient in B, without inferring a partner. Use the smaller of the two pair
scores for choosing a pairing, with ties sharing credit. Show the price of
matching quotas for these controls if a direct decision can do better.

## Test Meaning independently

Read all six possible exchanges in each common A frame without disclosing the
pairings, numbers or book evidence. Use two new readers per item, one display
from any given set per reader, with judgments of form and of whether the two
statements are interchangeable in that use. Count agreement and conservative
readings. Compare each pairing on both exchanges. Try allowing the judgments
themselves to select a pairing for B, independent of C. Report how often the
outside links from D corroborate exchanges and how limited their coverage is.

Finally inspect new uses in B with separate readers. Compare transferring the
word into a donor passage with both alternatives on exactly the same passage.
Check form separately from preservation of the assertion. These are tests of the
proposed interpretation of an observed position. In particular, repeating an
adjacency in C would still leave open what the words meant there.

## Implementation choices before checking C

The following rules reflect the available positions in A and B. The main list
has 410 groups and 6,801 offered followers. We have finished checking the
inputs, including all 20,403 recipient positions against A and B. The blind
readings have begun. We have not yet collected their labels or counted their
outcomes.

- Use a second grouping in which a content digest orders all sets before
  checking for a winner. This gives 857 groups, including 65 with a unique
  pairing. Report the unresolved cases as abstentions and the comparison on the
  resolved cases. These panels can overlap.
- Frequency scores divide the smaller by the larger. Spelling uses twice the
  length of the longest common ordered subsequence of letters divided by the
  combined lengths. A further screen considers groups with no common
  three-letter beginning or ending, no full spelling included in another in
  order and no two spellings within one changed letter. Report this screen
  independently of the main result.
- To compare neighbors, for each signed column take the fraction of that word's
  occurrences found there. Add the smaller fractions across common columns and
  divide by two. Keep edge marks and punctuation. Compare with the positions for
  one member reversed. For the more direct test, count how many transfers in the
  given direction, in either half of a pair, can find their new word two or
  three places from the recipient on the same side in B. Use the smaller of the
  pair counts.
- The readers can give S for substantially the same message, C for close senses
  with a change to the claim, O for explicit opposition, U for other different
  Meanings, X when at least one statement is unusable. In decreasing order of
  preference take two S, both S or C, neither X, then all other judgments. A
  proposed pairing gets the lower of the two pair grades, as in selection by
  positions. Report strict and broader criteria separately.
- For the independent B reading examine the first witness of each offered
  follower. Start with rank one and order equal ranks by a digest of position.
  Use the first available span of 5–22 letter-initial tokens with only commas as
  other interior marks, up to 25 tokens before a period, question mark or
  exclamation point. Start after such a mark or at the paragraph start. Require
  just one occurrence from the set. For each of 400 usable sets, read all three
  new occupants against that same original. Keep all 410 sets in the main
  denominator. These readings cannot affect generation.
