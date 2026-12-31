# What can a literal writer construct?

Consider one way to use the
[paper's columns](../../../symbols.md#1-similarity-by-column). Take the visible
Masses at adjacent positions up to the origin. Keep training rows which put
exactly those Masses in those columns. Count placements to the right, and allow
the new Collection to become the next origin. Here we require each chosen
extension **jointly** in a surviving row. The conclusions below depend on that
decision. They concern observed Mobility. Unobserved placements can still make
sense.

## What survives a step

Use a fixed collection of finite linear rows. Write `S(q,w)` for all sites
ending a match to the last `w` positions of visible `q` inside a row. Count each
physical position once. Write `W(q)` for the longest positive width supported on
at least `k` different articles, or zero if none qualifies. Counting different
sites instead works too. Keep the same threshold throughout a derivation.

Append `r` of length `h`, all real Masses. For every positive `w` up to the
length of `q` the new set at width `w+h` is exactly

```text
S(qr,w+h) = { p+h | p in S(q,w), the next h positions after p spell r }.
```

Read a match from left to right for inclusion one way. Remove its last `h`
positions for the other. The shift preserves both site distinctions and article
membership. Consequently

```text
W(qr) ≤ W(q)+h.
```

Any greater width would project to too many witnesses of a longer old ending. If
`W(q)>0`, equality holds exactly when `r` follows **that ending** on at least
`k` articles. In that case the formula for `S` gives every site of the new
longest ending. A terminal End can be checked at the next position of these same
sites. It never permits writing into the next row.

### One

At threshold one, **any** choice from the longest ending satisfies equality.
After any number of such steps with total length `H`, width has grown by exactly
`H`. Every surviving site is an original site advanced by `H` after spelling the
entire response. There can be many such sites. The representative chosen to
explain one step need not explain a later step. There is always _some_ single
site explaining every step together, including a final End.

This gives the exact limits when all supported choices are allowed. From a
positive starting width the attainable sequences are exactly the prefixes of the
remainders after those original sites. One can simply follow any such remainder,
applying equality after each step. The possible completed rows are precisely the
remainders through their End. A particular vote can further restrict the
choices. Even a writer changing its vote each time must stop after at most the
largest number of real positions left at those sites, followed by End, if each
turn advances or stops. A cycle would contradict this finite bound. A whole
visible prefix longer than the initial width can still supply a **new** left
context to one of these remainders.

The [literal rules](../literal/controls.md) Whole, Column, Short Whole, Short
Column and Priority all keep this property when using One. Auxiliary evidence
used to break a tie does not change membership. Any sequence of positive
strides, including one or six, works when each piece is witnessed together.

- Plain Column also makes **the same choices** when reopened one position at a
  time. The survivors for the next vote are exactly the projected sites above,
  in the same physical order. Counts and the earliest-site tie order agree.
- Whole may change because reopening adds another future position to its ballot.
  In row order take `x a u v w y z t`, `x a b c d e f g`, `x a b c d e f h`.
  After `x`, the latter two agree on six. After `x a`, all three sixes differ
  and the first row wins.
- Short Column compares shorter endings only at its first vote. With rows
  `x a b`, `x a c`, `u a c` it writes `a b` after `x` in one go. Reopen after
  `a` and the shorter ending `a` breaks the tie for `c`. Both paths remain
  witnessed after `x`.

### Three and the conditions for failure

Require three articles for the visible alignment **and the proposed extension
jointly** and the same proof keeps three articles throughout. Three as
implemented requires the articles only for the visible part. A chosen extension
may lose the threshold, allowing new sites at the next alignment. A loss of the
threshold does not prove that even the last original site has gone.

A small cycle uses three articles `a a a a a a a a a a`, `a` and `a`. Starting
after `a`, Three always finds width one. Nine sites give another `a` versus
three Ends. Four give six more `a`'s together versus three immediate Ends and
five distinct shorter runs through End. Both votes at both strides keep writing
`a` indefinitely. They initially have several witnesses even though just one
article gives the continuation. After nine real additions the last original
witness runs out. A third article test on the proposed reply would reject every
real extension at this width.

More generally, a particular path has a surviving original witness exactly when
the joint site set in the displayed identity, applied from the initial width to
the entire path, remains nonempty. Maintaining the threshold at every step
suffices. Dropping it can permit a change, as can capping the search width (use
a cap of one in the cycle above even at threshold one). Combining independent
column choices also changes the problem. In rows `x a c`, `x a d`, `x b e`,
`x f e`, choosing the two most frequent columns independently yields `a e`,
absent from every row. The induction uses a fixed set of training rows, the
growing visible Collection, every eligible site of the maximal ending,
projection within rows, and a joint witness for each committed block. Filtering
valid choices cannot break the one-site conclusion if a chosen reply still has
such a witness.

## Exact cost of changing origins

For an author's `h` real positions, write `W_t` for the width after `t`
positions and `D_t = W_0 + t - W_t`. The projection bound makes `D`
nondecreasing. At threshold one with positive `W_0` the alternatives are exact.

| Final loss      | What remains together in training                              |
| --------------- | -------------------------------------------------------------- |
| `0`             | All initially matched positions and the entire reply           |
| `0 < D_h < W_0` | The reply with precisely `W_0-D_h` preceding positions at most |
| `W_0`           | The reply alone, with no matching preceding position           |
| `> W_0`         | Even the reply alone has no witness                            |

At threshold three read this table as support on three articles. To test for a
**single** remaining site after beginning with Three's width `v`, ask if One's
final width is at least `v+h`. This also characterizes the possibility of one
commit of length `h` from that Three opening. For Three reopened in blocks, at
each boundary `u` require a positive Three width and a One width at the next
boundary `t` of at least `Three(u) + t-u`. All conditions are necessary and
sufficient for arbitrary supported choices. A shorter final block can be the
prefix of a longer proposal. Reopening can add paths by dropping context. It can
also lose paths when a later Three width is zero. For example, after the visible
`x` in articles `x a y`, `x` and `x` one site can supply `a y` together. A fresh
Three vote after `a` would be silent.

Consider a change over several steps starting with `x y` in rows `x y z`,
`y a b`, `a b c`, `c d`. The original width is two. The first `a` has already
left the original sites. The reply `a b` has a witness with the shorter `y`.
Extending it to `a b c` leaves a witness for the reply alone. Extending it to
`a b c d` loses even that. Every adjacent pair does occur, including the pair
across the opening.

Now allow releasing older positions while keeping a **positive** immediately
preceding ending. Require the same article threshold after adding each block. At
cut `u`, retaining width `v` and committing through `t` is possible exactly when

```text
1 ≤ v ≤ W_t - (t-u).
```

The largest such `v` is automatically at most `W_u`. Every block needs this
upper bound to be positive. If feasible, at least `D_h` previously held
positions must be released in total. Start with `W_0`. Each added Mass increases
the held length by one, each release decreases it, and at the end at most `W_h`
can remain. Reacquiring older positions could only raise the cost. Retaining the
largest feasible `v` on each block attains the bound since the costs
`W_u + t-u - W_t` telescope.

How _often_ must the writer change? It can keep a shorter match even if a longer
one becomes available. Start at the full initial width. Follow it to the last
boundary with `D=0`. Upon needing a release at `u`, keep just one preceding Mass
and go to the last boundary `t` with `t-W_t ≤ u-1`. Repeat. Each segment has a
single joint witness at the required threshold. The furthest possible boundary
after a release increases or stays put as `u` increases. By induction no
schedule with the same number of releases gets further. Choosing the shortest
ending here finds the minimum **number** of releases. With these boundaries
fixed, each such segment may instead begin by keeping `W_t - (t-u)` positions,
attaining the minimum **amount** as well.

These are existence results. They use the continuation when checking which
choices were possible. The [writing test](plan.md) has to choose its own Masses
without that information.

## What if the author stops?

The final real position of a paragraph supplies two measurements. Let `W` be the
ordinary width there. Let `E` be the greatest width supported at sites
immediately before a training End, or zero if none qualifies. For an opening
with `h` real positions left and positive initial width `v`,

```text
E ≤ W ≤ v+h.
```

A writer keeping joint threshold evidence can reproduce the whole remaining
paragraph **and** its End exactly when `E = v+h`. This includes an opening with
zero real positions left. If even the width `W` does not reach that bound, the
real continuation cannot keep the origin. If `W` reaches it and `E` does not,
the real continuation is available but the writer cannot then stop correctly.
Both observations are about the possibilities before a vote.

For ordinary Three, test each full real block as above. At the final cut where
End fits in the next block, the condition becomes
`E_one ≥ Three(cut) + remaining` with positive Three width. This includes a turn
consisting of End alone when the last whole block finished exactly on the last
real position. With free changes to any positive matching tail, a block
containing End simply needs `E > remaining` at the chosen threshold. Earlier
real blocks still have to pass their respective tests.

[The terminal search](end.hpp) measures `E` independently of the literal
ledgers. Order the evaluation paragraphs by spelling from right to left. Insert
each reversed training paragraph conceptually into this order, giving its shared
length and article to its immediate neighbours. A run of ordered strings shares
as many initial positions as the shortest prefix shared by any adjacent pair.
Thus send each match in both directions along the ordered rows, limiting it to
the adjacent shared length at each step. A missing two-position match allows at
most one shared position, which can likewise be sent from any row with that
final spelling.

Keep the three largest shared lengths from distinct training articles at each
row. Discarding a fourth cannot affect the first or third value after further
propagation. The same upper limit applies to all three better articles, and
adding new evidence for any one of them can only raise its best length. Two
passes, one in each direction, suffice. This checks article support at the
boundary using the same sequential training read as the
[issued replies](routes.cpp).
