# What changes if we can ask about shorter texts?

In the [fox example](README.md), every individual question in the original text
gives the same answer with `squirrel` as with `obscured`. We can distinguish the
phrase answers by asking about one word **in the absence of the other**.

| Ending   | First individual answer | Second individual answer              | Therefore `quick brown` favors |
| -------- | ----------------------- | ------------------------------------- | ------------------------------ |
| squirrel | `brown` favors `the`    | Without `brown`, `quick` favors `the` | **the**                        |
| obscured | `quick` favors `fox`    | Without `quick`, `brown` favors `fox` | **fox**                        |

In each question the alternatives are `the` and `fox`. The second question keeps
the last word. Both deductions are exact for the
[whole-sentence interaction](README.md#what-is-the-model-actually-comparing).
They don't assume that a phrase behaves as a midpoint.

## The rule

Let $M$ be any positions already removed and $L(M)$ the log probability of what
remains. Juxtaposing letters below means taking the union of their positions.
Everything kept stays in its original order, with its original tokens.

Write $D_M(X;Y,Z)$ for the advantage of $Y$ over $Z$ at $X$.

$$
D_M(X;Y,Z)=L(MXY)-L(MY)-L(MXZ)+L(MZ).
$$

We have an identity for two parts of a phrase.

$$
D_M(AB;Y,Z)=D_M(A;Y,Z)+D_{MA}(B;Y,Z).
$$

The two intermediate terms cancel. So if the two individual answers point in the
same direction, the pair must agree with them. One tie leaves the other answer
in force. Two ties force a tie. We can also take $B$ first.

For `squirrel`, taking `brown` first gives $0.877+0.303=1.180$ nats. For
`obscured`, taking `quick` first gives $-0.718-3.978\approx-4.696$. For `jumped`
both paths give opposite signs on their two steps. The actual total is negative.
Neither two-step proof gives us that conclusion.

Two individual measurements **in the same text** can count a shared effect
twice. The two-step identity shows which context is needed to account for it.

## What if the alternatives are pairs?

We can move from $CD$ to $EF$ through $CF$. The shared word in each comparison
drops into the removed context.

$$
D_M(X;CD,EF)=D_{MC}(X;D,F)+D_{MF}(X;C,E).
$$

There are four possible intermediate pairs, with one member from each side. If
$X=AB$, split the anchor as well. For example, the following four ordinary
answers all favoring their first alternative would suffice.

| Already removed | Anchor | Alternatives |
| --------------- | ------ | ------------ |
| $C$             | $A$    | $D$ or $F$   |
| $AC$            | $B$    | $D$ or $F$   |
| $F$             | $A$    | $C$ or $E$   |
| $AF$            | $B$    | $C$ or $E$   |

We get **40 distinct shortest proofs** by considering both orders of splitting.

- Split the anchor first. There are two orders and four independent choices of
  intermediate pair for each anchor member, giving $2\cdot4^2=32$.
- Split the alternatives first. There are four intermediate pairs and two
  choices of first anchor member on each step, giving $4\cdot2^2=16$.
- Eight use the same anchor order and the same intermediate pair throughout. We
  counted them twice.

Here a proof means a set of individual questions whose numerical advantages add
to the requested advantage. For the answers alone to settle it this way, all
nonzero signs in that proof must agree.

## How few contextual questions suffice?

Let the anchor have $h$ members. Let each alternative have $k$ members. All
participants are disjoint. We allow any sequence of distinct single tokens, in
any causal predictor. The only premises allowed are individual questions in the
original text or its subsequences. When
[we can choose the answers](../../../../../inference.md#we-control-the-answers),
the exact minimum for any desired result is

$$
hk.
$$

**Upper bound.** Split the anchor one word at a time. For each word, swap one
member of the first alternative for a member of the second until all $k$ have
been replaced. Each swap gives one individual question in a shorter text.
Choosing all $hk$ answers in the desired direction suffices. The construction
below also lets us realize these answers.

**Lower bound.** Give the log probability of each retained text an extra term
$w_{ij}$ whenever it contains both words $i$ and $j$. Treat these terms as
independently variable. Expanding $D$ shows that an individual answer can see
just two of them, $w_{ij}-w_{i\ell}$, where $i$ is its anchor. The target sees
every cross term from its anchor to either alternative, $2hk$ terms in all. If
any is missing, we can change just that coefficient and force the target to
either side or to equality, preserving every supplied answer.

To justify the freedom to do this, take any finite table of modified log
probabilities for the subsequences. Give the empty sequence log probability
zero. Subtract $C$ per retained token. This has no effect on any interaction.
For a sufficiently large $C$, the sum of the probabilities of all allowed
one-word extensions of each prefix is less than the probability of that prefix.
Use the ratios as conditional probabilities. Put the leftover mass on an unused
token. Distinct words make these subsequences unambiguous. This constructs a
causal predictor. No assertion about the freedom to edit a particular
transformer's parameters is needed.

### Why the list of shortest proofs is complete for three pairs

At equality in the lower bound, every cross term must appear once. A premise
cannot cover two terms with the same target sign. If it did, raising both
coefficients together would preserve that premise and change the target.
Therefore each premise compares one term on each side at the same anchor member.
Orient it like the target.

The $hk$ premise advantages must now add to the target **identically**.
Otherwise take a table where the difference from their sum is nonzero. Subtract
out each premise advantage by adjusting its own unique positive cross term. The
resulting table gives zero for every premise while leaving a nonzero target. We
could add any multiple of that table to an existing solution, preserving the
supplied answers but varying the target.

Words outside the three groups, if present, must remain in every shortest proof.
To see this, add a term that applies only when one particular cross pair and an
outside word are all present. The target sees the term. The only premise that
could see it is the one covering that pair.

For three pairs we therefore have two choices of matching per anchor member and
eight possible deletion contexts for each of four questions. The
[exhaustive check](test_contexts.py) expands all $2^2\cdot8^4=16{,}384$
possibilities as linear forms. Exactly the 40 above agree identically. Each
premise can still be varied independently with its own cross term, so mixed
strict signs leave the choice open given just that set.

The [five-answer result](counts.md) asks a different question. It uses
individual judgments in one text and asks about a Euclidean midpoint. Here we
vary the context and ask about the measured effect on the sequence.

## How often did we get a proof?

We used the same four models and adjacent anchors as the
[prediction experiment](trial.md), with the extra contexts as premises.

| Texts    | Alternatives | Phrase questions | Shortest proof found | Of these, members originally disagreed |
| -------- | ------------ | ---------------: | -------------------: | -------------------------------------: |
| First 27 | Two words    |           19,956 |               13,262 |                                  3,575 |
| Next 135 | Two words    |          104,412 |               68,604 |                                 18,837 |
| First 27 | Two pairs    |            8,160 |                4,153 |                                        |

[The program](contexts.py) checked every deduction against the direct answer.
Every one matched, as the identities require. A failed search here just says
there was no proof of minimum length. More premises might settle the question.

The extra contexts cost information. For example, to look for all the
four-question proofs we supplied 152,352 individual answers across the first 27
sentences and four models. Measuring those answers uses some of the same log
probabilities as measuring the target. This is a result about what follows from
which judgments. For a way to **skip** measurements, see the
[approximate estimate](trial.md#can-we-save-model-evaluations).

[Reproduce the checks](reproduce.md#compare-shorter-contexts)
