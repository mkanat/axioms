# How much of an exact reply was new?

The [study](../) supplies an entire account of the passage in another edition. A
writer can use that account to copy words. Even a complete ending with no
previously observed six-token run may consist of familiar shorter pieces.

## An example from the development books

In Romans 15:33 the source from Young's Literal Translation reads

> and the god of the peace be with you all . amen .

Given the six positions `now may the god of peace`, the writer produced

> be with you all . so be it . [End]

This matches the [Basic English data](../../../corpus/editions/) exactly. The
first five positions occur consecutively in the source. Two spellings, `so` and
`it`, are absent from the visible texts. Every run of six in the ending is
absent from those texts and all six training editions. The Nearby control also
got this ending right, even though it
[broke every discovered pairing](results/dev.margins.tsv) and retained no
correct associations.

Of [3,408 development requests](results/dev.scores.tsv) passing this strict
ending screen after six supplied positions, Strong got three exactly. The other
two included `daughter-towns` becoming `small towns` and `that is called`
becoming `which is named`. Starting without a target opening, Strong got 45 of
6,654 full passages exactly. All 45 needed fewer than two new lexical spellings.
Literal alignment followed by copying got 56.

See the [plan](plan.md), [frozen checks](before.sha256) and
[reproduction instructions](reproduce.md).
