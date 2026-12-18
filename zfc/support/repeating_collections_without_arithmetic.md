# Repeating Collections Without Arithmetic

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Each Collection groups two immediate members. Suppose that when we name those
members, one of them leads us back to the very Collection we were describing.
Can a finished Collection already do everything required by that description?

We solve this problem for any finite list of simultaneous grouping equations
when we are free to represent the inputs by Collections. We give an exact test
for whether all the required pairings can have distinct members. The proof uses
only structural replacements of brackets and reasoning about finite choices. We
calculate no contributions.

A single repeating recipe cannot implement set Pairing. Even allowing the
Observer to choose from a fixed finite menu of these recipes fails. With
unbounded rewriting on just two individuals we obtain Pairing, Infinity,
Extensionality, Empty Set, Union, Foundation and the choice function axiom
together. We identify the inputs where Power Set, Separation and Replacement
fail.

## 1. A Collection we can unfold forever

Take distinct individuals $A,B$. Form

$$
M=(A,B),\qquad X=(A,M),\qquad Y=(B,M).
$$

Regrouping gives

$$
(X,Y)=((A,M),(B,M))=((A,B),(M,M))=M.
$$

Here $(M,M)$ in an identity is a repeated reference to $M$. Nobody forms a
Collection of two copies of $M$. We check below that $X,Y$ are distinct.
Consequently

$$
X=(A,(Y,X)).
$$

We may substitute the right side for $X$ again, obtaining

$$
X=(A,(Y,(A,(Y,X)))).
$$

Continue as far as desired. In an admissible Similarity question about $X$, the
answer is unchanged by every such expansion. We never have to ask what all the
inner Collections answer.

There are two different readings of this example.

- We started with an existing $X$ and proved that it has a repeating
  description. Every finite unfolding refers to that very $X$.
- Suppose instead that someone gives us two fixed individuals $A,B$ and asks for
  an $X$ satisfying $X=(A,(B,X))$. The example above used $Y$ in the place now
  occupied by $B$. How much difference can this make?

It changes the answer. We will prove that the second request is impossible for
finished Collections.

### 1.1 What we take from the space paper

[Collection](../../space/space_from_reason_alone.md#7-collection) lets us use a
Collection in the role of an Entity. There are two immediate members in a
grouping. A Similarity question has three roles, a subject and two alternatives.
[Participation](../../space/space_from_reason_alone.md#28-participation) still
applies. In particular the lawfulness of a question about a whole Collection
does not require the same question to be lawful at every member.

[Section 26](../../space/space_from_reason_alone.md#26-collections-of-collections)
permits arbitrarily deep finished expressions. The
[formalization, §5](../../space/formalized.md#5-records-and-consistency)
explicitly excludes expressions of infinite depth. We therefore ask first which
apparently endless descriptions we can already interpret by finished ones.

Use the
[structural formulation of identity](../../space/formalized.md#8-formation-and-domain)
directly. Write $[x,y]$ for a description, and $\equiv$ for identity under these
replacements anywhere in a description, in either direction.

$$
[x,y]\equiv[y,x],\qquad
[[x,y],[u,v]]\equiv[[x,u],[y,v]],\qquad
[x,x]\equiv x.
$$

We use ordinary logic and induction on finished writings in the proof. No set
theory is used to justify these steps. In §§5–7 the set axioms are
specifications to test. Where an argument supposes that certain specifications
hold, its conclusion is conditional on that supposition.

Call the middle replacement exchange. We use these rules throughout, without
translating them to numerical weights. A finished description denotes a
participant. Work from the inside out, retaining the common participant at a
repeated reference and forming a Collection at each pair of distinct
participants. A specified **grouping** in the problem must pass the distinctness
test. Redundant references in our working descriptions are harmless.

### 1.2 Why fixed individuals matter

Give $A$ the color red and $B$ blue. Use a third color green. Color any other
individuals red. Two identical colors give that color and two different colors
give the remaining color. Denote this operation by $*$.

All the replacements preserve color. To check exchange, put the four colors in
any pairing. Some color $c$ repeats. If two copies of $c$ are paired together,
the answer is $c*(u*v)$ for the other entries $u,v$. Pairing them separately
gives $(c*u)*(c*v)$. These agree because $x\mapsto c*x$ fixes $c$ and exchanges
the other colors, and every permutation of the colors preserves the operation.
This also covers further repetitions.

Thus $M$ is green, $X$ is blue and $Y$ is red. In particular $(X,Y)$ is a proper
grouping. But for a solution with $B$ in place of $Y$, the color $x$ would have
to satisfy

$$
x=\mathrm{red}*(\mathrm{blue}*x).
$$

Applying the red exchange gives $\mathrm{red}*x=\mathrm{blue}*x$. Exchanging by
$x$ is reversible, so red would equal blue. This proves the impossibility even
with additional individuals available.

The colors test identities. The proof uses no Similarity answers.

## 2. Solving several repeating descriptions together

Write a finite list of names. Some are **inputs**. For every other name $i$
write one equation

$$
i=(L_i,R_i)
$$

with two names on the right. We call $i$ a state. Give a separate state to each
inner grouping if necessary. Left and right tell us where to look in the
writing. They confer no priority on either member.

A solution gives each name a finished participant. Each displayed grouping must
have distinct members and give the participant named on the left. We distinguish
two problems.

- If the inputs are prescribed, we must keep their identities.
- If we may **represent** the inputs, we can give them any distinct
  participants. We want all the grouping equations at once.

**Theorem.** When we may represent the inputs, there is a finite test and
construction, given an available distinct individual for each input. If any
solution exists, the construction succeeds. Moreover it keeps apart every pair
of names that any solution can keep apart. For prescribed inputs, if every state
has a path to an input, there is at most one solution.

We use finite reasoning on the writing. A path is just a chain of references
from a name to one of its two entries, then to one of that name's entries and so
on. We assume no history of the Observer.

### 2.1 A fact about brackets

In a full tree all branches end at the same layer. We can put any finite list of
descriptions on a common final layer by expanding early leaves using
$x\equiv[x,x]$. Go down the writings together, repeating a stopped label
whenever another branch still continues, until all have stopped.

**Any two final positions of a full tree can exchange contents.** For positions
in the same half, work inside that half. If the halves are leaves, swap them.
Otherwise turn each half so its selected position lies in its first branch.
Exchange

$$
[[U,V],[W,Z]]\equiv[[U,W],[V,Z]].
$$

Both positions now lie in the same half. Exchange their contents there by the
same argument on a shorter tree. Undo the preparatory moves. This proves the
assertion by induction on the writing. It also works when the contents of the
positions are themselves descriptions.

Thus any permutation of the final positions is possible. Put the desired
contents of the first position there, then treat the remaining positions in
order. Conversely, every identity by the structural rules gives a matching of
equal labels at a common final layer. Pad all the writings in the proof
together. Each swap or exchange permutes whole blocks, and the repeated
reference has identical padded versions on both sides.

### 2.2 One tree of instructions

First require that each state have some path to an input. Section 3 proves why
failure rules out a solution. An empty list of states needs no work. In the
remaining case there is an input.

Make a full branching tree using the list of states in any fixed order. At the
first state branch on choosing its left or its right entry. In both branches do
likewise for the next state, and continue through the list. Each final position
is now one instruction $f$ specifying a choice at **every** state. The
instruction is the same wherever a particular name occurs.

Call $f$ good if following its choices from every state leads to an input. It is
bad if we find a loop. This test finishes, since a name that recurs has the same
chosen entry as before.

There is a good instruction. Mark the inputs. Whenever an unmarked state has a
marked entry, mark it and record a choice of such an entry. If we stop with an
unmarked state, its path to an input must have an edge from unmarked to marked,
contrary to stopping. Following the recorded choices always goes to an earlier
mark.

Use a different individual for each input. Use any one of these as a common
marker $K$. For **each** name $s$, including an input, make a copy $T_s$ of the
branching tree. Fill its position $f$ as follows.

- For a good instruction, write the input reached from $s$. From an input we are
  already there.
- For a bad instruction, write $K$, even if the loop is elsewhere.

Read each tree by brackets. For an input $a$ the result is $H(a)$, where $H(Z)$
writes $Z$ at every good position and $K$ elsewhere. This is how the
construction represents its inputs.

### 2.3 Why the equations hold

We prove the description identity

$$
[T_{L_i},T_{R_i}]\equiv[T_i,T_i]\equiv T_i.
$$

On either side a position consists of an outer choice $e$ of left or right and
an instruction $f$. On the left the outer choice tells us which entry of $i$ we
start from. On the right it merely chooses a copy.

Match positions from the left tree to the right tree.

- If $f$ is bad, leave the position alone. Both contents are $K$.
- If $f$ is good, try exchanging $e$ with the choice stored at $i$. Call the
  resulting instruction $g$. If $g$ is good, make the exchange. Starting from
  $i$ under $g$ now takes the entry indicated by $e$. It cannot return to $i$,
  so the rest of the path is precisely the old path under $f$ from that entry.
- If $f$ is good but $g$ is bad, leave the position alone. The new loop must
  pass through $i$, the only changed choice. Thus under $f$ the entry indicated
  by $e$ already leads back to $i$ before reaching an input. The entry and $i$
  therefore reach the same input under $f$. This includes the case where the
  entry is $i$ itself.

Every match has identical contents. The matching is its own inverse, since a
performed exchange goes between good instructions in both directions. Section
2.1 proves the identity.

This proves all the equations as descriptions. We still have to decide whether a
displayed pair collapses into a repeated reference.

### 2.4 The example worked out

Write $u=(a,v)$ and $v=(b,u)$. Branch first at $u$, then at $v$. Start with the
labels $A,B$ for $a,b$ and use $K=A$.

| Choice at $u$ | Choice at $v$ | $T_a$ | $T_b$ | $T_u$ | $T_v$ |
| ------------- | ------------- | ----- | ----- | ----- | ----- |
| Left          | Left          | $A$   | $B$   | $A$   | $B$   |
| Left          | Right         | $A$   | $B$   | $A$   | $A$   |
| Right         | Left          | $A$   | $B$   | $B$   | $B$   |
| Right         | Right         | $A$   | $A$   | $A$   | $A$   |

Only the last instruction loops. Bracket the first two rows together, the last
two together, and then the results. Using the notation of §1,

$$
T_a=A,\qquad T_b=Y,\qquad T_u=X,\qquad T_v=M.
$$

This is exactly why $Y$ took the place of $B$ in the successful example.

## 3. Which names must coincide?

We need to know whether another interpretation of the inputs could repair a
collapsed pair in §2.3. In this section allow repeated references even at the
displayed equations. That gives us a uniqueness result strong enough to make the
test.

### 3.1 Matching two marks

Temporarily write just two marks $p,q$ at the leaves. They are symbols in a
proof. Say $U\le V$ if, at a common final layer, the positions can be matched
bijectively so that every $p$ in $U$ faces a $p$ in $V$. Write $U<V$ if in such
a matching some $q$ in $U$ faces a $p$ in $V$.

Here are the finite details of this order.

- Match $p$ to $p$ until one side runs out of them, and complete the matching in
  any order. This gives a comparison in at least one direction.
- A strict comparison rules out the reverse weak comparison. Otherwise composing
  the matches on the $p$ positions gives an injection of a finite list into
  itself missing a position. Follow this injection from a missed position. A
  repetition is impossible by tracing back using injectivity, and the list is
  finite.
- Padding further preserves a match, including a strict one. Match extensions by
  identical left and right suffixes. Thus we can always compare proposed matches
  at a common layer. This also lets us compose matches for transitivity.
- With no mismatch the descriptions are identical by §2.1. Conversely identity
  gives just such a match. Hence this is a total order up to structural
  identity.
- Bracketing preserves weak comparisons and gives a strict comparison if either
  is strict. Use the two matches in the two halves.

For ordinary descriptions, **test a label** by marking it $p$ and all other
labels $q$. Use each label in the writings in turn. If the marked descriptions
agree in every test, the originals are identical. Indeed, on a common layer take
the matching of the $p$ positions from each test. They cover disjoint parts of
the tree and together give a permutation matching every label. The converse
follows by applying each marking to the replacements.

### 3.2 A group of states with no way out

Suppose some state has no path to an input. Among such states pick one whose
list of reachable names, including itself, is minimal under inclusion. This is
possible by discarding a list whenever we find a strictly smaller one inside it.
Every name on the resulting list reaches every other. Its own reachable list is
contained in this one and hence is the same by minimality. All entries stay on
the list.

In a proposed solution, test any label. Take a state with greatest marked
description on this list. Both entries must have this same value. Otherwise
their bracket would be strictly below the bracket of the greatest value with
itself, which is the greatest value. Follow the references. Every state on the
list therefore has that value. This holds in every test, so all the participants
on the list coincide. No displayed pair there can have distinct members.

### 3.3 Uniqueness for the same inputs

Suppose now every state has a path to an input. Let $P_s,Q_s$ be two assignments
satisfying the bracket identities and agreeing at every input. Fix one label
test. Write $U_s,V_s$ for the resulting marked descriptions, and put

$$
D_s=[U_s,\overline{V_s}],\qquad N=[p,q],
$$

where the bar interchanges the marks throughout a writing.

For any $V$ we have $[V,\overline V]\equiv N$. This holds at a leaf. At a fork
use exchange to bring the corresponding branches together and then use
$[N,N]\equiv N$. By strict preservation of the order in the first place,

$$
D_s\equiv N\quad\Longleftrightarrow\quad U_s\equiv V_s.
$$

In particular every input gives $N$. Exchange gives at each state

$$
D_i\equiv[[U_{L_i},U_{R_i}],
           [\overline{V_{L_i}},\overline{V_{R_i}}]]
   \equiv[D_{L_i},D_{R_i}].
$$

If the greatest $D_s$ were above $N$, both entries at that state would have to
be equally great. Following any path to an input contradicts its value $N$. A
least value below $N$ is impossible by the same argument with the order
reversed. The assignments agree in every test at every name. This proves
uniqueness.

### 3.4 The exact test

The template $H$ in §2 has two useful properties for **any** common marker,
which can itself be a finished description.

$$
[H(U),H(V)]\equiv H([U,V]),\qquad
H(U)\equiv H(V)\ \Longrightarrow\ U\equiv V.
$$

For the first, use exchange down the instruction tree. At a good position we get
$[U,V]$ and at a bad one $[K,K]\equiv K$. For the second, if $U,V$ differ, some
label test orders them strictly. In that test all good positions compare
strictly in the same direction, and bad positions agree. There is a good
position, so the whole trees compare strictly. In particular the represented
inputs are distinct.

Suppose $T_s\equiv T_t$. Let $P$ be any proposed assignment, with whatever
inputs it uses. Substitute its input descriptions for the input labels
throughout the trees, including in the marker. Denote the substituted trees and
template by $T'_s$ and $H'$. The replacements in §2.3 remain valid after
substitution, so the trees still satisfy the equations as bracket identities.

The assignment $H'(P_s)$ satisfies those same identities by the first property
of the template, and has the very same inputs as $T'_s$. Uniqueness now gives

$$
H'(P_s)\equiv T'_s\equiv T'_t\equiv H'(P_t).
$$

The second property gives $P_s\equiv P_t$. Thus no solution can separate a pair
of names our construction identifies.

This finishes the test. Check paths, build the trees, and compare the two
entries of each required grouping by matching their labels. If none coincide,
the trees themselves work. Otherwise the offending pair is forced to coincide.
This proves the theorem of §2.

## 4. What happens to a whole family of answers?

Fix two alternatives. Call a strict preference for the first **yes**. Suppose
each input answers yes or ties, and a marker $K$ ties. Require all questions
used in the argument to be permissible. For instance, it suffices that the
subjects are built on labels outside the alternatives, and that the alternatives
are distinct and have distinct representatives.

By [Agreement](../../space/space_from_reason_alone.md#29-agreement), a bracket
of such respondents answers yes if either member does, and otherwise ties. A
repeated reference has this property too.

**Claim.** The tree $T_s$ answers yes exactly when some input reachable from $s$
answers yes.

At every good position the input written in $T_s$ is reachable from $s$. Every
bad position gives a tie. Conversely, for any reachable input, take a path to it
from $s$ without repetitions. We can remove any stretch that returns to the same
name. Prescribe the choices on this path and mark its states, starting at the
input and working back. Mark the other inputs and finish as in §2.2. This gives
a good instruction realizing the path. The claim follows by Agreement up the
finished tree.

Now keep the respondents and the marker fixed and allow the alternatives to vary
over any supply of questions satisfying the hypotheses. The yes pattern at $s$
is precisely the **union of the yes patterns of the reachable inputs**. This
proof works for an infinite supply of questions. It never asks for a list of all
the answers.

The conclusion also applies to an existing solution $P$ with prescribed inputs.
Build the trees with those inputs. As in §3.4, $T_s\equiv H(P_s)$. The latter
gives exactly the answer of $P_s$ since at least one position contains $P_s$ and
all fillers tie. Here we require the comparisons used in this last application
of Agreement as well. We can even use a different tied marker in the proof for
each question.

There are two qualifications. A tied marker is a hypothesis. Balance supplies
the Collection of the two alternatives as such a marker when that question is
permissible. Also, opposed strict answers need a different argument. Agreement
alone leaves that case undecided.

A union can tell us whether **some** input answered yes. Can we retain which
respondents we put together and ask about that grouping later?

## 5. Can the same recipe form every pair of sets?

Suppose participants name sets. We allow different names for one set, but a
single participant must have a single meaning in the interpretation. Consider
the following two sets for four distinct objects $a,b,c,d$.

$$
\{\{a,b\},\{c,d\}\},\qquad
\{\{a,c\},\{b,d\}\}.
$$

They differ. The first has a member containing both $a$ and $b$. The second has
none. This is a test using just the membership specification of pairs. It asks
for no family of all possible answers.

If we use a single Collection to mean a pair, exchange identifies these two
results. Perhaps we can mark the left and right members differently, put them in
several places, or surround them with other fixed participants.

### 5.1 Any fixed bracket expression

Let $F(x,y)$ be any finished bracket expression with entries $x,y$ and fixed
parameters. Then

$$
F(F(a,b),F(c,d))\equiv F(F(a,c),F(b,d)).
$$

Here $a,b,c,d$ stand for the names. Pad $F$ to one full layer of positions
marked $x$, $y$ or a parameter, treating the parameters as whole letters. In the
nested expression each position now has an outer address $u$ and an inner
address $v$. Under an outer parameter simply repeat that parameter through the
inner layer.

Whenever $u$ marks $x$ and $v$ marks $y$, exchange the contents of $(u,v)$ and
$(v,u)$. These swaps are disjoint. They exchange precisely the occurrences of
$b$ and $c$ and leave all parameters alone. Section 2.1 proves the identity. The
proof even works with different parameters in the outer and inner copies,
provided the two inner copies use the same parameters.

Thus **no fixed bracket expression can implement Pairing on its own outputs**.
This argument never looks inside an argument or parameter. Even if we granted
infinitely complicated participants, the same proof would apply to every
finished recipe obeying the bracket laws.

### 5.2 Any fixed list of repeating equations

Allow a recipe to solve a fixed list of grouping equations on its two given
arguments and fixed parameters, returning a designated name. Use only calls with
a finished solution. We can ignore any list with a state that cannot reach an
input, by §3.2.

Fix a marker $K$ independent of the arguments. The construction and uniqueness
proof give, for the output $P(x,y)$ of every successful call,

$$
H(P(x,y))\equiv F(x,y),
$$

where $F$ is the fixed tree of §2 for the designated name, with the actual
arguments, parameters and marker inserted. This is the identity
$H(P_s)\equiv T_s$ of §3.4. We need no way to undo $H$ by brackets.

Apply $H$ twice to $P(P(a,b),P(c,d))$. The first application gives
$F(P(a,b),P(c,d))$. The next passes through the brackets, changing the outer
parameters by $H$ and replacing the two arguments by $F(a,b)$ and $F(c,d)$. The
exchange of §5.1 still works. Since $H$ is injective, the two original outputs
coincide whenever the calls on both sides succeed.

A recipe that must supply Pairing on the given names would have to succeed on
both sides. Four distinct objects are already available from an empty set and
successive singletons. Each new singleton is distinct from the empty set, and
equality of two singletons gives equality of their entries. Thus even solving
one fixed repeating description at every call cannot give Pairing.

## 6. What if the Observer can choose the recipe?

Suppose we use a finite menu of recipes. We may choose among them by any means,
including reasoning about a whole family of comparisons. Even one fixed
expression per possible answer to a given question might avoid the particular
collision in §5.

**Theorem.** No such finite menu provides Pairing on the given names with the
outputs available for further calls. This holds even for pairing distinct sets
only. Each name can be a tuple of any fixed finite length. The recipes may use
fixed parameters, finished bracket expressions and solutions of fixed finite
lists of grouping equations on the supplied entries and parameters.

For this statement assume we have names for an empty set and its singleton.
Those are part of the proposed set interpretation being tested. A recipe need
only succeed when selected. We require that some permitted result name the
required pair for every call, including calls on the names just returned. The
proof below uses only finite writings and the supposed behavior of these names.

Each recipe has fixed inputs from the given names and parameters and designated
outputs. Any fixed composition of these recipes can be written as a single list
of equations by naming the intermediate results. For a bracket that permits
repeated references, split into two cases. Either use the common entry directly
or require a proper grouping. This adds only finitely many recipes. The test
allows arbitrary reasoning in the selection of a recipe. Any additional
parameter obtained by such reasoning would also have to be supplied by the
recipe for the theorem to apply.

### 6.1 One transformation for all the choices

Use one state list for all recipes by giving their states disjoint names. Keep
the paths of each recipe within that recipe and its inputs. Drop recipes ruled
out by §3.2. Make the instruction tree of §2 for the combined list, with one
fixed marker $K$. If there are no states, the sole instruction is good and $H$
is the identity.

For each recipe the proof of §2.3 works unchanged. When switching one choice
creates a loop, that loop passes through the changed state. At bad instructions
use the same marker everywhere. For a successful call apply uniqueness to **its
own equations**. This gives the identity of §5.2 with the common $H$ for every
output entry of every successful recipe. No other recipe needs to work on these
arguments. For an ordinary bracket expression just apply $H$ to the expression.
In either case we have a fixed finished expression for each transformed output
in terms of the original arguments and parameters.

### 6.2 Keeping two strings in a pair

Write $e$ for the empty set and $s$ for its singleton. We use them as tags. Call
a set with exactly two distinct members a doubleton. For the letters left and
right start with names for the different doubletons

$$
\{e,s\},\qquad \{e,\{e,s\}\}.
$$

These are available by our assumption on Pairing, using distinct arguments.
Given doubletons $x,y$, form

$$
C(x,y)=\{\{e,x\},\{s,y\}\}.
$$

Neither $x$ nor $y$ can equal a tag. Of the two inner pairs only the first
contains $e$. Thus the outer pair is again a doubleton, and we can recover $x$
and $y$ in order, even if they are equal. Each use of Pairing has distinct
arguments.

Start with all single letters. In a round join any two words of the current
length, using $C$ on their names. This produces names for all words of twice the
previous length. Different words in a round must have different meanings, by
repeatedly recovering the two halves.

### 6.3 How much writing distinguishes the results?

Treat the finitely many initial entries, tag entries, fixed parameters and
marker as letters in a fixed order. We never need to look inside them. At each
layer of Pairing apply one more $H$ to every resulting entry, carrying the
unchanged tags and parameters forward by the same transformation. This is a
device in the proof. Calls to Pairing always use the original names.

After any number of layers the transformed entries have descriptions on a common
full layer of brackets. Each further layer of Pairing requires at most a **fixed
extension** to the addresses in these trees. To see this, take the expression
for $H$ of the selected output from §6.1. Pass all previous applications of $H$
through that expression. At its leaves we now have the previously transformed
arguments, parameters and marker, already on the common layer. To carry a fixed
entry forward just apply the template $H$ to its previous version, using
$H(K)\equiv K$. Pad all the finitely many templates, including $H$, to the same
layer before inserting the previous trees. This gives the fixed extension. Each
word round uses two such layers of Pairing.

Now sort the leaves of each resulting tree into the fixed order of the letters.
Section 2.1 allows this. For each letter write a presence flag and the left and
right address of its first occurrence in the sorted tree. For an absent letter
use a blank address of the same length filled with left marks. Use left and
right for the flag too.

This record determines the sorted tree. Each present letter continues until the
next present letter starts or the layer ends. Concatenate the records of all
entries of a name. Equal records in a round give identical transformed
participants, hence identical original participants by injectivity of $H$. They
must name the same set. We never require $H$ to preserve the meanings of sets.

The record grows by a fixed block of marks per round, since there are fixed
lists of letters and entries. The word it must distinguish doubles in length.
Eventually the word is longer. Indeed, once the word is longer than the fixed
block, each successive round gains at least one further mark on the record.

At that round each word has some record, and distinct words have no record in
common. Use the first possible record in left and right order for each word.
This only reasons about a finite list of words and records. Append left marks to
each selected record until it has the length of the words. We would have an
injection from the list of all words of that length into itself missing every
word ending on the right. Section 3.1 showed why this is impossible.

This proves the theorem. No effective procedure for selecting recipes or records
was assumed. For a menu consisting only of finished bracket expressions one may
omit $H$ entirely. In that case even arbitrary interiors of the initial letters
would make no difference to the proof.

## 7. Giving the pair as much writing as it needs

Can we actually get past this obstruction? We give one interpretation on two
individuals. It satisfies Pairing and Infinity together, as well as
Extensionality, Empty Set, Union, Foundation and the choice function axiom. We
will see exactly where it fails for the other axioms.

### 7.1 Writing any finite list

Use $A,B$ to write words over left and right. Write the empty word as $M=(A,B)$.
To put left at the front, pair the existing writing with $A$. To put right at
the front, pair it with $B$. Every writing contains both labels, so both
operations are lawful.

Why does each participant used in this way determine its word? In the order of
§3.1 mark $A$ by $q$ and $B$ by $p$. Every writing $U$ lies strictly between $A$
and $B$ by its two labels. Consequently

$$
[A,U]<[A,B]<[B,U].
$$

Thus the first mark, or the absence of one, is forced. With the same first mark
on both writings we may cancel it, since any strict comparison between the
remaining parts persists through bracketing. Induction proves that identical
participants encode identical words. In particular we can work with these words
purely by structural identity. We interpret words by these participants in the
proof. We make no demand that the Observer inspect a hidden description.

To write a list, start with a flag, left for ordinary or right for special. Then
write a left mark followed by the complete writing of each entry in turn. End
with a right mark. An entry is itself such a list. After a flag or a completed
entry the next mark tells us whether to read another entry or stop. This gives a
unique reading by descent through the finite writing. Keep entries in dictionary
order without repetitions, putting left before right and a proper prefix before
its extension.

### 7.2 One flag for an entire pattern

Begin with the ordinary empty list $e$. Write the ordinary list of all names
made so far **in this sequence**, then repeat this instruction as far as
desired. The beginning, showing only the contents, is

$$
e,\qquad \{e\},\qquad \{e,\{e\}\},\qquad
\{e,\{e\},\{e,\{e\}\}\}.
$$

Call the resulting names marks of the sequence. Each new one contains its
predecessor as a proper piece of writing and hence is longer. Membership in the
sequence is testable on any word. Stop generating marks when one matches the
word or has grown longer than it. Any finite list misses a mark, since we can
grow past all its writings.

The special flag means **include all marks of the sequence**. Omit marks from
the explicit entries of a special list, since they would be redundant. Apply
these rules at every list in the writing. This is a finite test for a canonical
name. For example, $LR$ is the ordinary empty list and $RR$ is the special list
without entries. The ordinary singleton of the empty list is $LLLRR$.

Use identical canonical names for equality. The one membership test throughout
is

$$
x\in y\quad\Longleftrightarrow\quad
\text{$x$ is listed in $y$}\ \lor\
(\text{$y$ is special and $x$ is a mark}).
$$

Write $W$ for the special list with no explicit entries. It is a finished name.
Its members are given by the same test for every candidate. No infinite
Collection has been formed.

### 7.3 Checking the axioms together

We use the [set sentences](../lean/ReasonZFC/Diagrams/SetSentences.lean) as
specifications. All witnesses below are obtained by operations on the writings.

**Extensionality and Empty Set.** An ordinary and a special name differ on a
mark beyond all the entries of the ordinary name. Two names with the same flag
agree in membership exactly when their sorted explicit lists agree, since a
special list never explicitly lists a mark. The name $e$ has no members.

**Pairing.** Write an ordinary list of the two supplied names, sorting them and
discarding a repetition. Its members are exactly those requested, including when
the names are equal. Each resulting word again names one participant. Rewriting
the two words together can require arbitrarily many bracket steps. This is where
we leave the finite menu of §6.

**Infinity.** The name $W$ has $e$ as a member. For each mark $t$ the next mark
has exactly the members of $t$ together with $t$ itself, and is a member of $W$.
This is the entire inductive set requirement.

**Union.** Merge the explicit entries of all the explicitly listed members. Use
the special flag if the outer name or any listed member is special. Sort, remove
repetitions and omit redundant marks. Each special member supplies precisely all
marks in addition to its entries. If the outer name is special, its implicit
members together supply exactly all marks as well. Every member of a mark is an
earlier mark, and every mark belongs to the next one. This proves both
directions of membership in the proposed union.

**Foundation.** If a name has any mark as a member, take the earliest such mark.
No member of it can belong to the name. Otherwise a nonempty name has only
explicitly listed members. Take one with shortest writing. Any member of this
member that also belonged to the original name would have to be explicitly
written inside it, since no mark belongs to the original name. This contradicts
shortest length.

**Choice.** Use the
[choice graph sentence](../lean/ReasonZFC/Diagrams/DeepChoice.lean). Suppose all
members of a family are nonempty. The family is ordinary, since every special
name contains $e$. For each listed member $x$ use $e$ if $x$ is special and
otherwise take its first entry. Call the result $y$. List the ordered pairs

$$
\{\{x\},\{x,y\}\}
$$

in one ordinary name. These pairs recover $x$ as the unique common member of
their members. If a different element occurs it is $y$, and otherwise $y=x$.
Thus every entry is a permitted choice and every argument in the family has
precisely one value. This proof constructs the graph directly. It has a
limitation worth emphasizing. All eligible families here have finite lists, even
though their members may be infinite.

### 7.4 Exactly which inputs fail?

For an ordinary name we can list every subset by keeping or dropping each entry.
No special name can be a subset, since it contains a mark beyond the list. Write
all the resulting names in an ordinary list. This gives Power Set on that input.

For any instance of Separation on an ordinary name, take cases in the proof on
the formula at each listed entry. For Replacement use the stipulated unique
output for each entry in turn and discard repetitions. A finite induction
combines the existence proofs. These are classical arguments about each formula.
They require no procedure for deciding arbitrary formulas.

**Every special name fails all three tests below.** Let $a$ be special.

- For Separation ask for all $x\in a$ other than $e$. The result contains every
  mark after $e$, so no ordinary name works. Every special name contains $e$.
- For Replacement send $x$ to the name with the members of $x$ and $x$ itself.
  Copy its flag and insert $x$ into the list, removing redundancy. This is total
  and single valued by Extensionality. Its image on $a$ contains every mark
  after $e$ and omits $e$, so again no name works.
- For Power Set consider the singletons of the marks after $e$. Each is a subset
  of $a$. They are distinct, and none is a mark, since every nonempty mark
  contains $e$. Any name has only a finite list of members outside the sequence.
  It misses one of these singletons.

In particular one flag has given us an infinite family, and we can form the
singleton of each of its members. We cannot even put all those singletons into
one name here.

### 7.5 Would more flags fix Power Set?

There is an obstruction that does not depend on our particular sequence. Allow a
fixed finite menu of arbitrary patterns of membership. A name may select any
pattern and then add **or remove** any finite list of exceptions. We can even
use any combination of a fixed finite list of yes or no tests on the candidate
member. There are only finitely many tables assigning an answer to each possible
string of test results.

Suppose an interpretation with such names satisfies Extensionality, Pairing,
Union, Foundation and Infinity. If it also satisfies Power Set, we can force
**any finite pattern of answers, with each answer repeated on an entire infinite
row of distinct questions**.

First, $x\notin x$. Otherwise its singleton would violate Foundation. Likewise
$x\in y$ and $y\in x$ would violate Foundation on their pair. For each $x$,
Pairing and Union give its successor $x^+$ with precisely the members of $x$ and
$x$ itself. Form the union of the pair of $x$ and its singleton. Each successive
term in a chain of these successors contains every earlier term, so none
repeats.

Take an inductive set $I$. It contains arbitrarily many distinct terms of the
chain beginning with the empty set. Now form as many distinct tags as desired by
taking the chain **beginning with $I$ itself**. None belongs to $I$. The first
is $I$, and each later one contains $I$.

For each tag $t$, make a row of membership questions, one for each $b\in I$. Ask
whether the candidate member $\{t,b\}$ belongs to a proposed set. The row has
arbitrarily many distinct candidates, since the tag is outside $I$ and the other
member recovers $b$. Different rows have no candidates in common.

Prescribe yes or no for each row. Starting with $I$, adjoin just the tags for
the yes rows, one at a time by Pairing and Union. Call the result $U$. For every
tag and every $b\in I$,

$$
\{t,b\}\in\mathcal P(U)
\quad\Longleftrightarrow\quad
\{t,b\}\subseteq U
\quad\Longleftrightarrow\quad
t\in U.
$$

Thus the power set of $U$ would answer as prescribed on every row. Only pairs
already present in the interpretation were used as probes.

Two names using the same fixed pattern can disagree only on their combined
finite exception lists. Two different prescriptions force disagreement
throughout some row. Take more rows than there are patterns on the menu and
prescribe yes on just one row at a time. The resulting power sets would all need
different patterns. This is impossible.

The qualification about a fixed menu matters. Even one comparison with a varying
family participant can give different patterns as that participant changes. The
number of alternatives in a single question imposes no such fixed menu. The rows
above give a test of what those varying participants would have to achieve.

## 8. What is still open?

We can substitute an entire respondent in one step whenever the structural
identities justify it. Some repeating descriptions even let us reason about all
the questions in a family at once. The same identities explain why retaining the
grouping of the inputs is a separate problem. The Observer may change the
brackets without changing the participant.

ZFC asks for the existence of a set with specified members. It places no bound
on how much new writing its name might need. A proof could use an unbounded
construction, change representatives before the next call, or prove existence by
reasoning about all possible names. We have ruled out the finite menu in §6. We
have no impossibility proof for these other approaches.

For the
[question about representatives](../unworkable/one_representative_of_each_answer_pattern.md),
the distinction is already visible in §4. Knowing whether any respondent said
yes at a given question gives a union of answers. We still need a name whose
members include a representative of each whole pattern, with the same membership
relation available at the next grouping. The repeating descriptions above do not
supply that step.
