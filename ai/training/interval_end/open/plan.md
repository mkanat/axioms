# One writer for open paragraphs

Set this procedure after the first [four panels](../after/README.md) and a new
development run. The previous studies found two helpful decisions. While an
interval is open, keep a different local answer if the exact prefix has always
continued differently. After the interval closes, retain the opening and closing
Masses when choosing the next word. Do these decisions work together? Does an
earlier closing still help when the prompt supplies more words after it?

The [writer](write.py) receives only a prompt. It cannot tell which words were
newly written and which were supplied by the reader. Everything below uses
earlier observations in the same B as before. The base study and the follow-up
have their own frozen procedures.

## Where to look

Use every paragraph prefix of at least four tokens, including paragraphs that
turn out to end there. The primary comparison retains requests ending in a known
alphabetic x as before. Also score **all** prefixes, including marks and unknown
spellings. A request ending in an unknown spelling uses the +2 column from the
penultimate token or abstains without evidence. A mark can be part of a
continuation after an earlier closing. Only known words can trigger the pending
rule.

Reserve ranks 1,025–1,280 and 1,281–1,536 in the original
[digest order](../population.py) for the fifth and sixth panels. Retain the
[same screen](scan.py) against B, development, test and every earlier reserved
book, including those excluded. These books may have appeared as witnesses in
other studies. We have not tested this procedure on either panel. Learn no
counts from the prompts.

## At each position

Keep at most 15 tokens. Local uses the longest supported exact suffix of one to
three tokens. Independently consider both directions of time relative to a
potential closing z.

- **Pending** uses Firm from the [interval plan](../plan.md) to close U G with
  z, including the inferred final role of G's last word. Suppress its winner
  whenever U G had witnesses and U G z had none. For comparison keep original
  Firm, and separately change the role split to the exposure control tested in
  that plan while keeping the veto.
- **Now** uses Start from the [continuation plan](../after/plan.md) immediately
  after a visible z. **Older** uses that same rule for each z one through four
  tokens back. Given `U G z T`, require a witness for T in full after z in that
  interval. For each such z use the same opening preference as before, longer U
  then nearer U. Among the B observations of U closing with z, try matching G's
  first Mass, then let G vary freely with insufficient support. Require the
  length of the prompt through z to be at least five and the last Mass of G to
  be a known alphabetic word. Require at least eight witnesses of the applicable
  context and the winner in two books.
- **Joint** is the main writer. Compare Pending, Now and Older. Every proposal
  needs a higher observed fraction than Local. Choose the largest fraction,
  breaking ties by more hits, more recent z, wider U, nearer distance between U
  and z, then earlier B spelling. A proposal can agree with Local.
- Compare Joint against Pending plus Now alone and Now plus Older alone.
  **Guard** also rejects proposals after z whenever U G z T was observed but
  never had the proposed continuation. **Combined** and **Exposure** use the
  exposure split in place of the final role in Joint and Guard respectively. On
  development, Combined did best for one position. We keep Joint primary to test
  the recursive use of position. Guard cost some hits on development.
- On every position changed by at least one of these four combined writers,
  allow a direct control the same 15 tokens. Prefer the longest exact suffix
  with eight observations and its winner in two books, otherwise Local. This
  tests for a simpler explanation on the very prompts we change. It is a
  conditional comparison.

## Check every exact prefix

Predict and store the first token at every position before scoring. For an exact
match through k positions, the first must agree. If the match is End the
completion is correct. Otherwise the writer now sees exactly the next tested
prefix, including any truncation of the visible window, and must agree through
k−1 there. A first miss makes the entire exact comparison fail. This gives
[exact counts](chain.py) for every request through one, two, three and six
positions, including prompts where answers later diverge. It cannot tell us what
was written after a miss.

As a separate check, have each rule write up to six tokens or End **on its own
outputs** for every position changed by any of the four combined writers. Also
do this for every 32nd request in each book starting with the first. Require the
two ways of scoring to agree on every such path and horizon. Report repetition
in actual outputs and distinguish matched early End from full-length references.
The middle 80% of books by paragraph index with at least six tokens available is
the main check against publication credits and short paragraphs.

Measure the contribution from an earlier closing with T nonempty and compare
against the longer exact control. Separate cases where the entire origin is new,
those where the new adjacency lacks a witness, conflicts between earlier and
later proposals and sensitivity to individual books and spellings. Claims about
multi-token gains should use all requests, with changes reported separately.
