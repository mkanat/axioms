# Nine open questions from sixteen decisions onward

For every $k\ge16$ there is a set of $k$ simple Collection answers on $k+2$
Entities that leaves exactly nine individual Similarity questions open. This
gives $F(k)\ge N(k)-9$. At sixteen decisions it gives **2,439 of 2,448**.

This is the **exact maximum** if any eight of the decisions use just ten
Entities. Those eight alone leave at least nine questions on which both
preferences are possible, even with
[the best possible choices](more_decisions.md). The
[argument below](#keeping-a-group-of-earlier-answers) shows why adding the rest
of the decisions together cannot beat this bound. The unrestricted maximum is
still open.

## The decisions

Start with the
[eight-decision example](simple_growth.md#improving-the-construction-with-simultaneous-decisions).
Each row below says the first participant favors the second over the third. A
pair of letters denotes its midpoint, so AA is A.

| Decision | Judge | Favored | Other |
| -------: | :---: | :-----: | :---: |
|        1 |  AA   |   BC    |  AB   |
|        2 |  CD   |   BB    |  AD   |
|        3 |  CE   |   DD    |  AE   |
|        4 |  CF   |   EE    |  AF   |
|        5 |  CG   |   EH    |  AG   |
|        6 |  CH   |   FI    |  AH   |
|        7 |  CI   |   EJ    |  AI   |
|        8 |  CJ   |   GG    |  AJ   |
|        9 |  AK   |   LJ    |  CK   |
|       10 |  CM   |   LF    |  AM   |
|       11 |  CN   |   KM    |  AN   |
|       12 |  CP   |   NL    |  AP   |
|       13 |  AP   |   QJ    |  CP   |
|       14 |  CQ   |   RI    |  AQ   |
|       15 |  AR   |   OK    |  CR   |
|       16 |  CP   |   OF    |  AP   |
|       17 |  CH   |   SR    |  AH   |
|       18 |  CS   |   TM    |  AS   |
|       19 |  CS   |   UO    |  AS   |
|       20 |  CS   |   VQ    |  AS   |

Use rows 9 through 16 together. The last four specify the gaps from O to P, P to
Q and Q to R, and also the whole displacement from O to R. Together they
determine where K can lie.

Put $C=0$, $A=e$, $\|e\|=1$, so $B\cdot e>3/2$. For each later row let $h_i$ be
twice the displacement from the favored participant to the judge. Then
$\|h_i\|<1$. Adding the three displacements gives

$$
K=F-I-J+2e-h_{13}-h_{14}-h_{15}+h_{16}.
$$

All positions now follow by substitution. On the line with $e=1$, $B=2$ and all
errors zero, K through R lie at $138,203,219,357,544,560,625,681$. Rows 17
through 20 extend the group to the left. From right to left the full order is

$$
R,Q,P,O,N,M,L,K,F,E,D,B,A,C,G,H,I,J,S,T,U,V.
$$

After row 20 start with $x_0=T,x_1=U,x_2=V$. For $i\ge2$, have $(C,x_{i+1})$
favor $(x_i,x_{i-2})$ over $(A,x_{i+1})$. This gives

$$
x_{i+1}=x_i+x_{i-2}+h,\qquad \|h\|<1.
$$

## Verification

Run `python3 nine.py` to check the finite arithmetic with
[this script](nine.py). It uses the
[rational comparison test](simple_growth.md#how-to-certify-an-individual-answer)
through $x_{10}$, using the extra choice $q=7/8$ to select weights for L versus
O at N. Every comparison is certified except the following nine, with the judge
in the middle.

$$
CAB,\ CBD,\ ABD,\ CDE,\ ADE,\ CEF,\ AEF,\ CGJ,\ AGJ.
$$

Two planar drawings reverse all nine answers. In units of $1/9$, take $e=(9,0)$,
$h_2=h_3=h_4=(-8,-4)$ and all other errors zero except $h_8$. Take $B=(14,5)$
and $h_8=(8,0)$ in the first drawing, $B=(14,-30)$ and $h_8=(0,8)$ in the
second. The script verifies each supplied answer and the nine sign changes.

For the
[proof that the recurrence continues](simple_growth.md#why-no-further-judgments-are-lost),
read the order from R toward V. The leftmost point in that proof is now R. Use
$-R$ as the reference vector and a ball of radius $6$. Substitution gives
$t=\|R\|>152$ and the following bounds.

| Position $y$ | $42a$ | Bound on $42\|y+aR\|$ |
| :----------: | ----: | --------------------: |
|      T       |  $58$ |                 $286$ |
|      U       |  $78$ |                 $300$ |
|      V       |  $83$ |                 $232$ |

Thus $\|y+aR\|\le6a-1$. The script checks $\|y+h+d\|>\|y+h-d\|$ for $y=T,U,V$,
every successive displacement $d$ in the displayed order, and $\|h\|\le1$. Thus
the same argument preserves the order. In all three comparisons of sums of gaps
the multiplier is at least $58/42$. With $b(t)=\sqrt{t^2-6^2}-6>0.95t$, we have
$(58/42)b(t)-4>t=\|R\|$, enough for all three comparisons. Every finite prefix
from row 16 onward can be continued with zero errors, so the proof covers every
such prefix.

## Keeping a group of earlier answers

Suppose $k$ decisions on $k+2$ Entities leave fewer than $3k$ individual
questions on which both preferences are possible. Choose any $r$ of the
decisions involving just $r+2$ Entities. **Every strict preference possible on
those Entities given just the $r$ answers remains possible given all $k$.** This
also holds for any finite set of simultaneously possible strict preferences.

To see this,
[choose one linear factor per question](three_decisions.md#adding-heights).
Every selection gives independent equations, since a dependence would
[lose at least $3k$ judgments](three_decisions.md#independent-selections). The
resulting lines span a space containing every coordinate column of every
realization, modulo translation. Indeed, the
[release argument](three_decisions.md#if-the-lines-fail-to-span) identifies the
rows cutting out their span. If any of these rows had nonzero value on a
realization, the
[motion along a line](three_decisions.md#moving-a-drawing-along-a-line) would
again lose at least $3k$ judgments.

Thus some selected line separates two old Entities. On this selection the last
$k-r$ equations are invertible in the $k-r$ new coordinates. Otherwise a nonzero
solution with the old coordinates all zero would also be on the selected line,
which is impossible.

Start with any drawing for the $r$ answers. In each dimension solve those $k-r$
equations to place the new Entities. This ties every new question. Append a
sufficiently small copy of a realization of all $k$ answers in perpendicular
dimensions. The copy separates every pair, gives the required new answers and
preserves the old answers. All the specified strict preferences in the starting
drawing survive.

In particular, to leave fewer than nine questions open one must avoid **both**
seven decisions on nine Entities and eight decisions on ten Entities, by the
[seven- and eight-decision lower bounds on losses](more_decisions.md).
