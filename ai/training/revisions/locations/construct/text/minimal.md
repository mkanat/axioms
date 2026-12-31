# When interval wording and the embedded control differ

The [two rules](plan.md) first differ with **eight earlier words and seven
visible words**. Both lengths are minimal. Each letter represents a Mass.

```text
Earlier   A B B C A B B C
Visible   D C A B C A D
Wording   D C A B B C A D
Embedded  D C A B C A D
```

Neither `D` has a partner. Matching both the first visible `C` and last visible
`A` would use the adjacent middle `C A`, leaving no room between them. The
greatest alignments therefore match either `A B C A` or `C A B C`, each with two
choices of `B`. All four write the same text but place the extra `B` on
different sides of the visible `B`. Only Start and End are fixed origins, so the
embedded control falls back to gap agreement and inserts nothing.

## Why some positions must agree

Take a differing interval between consecutive **fixed origins**, pairs shared by
every greatest alignment. Any greatest local alignment can replace any other, so
treat the boundaries as Start and End. Count each occurrence in the prompt as
one **visible word**. An **embedding** chooses an increasing sequence of
positions in a longer text with exactly the visible words in order.

Of $m$ visible words, a greatest alignment matches $L < m$, since matching all
would always recover the earlier text. All greatest alignments write the same
text $T$, or both rules would use gap agreement. They embed the visible words in
order in $T$ in at least two ways, since identical positions would determine
every inserted run.

Mark in $T$ the $m-L$ words one greatest alignment leaves unmatched. The
unmarked words form a subsequence of the earlier text. Every embedding of the
visible words in $T$ must use every mark, since skipping one gives more than $L$
earlier partners. Each mark has a fixed visible index. If two embeddings used
indices $i < j$ there, taking the second through $i$ and the first thereafter
would skip the mark.

In any embedding, the selected unmarked words give a greatest alignment via
their earlier positions. Include Start and End as selected, unmarked boundaries.
Consider two consecutive selections. If both are unmarked, the alignment copies
the intervening text exactly, since each unmarked stretch follows consecutive
earlier positions. If either is marked, it transfers nothing. This covers two
neighboring marks, a marked first word after Start and a marked last word before
End. Skipping anything in such a gap would shorten the answer. Thus every
visible word left unmatched by **some** greatest alignment and its immediate
neighbors have fixed positions in every embedding in $T$.

## The repeated block

Around a word whose position varies, take the maximal run $R$ of visible words
matched by every greatest alignment. If $R$ touched Start, its last word would
have a fixed position in $T$ by the neighbor argument. Copying continuously from
Start would fix its earlier position too, giving an interior fixed origin.
Likewise $R$ cannot touch End.

Both ends of $R$ thus have fixed positions in $T$. The varying word lies
strictly inside, so $R$ has at least three words. The block $U$ spanned by $R$
in $T$ must be longer than $R$ to allow two embeddings. Every embedding of $R$
in $U$ keeps both endpoints, since it extends to an embedding in $T$.

Each alignment copies $U$ from consecutive earlier positions. Two copies must
start in different places, or the first pair would be fixed. A separation of one
or two would make $U$ constant or alternating by overlap. In a constant block
one could skip the first word. In an alternating block the earliest embedding
advances one step for a change and two for a repeat. Any larger step would move
the fixed last endpoint. Hence the starts differ by at least three.

## The two lower bounds

The alignment using the later copy must match more words before $R$. Suppose the
alignments using the earlier and later copies have $p$ and $q$ matches before
$R$, respectively. Follow the earlier alignment through the first word of $R$
and the later one thereafter. This gives $L+p-q$ pairs. If $p>q$ the result is
too long. If $p=q$ this is a greatest alignment copying a longer block between
the fixed positions in $T$. Both possibilities are excluded.

If only one visible word preceded $R$, the earlier alignment would skip it, so
$R$ would start second in $T$. The later alignment would match it, so the later
copy would start second in the earlier text, impossible with the required
separation. By reversal at least two words also follow $R$. This gives at least
$2+3+2=7$ visible words.

The earlier text needs at least $4+3=7$ words. With exactly seven, two four-word
copies overlap by one word. The middle word of the three-word $R$ must have two
possible positions. Thus, naming the distinct Masses `A` and `B`, we have $R$ =
`A B A` and earlier text `A B B A B B A`.

The earlier copy starts at the first word and the later copy ends at the last.
The later alignment must match all $k = L-3 > 0$ extra words before $R$ and the
earlier one matches $k$ after it. The former cannot use the first `A` for its
prefix. That pair could replace the first pair of the earlier alignment, leaving
the first word of $R$ unmatched. Likewise the suffix cannot use the last `A`.
Thus each side matches one or two copies of `B`. Combine both sides, numbering
earlier positions from one.

- For $k=1$, match the two sides at 2 and 5, and the last two words of $R$ at 3
  and 4.
- For $k=2$, match the sides at 2, 3 and 5, 6, and the last word of $R$ at 4.

Each alignment has $L$ pairs but skips the first word of $R$, a contradiction.
This proves the lower bound of eight earlier words.
