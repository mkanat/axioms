# Can we keep the best answers when we add an Entity?

Suppose we have settled the maximum possible number of individual questions with
$k$ simple Collection answers on $k+2$ Entities. We introduce one new Entity and
supply one more answer. How many questions can we settle in total, keeping all
the old answers?

In each row we may choose any starting list that attains the old maximum. The
last column lets us choose the entire list anew.

| Step           | New individual questions | Old maximum | Best total keeping the old answers |     Unrestricted |
| -------------- | -----------------------: | ----------: | ---------------------------------: | ---------------: |
| One to two     |                        9 |           2 |                                  9 |                9 |
| Two to three   |                       18 |           9 |                                 25 |               25 |
| Three to four  |                       30 |          25 |                                 53 |               53 |
| Four to five   |                       45 |          53 |                                 97 |               97 |
| Five to six    |                       63 |          97 |                            **159** |          **160** |
| Six to seven   |                       84 |         160 |                                243 |              243 |
| Seven to eight |                      108 |         243 |                            **350** |          **351** |
| Eight to nine  |                      135 |         351 |                            **484** | **At least 485** |

The difference between [two successive maxima](simple_growth.md) can overstate
what the next decision can do. At five and seven decisions the next maximum
increases by exactly the number of new questions, yet we must change an earlier
decision to attain it.

There is also a
[construction starting at nine](simple_growth.md#a-construction-that-continues-from-nine-decisions)
that settles every new question at every later step. It keeps the same ten old
questions open. From sixteen decisions on we can improve this by starting with
the [eight-decision example and adding eight Entities together](nine.md).

## Introducing one Entity at every step

Start with three Entities for the first question. Each later question must
genuinely involve one new Entity. It must still occur after we cancel common
terms. For example, we can use $(A,D)$ and $(B,D)$ as the two alternatives if
the judge is C, but D would cancel if the judge were $(C,D)$.

Under this restriction the **exact maximum for every $k\ge1$** is

$$
\boxed{3\binom{k+2}{3}-\min\{2k-1,k+3,11\}.}
$$

The first five maxima are unchanged. After that, the three ways of choosing
questions give different results.

| Decisions | One new Entity at every step | Keep an unrestricted optimum from the previous step | Unrestricted |
| --------: | ---------------------------: | --------------------------------------------------: | -----------: |
|         6 |                          159 |                                                 159 |          160 |
|         7 |                          242 |                                                 243 |          243 |
|         8 |                          349 |                                                 350 |          351 |
|         9 |                          484 |                                                 484 | At least 485 |

At eight decisions all three totals differ. After that, **eleven questions have
to stay open** if we introduce one Entity at a time. The
[first sequence](#two-sequences-of-answers) attains every maximum through eight.
A [different sequence](#keeping-the-same-eleven-questions-open) attains every
maximum from eight onward. From its eighth decision on, each new answer settles
every new question.

**No single sequence reaches all these maxima.** Keeping an optimal seven under
this restriction limits us to 483 questions at nine decisions. Allowing one
fewer at seven lets us reach 484 at nine.

Even if we
[choose the first seven decisions together](#choosing-the-first-seven-decisions-together),
we must still leave at least eleven questions open from the eleventh decision
onward. Choosing the first nine together lets us leave only ten.

## Can one answer about a new Entity settle an old question?

Suppose the new answer is consistent and the new Entity X occurs with different
weights in at least two of the three participants. If all three weights are
equal, X cancels out. For example, a question comparing $(X,B)$ and $(X,C)$ at
$(X,A)$ is just a question comparing B and C at A.

**Every strict preference that was possible among the old Entities remains
possible.** If either side could be favored before, either side can still be
favored. The only way the new answer can settle an old question is to rule out a
tie when only one side could be favored.

To see why, take any old drawing. Write $P,Q,R$ for the doubled marks of the
judge and alternatives in the new question. The judge favors the first
alternative exactly when the following quantity is positive.

$$
\|P-R\|^2-\|P-Q\|^2=(Q-R)\cdot(2P-Q-R).
$$

At least one factor uses X. Set it to zero by solving for X, temporarily
allowing coincident positions. Now append a small copy of any drawing realizing
all the answers, including the new one, in perpendicular coordinates. This
separates the labels and gives precisely the new answer, since squared distance
differences add. All the old supplied answers still hold. With a small enough
copy, every strict individual comparison in the original drawing survives.

### When the entire old Ordering survives

**If all the earlier answers are strict, every previously possible Ordering of
the old differences remains possible**, including all its ties. The new answer
can itself be a tie.

Take a drawing realizing any old Ordering. Give each old Entity its own extra
coordinate of height $\varepsilon$, zero at the others. This adds exactly
$2\varepsilon^2$ to every old squared distance, so it preserves the entire
Ordering, including ties. For sufficiently small $\varepsilon$ every supplied
strict answer survives. The old points are now affinely independent. The same
argument allows any earlier ties that hold on a regular simplex, including all
ties between individual differences.

We can now place X to give any of the three answers. As formal coefficient rows
the two factors above are independent. Otherwise the three marks would be
collinear. The middle one would contain every label in the two outer ones,
impossible since each mark uses at most two labels and a question requires at
least three.

- If exactly one factor uses X, the other is a nonzero vector by affine
  independence. The test is a nonconstant affine function of X. Its zero set is
  a hyperplane with the two preferences on opposite sides.
- If both factors use X, the test is a nonzero multiple of $(X-U)\cdot(X-V)$ for
  two distinct old affine combinations U and V. These are distinct by
  independence of the two rows and of the old points. The zero set is the sphere
  with diameter UV, with the two preferences inside and outside.

In either case we can avoid the finitely many old positions, using another
dimension if necessary.

**An earlier Collection tie can change this.** Suppose A is equally similar to B
and $(A,C)$. Then $AC=2AB$, so $BC\ge AB$, with equality exactly when B is the
midpoint of AC. Both are possible. Now X favors B over $(A,C)$. That rules out B
being the midpoint, so B must favor A over C. The new answer has settled an old
question.

## Two sequences of answers

Both sequences start with these three answers.

1. A favors $(B,C)$ over $(A,B)$.
2. $(C,D)$ favors B over $(A,D)$.
3. $(C,E)$ favors D over $(A,E)$.

**First sequence.** Continue with these answers.

4. C favors $(E,F)$ over $(A,C)$.
5. $(D,E)$ favors $(F,G)$ over $(B,E)$.
6. $(C,F)$ favors $(G,H)$ over $(A,F)$.
7. $(D,G)$ favors $(H,I)$ over $(B,G)$.
8. $(C,H)$ favors $(I,J)$ over $(A,H)$.

The first one, two, three, four and five answers settle **2, 9, 25, 53 and 97**
questions respectively. The next three totals are **159, 242 and 349**. One
realization on a line is

|  C |  A |  B |  D |  E |  F |  G |   H |  I |   J |
| -: | -: | -: | -: | -: | -: | -: | --: | -: | --: |
|  0 |  1 |  2 |  4 |  8 | -8 | 20 | -28 | 52 | -80 |

**Second sequence.** After the same first three answers, use these instead.

4. $(C,F)$ favors $(E,G)$ over $(A,F)$.
5. $(C,G)$ favors $(E,H)$ over $(A,G)$.
6. $(C,H)$ favors F over $(A,H)$.
7. $(D,E)$ favors $(H,I)$ over $(B,E)$.
8. $(C,I)$ favors $(H,J)$ over $(A,I)$.

The first six, seven and eight answers of this sequence settle **160, 243 and
350** questions respectively. One realization is

|  C |  A |  B |  D |  E |   F |   G |   H |  I |  J |
| -: | -: | -: | -: | -: | --: | --: | --: | -: | -: |
|  0 |  1 |  2 |  4 |  8 | -16 | -24 | -32 | 44 | 76 |

In the first sequence from the fifth decision on, and in the second sequence
from the seventh decision on, the same thing happens. Of all the new questions,
the only one left open asks the newest Entity to compare A with C.

### How the seventh decision settles 83 new questions

The
[first six decisions](simple_growth.md#six-answers-that-settle-160-questions)
already settle 160 questions. **The only new question left open is whether I
favors A or C.** To see how this works, write $XY$ for the distance between X
and Y. The [integer checks](extend_optimum.py) prove these twelve comparisons in
every dimension.

$$
\begin{aligned}
HI&>GI>FI>CI>BI>DI>EI,\\
FI&>AI>BI,\\
HI&>HE,\qquad DI>DH,\qquad EG<EI<EH.
\end{aligned}
$$

The first two lines give every comparison at I except A versus C. The last line
suffices at the older judges. In the order H, G, F, C, A, B, D, E, distances
increase strictly on either side of each judge. The eight old exceptions all
have their judge between the other two labels.

- At H the new distance exceeds $HE$, the largest old distance.
- At an old judge X from G through D we have $XI\ge DI>DH\ge XH$ and
  $XI>EI>EG\ge XE$. So I is farther than every old label.
- At E the new distance lies between $EG$ and $EH$, the two largest old
  distances.

This settles at least $160+83=243$ questions. The upper bound of 243 means the
remaining new question and all eight old exceptions must stay open.

### Verifying all the attainable counts

Fix C at zero. For a supplied decision write $P,Q,R$ for twice the judge's,
favored and other marks, in that order. In one coordinate the test is
$H_i=(P-Q)^2-(P-R)^2$. Each test sums to a strictly negative value over all
coordinates. For a comparison $XY>YZ$ let $f=(X-Y)^2-(Y-Z)^2$.

The verifier lists some comparisons at each step and proves the rest by
transitivity of lengths. For each listed comparison it gives a positive integer
$m$ and nonnegative integers $w_1,\ldots,w_k$, at least one positive, such that

$$
m f+\sum_{i=1}^k w_i H_i\succeq0.
$$

This implies $XY>YZ$ by summing over dimensions. For example, the first row of
the first sequence uses $m=1,w_1=2$ to prove $BC>CA$. Indeed
$\|B\|^2-\|A\|^2+2(\|2A-B\|^2-\|A-B\|^2)=\|B-2A\|^2+\|A\|^2$.

To verify each matrix, discard any zero initial row and corresponding column.
Otherwise require a positive first pivot $p$. With $v$ the column below that
pivot, replace the remaining block $M$ by $pM-vv^T$. This is completing the
square and multiplying by $p$. The verifier also checks the realizations on a
line and counts the judgments reached by transitivity after each indicated step.

## Testing every possible choice of earlier questions

Run the [upper bound check](more_decisions.md) allowing enough losses for an
optimal list to survive. Each surviving record lists two factors for every
supplied question. Their product is the test, up to sign and scale. Swapping
factors or rescaling them preserves its zero set.

For six decisions there are two records. In both, **every label occurs in at
least two tests**. A new Entity could occur in only one of the six if we kept
the first five. So no five decisions on seven Entities can be extended to the
six-decision maximum by adding one answer about an eighth Entity.

For seven decisions there are eight records with at most nine losses. After
ignoring the order and scaling of the factors and the order of the tests, four
families remain. These include every possible optimal list up to relabeling.
Some families could be unnecessary for the upper bound.

Only one family has a label occurring just once. Delete its one test, and every
remaining label occurs at least twice. So the sixth and seventh answers cannot
each have introduced just one new Entity. This proves the upper bound of 242
when we introduce one Entity at every step. The program checks the necessary
condition directly by trying to order the tests so that the first $i$ tests
together use at most $i+2$ labels, for every $i$.

## Which questions could work as the next one?

For the last steps we use the
[auxiliary drawings](more_decisions.md#auxiliary-drawings) in which every
supplied test is zero. A loss witnessed by opposite strict signs on two such
drawings persists even if some supplied answers were ties. Append a sufficiently
large copy of either drawing in perpendicular coordinates.

Suppose the old corner lines span all the old coordinates modulo translation.
The [upper bound proof](more_decisions.md#auxiliary-drawings) gives this at the
seven- and eight-decision maxima. We can therefore make the old labels affinely
independent without changing any old answer, by appending all the old corner
lines in separate dimensions.

If the new label cancels out, we are free to put it anywhere. If only one factor
uses the new label, all but at most one comparison at the new judge remain open.
Indeed, the new answer specifies a hyperplane or a half-space. We can move the
new label arbitrarily far in either direction parallel to the boundary. This
makes either of two old labels nearer, unless their difference is perpendicular
to that boundary. No two distinct old differences are parallel, by affine
independence.

So we only have to test questions with both factors using the new label. Every
old auxiliary drawing extends by solving either factor for the new coordinate in
each dimension. Hence **all the old losses witnessed this way persist**.

The corner lines after this extension still span. They project onto the old
lines, and the two ways of placing the new label differ on at least one old
line. Otherwise the two factors would give the same linear function on the
entire old space and be proportional. Subtracting two placements above the same
old line supplies the additional direction. Thus we can repeat the test with
another new label.

For each new question try both placements on every old corner line. Opposite
strict signs for a new comparison establish a new loss. We can witness further
losses by looking at ties.

### Using two tied comparisons

Let $f$ be an individual comparison. Take two pairs of corners $s,t$ and
$s',t'$. Within each pair the corners differ only in which factor they set to
zero for the same test $H_i$. Suppose $f(s)=f(s')=0$. Put

$$
a=f(s+t)-f(s)-f(t),\qquad b=H_i(s+t),
$$

and define $a',b'$ from the second pair. Form a drawing with two coordinates
$s+\varepsilon b't$ and $s'-\varepsilon bt'$. Every $H_j$ with $j\ne i$ vanishes
in each coordinate since the two corners of each pair share a zero factor. All
tests vanish on all four corners, so the two contributions to $H_i$ are
$\varepsilon b'b$ and $-\varepsilon bb'$. They cancel. This is an auxiliary
drawing, and its comparison is

$$
\varepsilon(ab'-a'b)+\varepsilon^2\big((b')^2 f(t)+b^2 f(t')\big).
$$

If $ab'\ne a'b$, small positive and negative values of $\varepsilon$ give
opposite strict signs. The program checks for this by cross multiplication.

### Seven to eight

The check finds nine losses on the old auxiliary drawings of each of the four
families. It remains to find one new loss for each of the 23,904 possible
questions with both factors using the new label.

| Families | Old losses per family | New questions excluded by signs | By ties | Remaining |
| -------: | --------------------: | ------------------------------: | ------: | --------: |
|        1 |                     9 |                          23,850 |      54 |         0 |
|        3 |                     9 |                          23,900 |       4 |         0 |

Thus every possible eighth answer costs at least one new loss if we keep an
optimal seven. At most 350 questions can be settled this way. The second
sequence reaches 350.

### Eight to nine

Repeat the [eight-decision check](more_decisions.md) with up to nine losses. It
gives eight records, or four different families after normalization. For each
family we witness nine losses and need to find at least two more for every
possible ninth question. The tests by opposite signs exclude 154,979 of the
$4\cdot38,790$ possibilities with both factors using the new label. The test
using ties excludes the other 181. This leaves at most $495-11=484$ settled
questions.

To attain 484, keep the
[eight-decision example](simple_growth.md#improving-the-construction-with-simultaneous-decisions).
Add the answer **$(C,K)$ favors I over $(A,K)$**. With C at zero this gives
$K=2I+h$, where $\|h\|<AC$. The [verifier](simple_growth.py) settles all 135 new
questions except C versus K at I and A versus K at I. The nine old exceptions
persist.

This also narrows the [open problem](simple_growth.md) at nine decisions. **Any
list on eleven Entities settling more than 485 questions must use every Entity
in at least two decisions after cancellations.** An unused Entity can be placed
freely. If one occurs only once, move its test to the end. At most nine losses
can occur after the first eight, since every loss persists. The four families
above cover every such list, even if a further old question allows just one
preference and a tie. Each costs at least two new losses, which is impossible
here.

### Why eleven questions must stay open

Suppose we introduce one Entity at a time. Recall that a
[loss](more_decisions.md) requires that **both strict preferences remain
possible**. Every loss persists by the
[rule for a new Entity](#can-one-answer-about-a-new-entity-settle-an-old-question).
So if at most ten losses occur after eight or more decisions, the first seven
also have at most ten. Run the seven-decision check with that allowance.

On nine labels the check gives 76 records, of which 39 are different after
normalization. Only eight allow the first $i$ tests to fit on $i+2$ labels at
every step. For each, the Python check witnesses ten old losses. It finds at
least two more losses for all but 50 choices of family and eighth question. In
all 50 remaining cases it finds one more.

This gives at least eleven losses by the eighth step, a contradiction. So **349
is the maximum** at eight and $N(k)-11$ is an upper bound for every $k\ge8$,
where $N(k)=3\binom{k+2}{3}$. This argument permits ties among the supplied
answers.

### Why the best seven cannot lead to the best nine

Still introducing one Entity per step, suppose the first seven decisions settle
242 questions. They must come from the same eight families. To settle 484
questions at nine, the eighth question must be among the 50 possibilities above,
and the ninth must leave no new loss. Check every ninth question for those 50
lists. Their corners still span, so the hyperplane argument excludes every ninth
question with only one factor using the new label.

| Step   | Starting lists | Choices per list | New losses needed for exclusion | Excluded by opposite signs | Excluded using ties | Remaining |
| ------ | -------------: | ---------------: | ------------------------------: | -------------------------: | ------------------: | --------: |
| Eighth |              8 |           23,904 |                               2 |                    190,270 |                 912 |        50 |
| Ninth  |             50 |           38,790 |                               1 |                  1,937,426 |               2,074 |         0 |

Every path loses at least twelve questions in total. The
[continuation of the first sequence](#continuing-the-first-sequence-indefinitely)
attains $495-12=483$ at nine. We can gain a question at nine only by giving one
up earlier.

### Choosing the first seven decisions together

Allow any seven questions on nine Entities. Then introduce one Entity per
question. **For every $k\ge11$ the exact maximum is still $N(k)-11$.** In
particular, to leave just ten questions open indefinitely, choosing seven
initial answers together is insufficient.

Suppose we could keep at most ten losses through the eleventh decision. Begin
with all 39 families from the seven-decision check, without requiring any order
of introduction. The auxiliary drawings already witness twelve losses in two
families, ten in 33 and nine in four. Discard the first two. For each of the
remaining lists, try every next question with both factors using the new label.
At each step retain only those lists for which we cannot yet exhibit eleven
losses. The same argument about spanning applies at every step.

| Step     | Starting lists | Choices per list | Excluded by opposite signs | Excluded using ties | Remaining |
| -------- | -------------: | ---------------: | -------------------------: | ------------------: | --------: |
| Eighth   |             37 |           23,904 |                    883,572 |                 825 |        51 |
| Ninth    |             51 |           38,790 |                  1,976,543 |               1,743 |         4 |
| Tenth    |              4 |           60,280 |                    241,043 |                  75 |         2 |
| Eleventh |              2 |           90,354 |                    180,680 |                  28 |         0 |

Thus the eleventh loss is unavoidable by step eleven. It persists at all later
steps. The next construction attains the bound.

## Keeping the same eleven questions open

Here is a sequence that reaches the bound for every $k\ge8$. It leaves eleven
questions open after seven answers, one more than necessary at that stage. It
then settles every new question at every later step. The eighth answer, for
example, settles all 108 new questions.

### The decisions

Put C at zero and A at a unit vector $e$. Start with A favoring $(B,C)$ over
$(A,B)$. As in the
[doubling construction](simple_growth.md#the-doubling-construction), use four
more answers to get D, E, F and G at approximately twice the previous position.
Each line below gives one decision, except the first line, which records those
four doublings. Each $h$ is a fresh vector of norm less than one.

$$
\begin{aligned}
D&=2B+h,\quad E=2D+h,\quad F=2E+h,\quad G=2F+h,\\
H&=F+G+h,\\
I&=D+e-H+2h,\\
J&=I+e-G+h,\\
K&=H+e-J+h,\\
L&=G+K+h,\\
M&=J+e-L+h,\\
N&=M-K+h,\\
O&=N-E+h,\\
P&=M+O-e+h,\\
Q&=N+P+h,\\
R&=J+Q-e+h,\\
S&=P+R+h,\\
T&=Q+S+h.
\end{aligned}
$$

For a sum $Z=X+Y+h$, the judge $(C,Z)$ favors $(X,Y)$ over $(A,Z)$. For
$Z=X+Y-e+h$, interchange A and C. This also specifies the subtractions. For
example, $J=I+e-G+h$ means $(A,I)$ favors $(G,J)$ over $(C,I)$. We use an
individual for a repeated label.

There is one special case. **$(A,D)$ favors $(H,I)$ over B.** This gives

$$
\|H+I-D-e\|<\|D+e-2B\|<2,
$$

which explains the error $2h$ at I. Allowing this error to vary independently
only enlarges the set of drawings to check.

From now on, write $Z_0=R,Z_1=S,Z_2=T$. For $i\ge2$ have $(A,Z_{i+1})$ favor
$(Z_i,Z_{i-2})$ over $(C,Z_{i+1})$. That is,

$$
Z_{i+1}=Z_i+Z_{i-2}-e+h_i.
$$

One realization takes B at $2e$ and all errors zero. In units of $AC$ the
positions are

| Label    |  C |  A |  B |  D |  E |  F |  G |  H |   I |   J |   K |   L |
| -------- | -: | -: | -: | -: | -: | -: | -: | -: | --: | --: | --: | --: |
| Position |  0 |  1 |  2 |  4 |  8 | 16 | 32 | 48 | -43 | -74 | 123 | 155 |

| Label    |    M |    N |    O |    P |    Q |     R |     S |     T |
| -------- | ---: | ---: | ---: | ---: | ---: | ----: | ----: | ----: |
| Position | -228 | -351 | -359 | -588 | -939 | -1014 | -1602 | -2541 |

### The eleven exceptions

The [verifier](extend_optimum.py) checks through $Z_{10}$. First apply the
[bounds on lengths](simple_growth.md#how-to-certify-an-individual-answer) to the
expressions above. This leaves nineteen comparisons unchecked. For eight of them
use the [integer certificates](#verifying-all-the-attainable-counts) with the
original decisions, including the comparison at $(A,D)$. These prove

$$
\begin{aligned}
IC&>CG,\quad HA>AI,\quad ID>DH,\quad CI>IJ,\\
AI&>IJ,\quad LH>HI,\quad LI>IM,\quad MI>IK.
\end{aligned}
$$

The remaining questions, with the judge in the middle, are exactly

$$
CAB,\ CBD,\ ABD,\ CDE,\ ADE,\ CEF,\ AEF,\ CFG,\ AFG,\ FGH,\ HBI.
$$

All involve only the first nine labels. Since all supplied answers are strict,
the [set of old Orderings](#when-the-entire-old-ordering-survives) is unchanged
at each addition. Thus the check also gives every shorter prefix.

We can see all eleven questions change by varying just one input. Use $C=(0,0)$,
$A=(3,0)$ and $B=(5,t)$. Take the same error $(0,-1)$ at all four doublings and
zero error thereafter. In particular $D+A-2B=(3,-1)$, so the special decision at
$(A,D)$ holds strictly. The horizontal coordinates never change and are
distinct. For the questions in the order above, $YZ^2-XY^2$ at $t=0$ and $t=16$
respectively gives

$$
\begin{aligned}
&-5,\ 1,\ 22,\ 3,\ 54,\ 7,\ 118,\ 15,\ 246,\ -15,\ -724,\\
&251,\ -31,\ -10,\ -61,\ -10,\ -121,\ -10,\ -241,\ -10,\ 241,\ 12.
\end{aligned}
$$

Every sign reverses. Each question can also have a tie at an intermediate
height. The verifier checks these examples through $Z_{10}$. From R onward the
horizontal coordinates decrease strictly by the recurrence.

### Why the sequence can continue

Replace each position $Y$ by $e-Y$. This preserves distances and puts the new
points on the right. For $x_i=e-Z_i$ we get $x_{i+1}=x_i+x_{i-2}-h_i$, exactly
the
[recurrence used for the ten-question construction](simple_growth.md#why-no-further-judgments-are-lost).
The order through T is now

$$
L,K,H,G,F,E,D,B,A,C,I,J,M,N,O,P,Q,R,S,T.
$$

All eleven exceptions have their judge between the other two labels. Thus
distances increase strictly on each side of each judge. The same proof applies
with L as the leftmost label and R, S, T as the three starting points. Keep the
**original** vector $F$ as reference, with $t=\|F\|>5$. The verifier gives these
bounds by adding the absolute coefficients of the errors and $e$.

| Position $y$ |     $a$ | Bound on $\|y-aF\|$ |
| ------------ | ------: | ------------------: |
| $e-L$        | $-39/4$ |              $55/4$ |
| $e-R$        | $257/4$ |             $413/4$ |
| $e-S$        | $203/2$ |             $327/2$ |
| $e-T$        |   $161$ |               $260$ |

In particular the leftmost position has norm at most $11.5t+26.5$. Each starting
error is at most $2.5a-1$, with all three multipliers above $51.5$. For each
starting point $y$ and successive displacement $d$ in this order the verifier
also checks $\|y+h+d\|>\|y+h-d\|$ for $\|h\|\le1$. These are all the hypotheses
used in the proof for the ten-question construction. Hence every subsequent step
settles every new question. This proves the formula.

## Continuing the first sequence indefinitely

With one new Entity at each step the first sequence settles exactly

$$
N(k)-\min\{2k-1,k+3\},\qquad N(k)=3\binom{k+2}{3}.
$$

This proves an achievable count for every $k$. Optimality has been checked
through eight. From the fifth step on, **the only new question left open asks
the newest Entity to compare A with C**.

Put C at zero and A at a unit vector $e$. Use capital letters for the other
positions. Write $X_0=E,X_1=F,X_2=G,\ldots$. For $i\ge2$ take $T=D,S=B$ for even
$i$ and $T=C,S=A$ for odd $i$. Give one answer.

**$(T,X_{i-2})$ favors $(X_{i-1},X_i)$ over $(S,X_{i-2})$.**

The first four instances are exactly decisions five through eight above. For
example the ninth answer has $(D,I)$ favoring $(J,K)$ over $(B,I)$. Write
$X_i=(-1)^i y_i$ and put $\rho=\|D-B\|$. We get

$$
\begin{aligned}
B\cdot e&>3/2,\quad \|D-2B\|<1,\quad \|E-2D\|<1,\quad \|F+E\|<1,\\
y_i&=y_{i-1}+y_{i-2}+p_i,\\
\|p_i-D\|&<\rho\quad(i\text{ even}),\qquad
\|p_i\|<1\quad(i\text{ odd}).
\end{aligned}
$$

The line example continues by taking $p_i=D$ or $0$ respectively. Here is a
geometric proof of the count that also covers the first eight steps without
using the integer certificates.

### A common set of directions

Consider the cone of all positive multiples of vectors in the ball of radius
$R=\max\{1,(2+\rho)/3\}$ about D. Every unit vector $u$ in this cone satisfies

$$
D\cdot u>\rho+1.
$$

Indeed $\rho>\|B\|-1>1/2$, and

$$
\begin{aligned}
\|D\|^2&=2\|B\|^2+2\rho^2-\|D-2B\|^2\\
&>7/2+2\rho^2>R^2+(\rho+1)^2.
\end{aligned}
$$

For $R=1$ the last difference is $(\rho-1)^2+1/2$. For $R=(2+\rho)/3$ it is
$8(\rho-11/8)^2/9+3/8$. The ray through $u$ comes within $R$ of D, giving the
projection bound.

Every $y_i$ and every gap $y_i-y_{i-2}$ lies in this cone. Put $s_i=1$ for even
$i$ and $s_i=2R-2$ for odd $i$. We choose positive numbers $a_i$ so that

$$
\|y_i-a_iD\|<a_i R-s_i.
$$

Start with $a_0=a_1=2$. The two errors are less than one and two respectively.
For the induction, the gap $y_i-y_{i-2}=y_{i-1}+p_i$ lies in a positive multiple
of the ball.

- For odd $i$ take the multiple $a_{i-1}$. Adding $p_i$ uses less than the
  margin $s_{i-1}=1$.
- For even $i$ take the multiple $a_{i-1}+1$. Adding $p_i$ shifts the center by
  D and adds an error less than $\rho\le 3R-2=R+s_{i-1}$.

Add this multiple to $a_{i-2}$ to obtain $a_i$. Adding the gap to $y_{i-2}$
preserves the margin $s_{i-2}=s_i$ by the triangle inequality.

For the rest of the proof consider projections along any unit vector $u$ in the
cone. Every vector in the cone projects positively, since $D\cdot u>\rho+1>R$.
Even $p_i$ project to more than one, odd $p_i$ to strictly between minus one and
one. The projections of $y_0,y_1$ exceed $2\rho+1,2\rho$ respectively. Thus
every $y_i$ projects to more than one, and for $i\ge2$ its projection exceeds
both preceding projections.

### Distances on the same side

Use the order

$$
\ldots,X_5,X_3,X_1,C,A,B,D,X_0,X_2,X_4,\ldots
$$

Every displacement to the right, except possibly from C to A, projects
positively along every direction in the cone. This holds for the gaps just
proved to lie in the cone. For the central part, $B\cdot u\ge D\cdot u-\rho>1$,
so $(B-e)\cdot u>0$ as well. Also $D-B$ is within $1/2$ of $D/2$, and $E-D$ is
within one of D. From F to C or A use the projection of $y_1$.

The [first three decisions](simple_growth.md#the-doubling-construction) give
strictly increasing distances on each side of each judge, with five questions
left open across the two sides. Adding F preserves this order. In fact
$D\cdot e>2$, so $y_1\cdot e>2$ and F favors C over A. The other distances from
F increase as we go right by the positive projections along $y_1$ and the old
ordering at C. At every older judge to the right of C, F is farther than C.

Of the questions crossing from one side to the other, only E versus F at C and
at A can now be open. Indeed $\|y_1\|>2\|D\|-2>\|D\|$, and
$\|e+y_1\|>\|D\|>\|D-e\|$. At B and D, F is farther than even E. For either
judge $z$ we have

$$
\|z+y_1\|^2-\|z-E\|^2=(E+y_1)\cdot(2z+y_1-E)>0
$$

since the first factor is in the cone, $z$ projects to more than one and
$\|y_1-E\|<1$.

Inductively append $X_i$ for $i\ge2$ at its end of the order. At every older
judge the distance to $X_i$ exceeds the distance to the previous extreme
$X_{i-2}$ on that side. At the extreme itself this follows because the gap is
nonzero. Elsewhere the gap has positive dot product with the displacement toward
that extreme. At the new judge every comparison between two older labels except
A versus C is settled too. Moving the judge from $X_{i-2}$ to $X_i$ increases
the squared distance difference in favor of the nearer end of each pair by twice
the dot product with the gap, using the orientation toward the new extreme.

### Comparing opposite sides

Reflect the whole drawing and reverse the order for odd $i$, so the new point
$y_i$ is on the right. The previous right extreme is $y_{i-2}$, and the leftmost
point is $-y_{i-1}$.

At a judge $z$ between $-y_j$ and $y_i$, the new distance exceeds the distance
to $-y_j$ exactly when

$$
(y_i+y_j)\cdot(y_i-2z-y_j)>0.
$$

The first factor lies in the cone. So we only need the sign of the projection of
the second factor.

At every judge other than the previous right extreme, the new point is farther
away than even the leftmost point. To prove it we compare with $j=i-1$ at the
second point from the right in the old order. Compare each judge farther left
directly with that judge. Its distance to the new point is larger and its
distance to the leftmost point is smaller. If the two judges are C and A, we
check both directly instead.

For $i\ge5$ this judge is $z=y_{i-4}$. The second factor is

$$
y_{i-5}+p_{i-3}+p_{i-2}+p_i.
$$

Its projection is positive. The first term projects to more than one, at least
one other term to more than one and each of the rest to more than minus one.
Here are the three initial cases for the same comparison.

- For $i=2$ at D the second factor is $E-2D+p_2$, with positive projection since
  $\|E-2D\|<1$.
- For $i=3$ at C and A the second factors are $y_1+p_3$ and $y_1+p_3+2e$. Both
  project positively. If $\rho\ge3/2$, then $y_1$ projects to more than three.
  Otherwise $R<2$ and $D\cdot e>2$, so $e$ projects positively too.
- For $i=4$ at E the second factor is $y_1-y_0+p_2+p_4$, with positive
  projection since $\|y_1-y_0\|<1$.

At the previous extreme $z=y_{i-2}$ use two comparisons, the second one for
$i\ge3$.

| $j$   | $y_i-2z-y_j$  | Projection |
| ----- | ------------- | ---------- |
| $i-1$ | $p_i-y_{i-2}$ | Negative   |
| $i-3$ | $p_i+p_{i-1}$ | Positive   |

For the first row even $p_i$ project to less than $D\cdot u+\rho$, which is less
than $y_0\cdot u$. Odd $p_i$ project to less than one. In the second row one
term projects to more than one and the other to more than minus one. For $i=2$
the second farthest point from E is C. Here $\|y_2-y_0\|=\|y_1+p_2\|>\|y_0\|$ by
projecting along $y_0$ and using $\|y_1-y_0\|<1$. Thus the new distance always
falls strictly between the two largest old distances at this judge.

### Two drawings reverse every open question

Use a scale with $AC=3$ in both drawings.

| Entity | First drawing | Second drawing |
| ------ | ------------: | -------------: |
| C      |       $(0,0)$ |        $(0,0)$ |
| A      |       $(3,0)$ |        $(3,0)$ |
| B      |       $(5,0)$ |       $(5,81)$ |
| D      |      $(10,1)$ |     $(10,161)$ |
| E      |      $(20,3)$ |     $(20,321)$ |
| F      |    $(-20,-4)$ |   $(-20,-320)$ |

Both satisfy the first four decisions. For the questions
$CAB,CBD,ABD,CDE,ADE,ECF,EAF$, with the judge in the middle, the values of
$YZ^2-XY^2$ for $XYZ$ are

$$
\begin{aligned}
&-5,\ 1,\ 22,\ 3,\ 54,\ 7,\ 247,\\
&6556,\ -161,\ -140,\ -321,\ -270,\ -641,\ -401.
\end{aligned}
$$

Set $p_2=D$ in the first drawing and $p_2=D-(80,0)$ in the second, where
$\rho=\|(5,80)\|>80$. At all later even steps take $p_i=D$, and at odd steps
take $p_i=0$. All decisions hold strictly. The first coordinates of $y_2,y_3$
are $50,70$ in one drawing and $-30,-10$ in the other. Each subsequent step sums
the last two values and adds zero or ten. They stay at least 50 in the first
drawing and at most $-10$ in the second. The increasing second coordinates of
the $y_i$ from G onward separate the new labels.

Thus at every new judge from G onward the two drawings give opposite answers for
A versus C. Together they account for all seven early exceptions and the one new
exception per step. This proves the count for every prefix.

## Reproduction

Run `python3 ai/inference/collections/support/extend_optimum.py` without
arguments for a quick check of the constructions. To repeat the upper bound
checks, run the following commands from the repository root. The C++ program
returns status one when it finds surviving records, as expected for these runs.

```sh
p=ai/inference/collections/support
for k in 6 7 8
do
  case "$k" in
    6) limit=9 ;;
    7) limit=11 ;;
    8) limit=10 ;;
  esac
  g++ -std=c++20 -O3 -march=native -fopenmp -DDECISIONS=$k -DLIMIT=$limit \
    "$p/more_decisions.cpp" -o /tmp/optimal-families
  OMP_NUM_THREADS=16 /tmp/optimal-families >"/tmp/families-$k" || test "$?" = 1
done
python3 "$p/extend_optimum.py" /tmp/families-6 /tmp/families-7 /tmp/families-8
```

The extra eight-decision run is only needed for the
[transition from eight to nine](#eight-to-nine). To check the formula for
introducing one Entity at every step, it suffices to run the six- and
seven-decision jobs and omit the last file. The verifier also checks that the
known constructions occur in the corresponding outputs.
