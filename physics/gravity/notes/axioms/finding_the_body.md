# Which record belongs to which body?

> **[Axiomatic derivations](README.md)** · Given the prepared references and
> records, midpoint ties recover a date and a body. A past position requires a
> surviving record.

[Gravity](../../README.md) ·
[The present and finite Changes](../topics/present.md)

_Research notes, December 21, 2026_

[How can a Change reach something later?](../rules/what_exists_now.md)

There is a gap in
[Section 9.1 of the gravity paper](../../../gravity_from_similarity.md#91-how-to-keep-a-position).
The Observer makes a record for each body at each reading. We assumed it could
keep track of which was which. Can a Rule find out by asking about the Entities
that exist now?

Consider two bodies that have exchanged places. At each reading we find one body
on the left and one on the right. If we can recover only the positions at each
date, that arrangement would also describe two bodies that stayed still. We'd
get their last steps wrong.

Here is a construction that needs no names on the points. First we recover the
date. One more Collection will let us recover the body as well.

## Read a date

Keep the two references $D,E$ of the paper. In a drawing give them heights
$-1,1$ on the line of the clock. Every body at a completed reading is equally
similar to $D$ and $E$. That puts it at height zero.

In the paper we use a time mark $U$, a body $X$ and a new point $R$. Make $X$
the midpoint of $U$ and $R$. In a drawing,

$$
R=2X-U.
$$

The height of $R$ is the negative of the height of $U$. Leave $R$ alone. Even
after $X$ moves away, we can try each time mark $V$ with $R$. Ask whether
$(V,R)$ is equally similar to $D$ and $E$. **Only $U$ gives a tie.** Its
Collection with $R$ gives the old position. No coordinate measurement is needed.

## Read a date and a body

Number the clock points above $E$ starting with $U_0$ at height 2. At setup give
each body a different place in a finite list. Here is how we will represent
those places in the arrangement. Put $O=(D,E)$ and form

$$
C_0=E,\qquad C_1=(O,E),\qquad C_2=(O,C_1),\quad\ldots
$$

Use $C_1,C_2,\ldots,C_N$ for $N$ bodies. These are Collections. Their heights
lie strictly between zero and one. When making the record for place $i$ at date
$t$, replace $U_t$ in the first construction by

$$
A_{ti}=(U_t,C_i).
$$

Make the body $X$ the midpoint of $A_{ti}$ and the new record $R$. The height of
$R$ is now

$$
-\frac{t+2+2^{-i}}2.
$$

Different dates give disjoint intervals. At one date different places in the
list give distinct heights. All these heights are below $D$. So the new point
has a free place even if the body has never moved.

Try the same question as before. For each candidate $R$ and each pair $t,i$, ask

> Is $(A_{ti},R)$ equally similar to $D$ and $E$?

The three roles can use $R,D,E$. Only the right combination gives a tie. Call
the resulting Collection $X_{ti}$. It is the old position of the body that now
has place $i$ in the list. The answer is independent of its distance from the
clock. We never write a date or a number on an Entity.

## How much of the setup must we recognize?

Take a universe consisting just of the two fixed references, the time marks, the
material Entities and the records above. We will also use height $1/2$ as a
temporary level for the same material Entities. Take the newest mark $T$ as
given by the creation of the present. We can find the other roles.

1. Find the Entity closest to $T$. This is its predecessor $P$, taking $E$ when
   $T=U_0$. The gap is one. All other points are farther, even during the
   temporary moves.
2. For each existing point $Y$ and each positive integer $j$ up to the number of
   Entities, test $Y+jT=T+jP$. This tests whether $Y$ is exactly $j$ gaps back
   along the row. The farthest success is $D$. The records all have noninteger
   heights. Even a material point right on the axis at height zero would be
   closer than $D$. There are at least $n+3$ Entities when the newest mark is
   $U_n$, so the search reaches $D$.
3. Two gaps above $D$ find $E$. The remaining row above $E$ gives the dates.
   Find the bodies by a tie to $D,E$ or, for the temporary level, a tie to
   $O,E$. Count them. This gives $N$ even part way through an update.
4. Try the finite list of pairs on the remaining points. Every record supplies
   its own date and place in the list by the tie above.

All the position equalities here can be asked with
[two ties from the new present](constructions.md#can-we-ask-every-spatial-question-from-the-new-present).
For example, the two sides of the equation in step 2 are lists with $j+1$
members each. Add the same padding to both sides to bring their lengths to a
power of two. Take the mean of each by forming Collections. Two alternatives
equally far from $T$ have their midpoint at the same distance only when their
positions agree. This test concerns existing participants. A missing place on
the row is never a participant.

This recognition procedure is for the specified setup. Adding a stray Entity
beside $T$ could fool the first test. It is not a proof that any arrangement in
the universe has a unique clock, or an intrinsic list of bodies. The initial
assignment is a choice in preparing the experiment. When testing a motion Rule
for identical bodies we should check that permuting the list changes none of the
material results.

## Move one Entity at a time

Suppose a new present $U_n$ has just been made. Every earlier date has a
complete set of records. Suppose we have a Rule for the new destinations $Z_i$
using just those records and the current ruler. For this construction take the
destinations to be rational affine combinations of recorded positions, with
coefficients fixed by a finite calculation. Require them to be distinct. A
repeated step $2X_{n-1,i}-X_{n-2,i}$ is one example.

We have to avoid moving one body into another's place. We also have to
distinguish the beginning, middle and end of the operation by things that exist.

- While any record for $U_n$ is missing, take the first missing place $i$. If
  the corresponding body is still at $X_{n-1,i}$, move it to $(E,X_{n-1,i})$.
  This is the temporary level. If it's already there, make the new record,
  requiring $R+A_{ni}=2Z_i$.
- Once every record for $U_n$ exists, take any remaining body on the temporary
  level in list order. Its temporary position identifies its old record and
  hence its place $i$. Move it to $(A_{ni},R_{ni})$.
- If all the records exist and the temporary level is empty, stop.

When making the new record, substitute the expression for $Z_i$ and clear
denominators. We can force the equality using just the old participants and the
newly introduced $R$. We didn't ask a question about a body at an imaginary
destination. The temporary positions are distinct because their old positions
were distinct. Nobody is still on the material level when the first final move
is made.

There are $N$ temporary Changes, $N$ creations and $N$ final Changes. We assume
the
[new present runs a finite Rule](../rules/gravity_and_the_present.md#what-happens-at-a-tick).
At every stage the next action can be found again from the current arrangement.
No private list of completed actions is needed.

## What this costs

The one-hand construction keeps a finite sequence of switches in a single
current position. Here we add one actual Entity for every body at every date.
The benefit is that we can read even a position whose exact distance along a
chosen ruler we couldn't express as a fraction.

The new records are part of the arrangement. We have assigned them the role of
records only. A Rule that made **every** Entity pull with equal strength would
have to count them too, and it would give a different experiment. This
construction alone gives no reason to make records, clock marks or atoms attract
one another.

[Can we reuse the same three Entities?](../rules/the_last_two.md) ·
[Check the reading procedure and an exchange of positions](checks/current.md)
