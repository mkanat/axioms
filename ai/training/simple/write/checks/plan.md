# Checking whether the two positions really matter

[Similarity from Symbols](../../../../symbols.md#alignment-of-collections)
allows the two ends of a Collection to keep their relative order even as the
distance between them changes. The [writer](../design.md) asks whether both ends
of an interval in one paragraph tell us where to resume in a paragraph written
in another register. The line pair supplies a possible shared subject. Our check
of this particular rule uses no information about grammar, titles or article
labels. Only the [two English introductions](../../../corpus/simple/plan.md)
enter the calculation.

This plan precedes any inspection of these pairs by the checker. The checker
received the design, the decisions to reproduce and a transcript that included
parts of the implementation. The second implementation is a check of the
arithmetic and experimental accounting. It shares the same hypothesis and
samples.

## A second calculation

1. As each word of the Simple opening arrives, keep the length of the longest
   contiguous agreement ending at **each** source occurrence. An occurrence
   extends the previous length one place to its left. This way the computation
   can still extend a match that lost a tie on a previous step.
2. For a tie at opening length `n` choose the source count closest to
   `a + n − b`, where `a` and `b` count through the two most recent aligned
   positions, initially zero. Then choose the closest count to `n` and finally
   the earliest count. With no matching occurrence, leave `a` and `b` alone and
   skip this question.
3. A possible omission starts at source index `u` immediately after the winning
   match. Check widths 2 to 64 which still leave an actual word at `d` after the
   interval. For each pair `source[u]` and `source[d−1]` use the earliest
   possible `d`. The question is whether the Simple author continued with the
   two positions starting at `d` and a first word different from `source[u]`.
   The second position may be End.
4. To avoid storing every pair of words, first work backwards from potentially
   successful continuations in training. Take **all** occurrences of the
   author's next word in range with the following position also correct. This
   includes later occurrences which could disqualify themselves. Discard only
   keys with fewer than three possible supporting articles. The second pass
   starts over at every opening, including failures and immediate Ends. For each
   key, count just its first actual opportunity per training article.
5. Require a positive answer on at least three articles and more than half the
   opportunities, with at least two different positive widths. On new pages
   inspect all the retained keys. Prefer more positive articles, fewer
   opportunities and then earlier `d`. Save the proposals in request order
   before comparing them to the writer's claims or the authors' answers. Audit
   the page, opening, source positions, most frequent width, support, total,
   width diversity and novelty of the first word after the interval. A word here
   is new relative only to positive placements **at this key**.

## Accounting

Use all nonempty pairs for questions, retaining a count of the exclusions. Train
on the primary training pairs only. Keep calibration, development, reserve and
test separate, with different titles in separate reports. Use all cuts after at
least one supplied position, including the last cut.

- Count author continuations absent from the supplied source, including words
  missing altogether and pairs made from words present but never together in the
  required order. No writer that simply resumes in the source can recover all of
  these.
- At every proposed transfer compare `d` against keeping the source unchanged at
  `u` and against `u` plus the most frequent positive training width. Resolve a
  tied width by earliest positive example. Include next, two real positions, and
  two positions through any earlier End. Report gains and losses on the same
  questions. Also count what happens when the author really did keep `source[u]`
  or stopped there. These are checks after writing.
- Keep the first transfer per article before testing how much text remains, and
  the first per key. Compare positive widths seen and unseen in training, modal
  and other widths, and the effect of removing the key with most positive
  training examples. Count distinctly how much depends on punctuation, letters
  and digits. A correct transfer can merely recover a repeated template, and
  even an exact continuation does not establish equivalent Meaning.

For the comparison beyond the last Mass, an offset exactly at End predicts End.
One beyond End abstains. As a sensitivity check, also let an overshoot return to
the literal source position. In an exploratory comparison, start at each
indicated position and then retain the next six tokens containing any Unicode
letter or number. Require six such tokens on the author's side. This strips much
of the punctuation that could otherwise make two questions look alike. The
choice of the original position still used every token.
