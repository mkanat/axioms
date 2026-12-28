# Nine open questions from thirteen decisions and seven from fifteen

For every $k\ge13$ there is a set of $k$ simple Collection answers on $k+2$
Entities that leaves exactly nine individual Similarity questions open. For
every $k\ge15$ other constructions leave exactly seven open.

| Decisions | Individual questions | Settled | Open |
| --------: | -------------------: | ------: | ---: |
|        13 |                1,365 |   1,356 |    9 |
|        15 |                2,040 |   2,033 |    7 |
|        16 |                2,448 |   2,441 |    7 |
|        17 |                2,907 |   2,900 |    7 |

Each construction attains the **exact maximum** under a restriction on the
earlier answers. Nine open questions are necessary if any eight decisions use
just ten Entities. Seven are necessary if any four decisions use just six. This
follows from the [eight-decision](more_decisions.md) and
[four-decision](four_decisions.md) bounds and the
[argument below](#keeping-a-group-of-earlier-answers). The unrestricted maximum
remains open.

## The decisions

Each row says the first participant favors the second over the third. A pair of
letters denotes its midpoint, so AA is A. All examples start with the same four
answers.

| Decision | Judge | Favored | Other |
| -------: | :---: | :-----: | :---: |
|        1 |  AA   |   BC    |  AB   |
|        2 |  CD   |   BB    |  AD   |
|        3 |  CE   |   DD    |  AE   |
|        4 |  CF   |   EE    |  AF   |

Put $C=0$, $A=e$, $\|e\|=1$, so $B\cdot e>3/2$. For each later row let $h_i$ be
twice the displacement from the favored participant to the judge. Then
$\|h_i\|<1$. In the examples on a line, take $e=1$, $B=2$ and all errors zero.

### Nine open questions

Complete the
[eight-decision example](simple_growth.md#improving-the-construction-with-simultaneous-decisions).
Then use rows 9 through 13 together.

| Decision | Judge | Favored | Other |
| -------: | :---: | :-----: | :---: |
|        5 |  CG   |   EH    |  AG   |
|        6 |  CH   |   FI    |  AH   |
|        7 |  CI   |   EJ    |  AI   |
|        8 |  CJ   |   GG    |  AJ   |
|        9 |  CM   |   KO    |  AM   |
|       10 |  AK   |   LI    |  CK   |
|       11 |  CH   |   LM    |  AH   |
|       12 |  CN   |   MI    |  AN   |
|       13 |  AO   |   NJ    |  CO   |
|       14 |  CO   |   PE    |  AO   |
|       15 |  AK   |   QP    |  CK   |
|       16 |  CQ   |   RO    |  AQ   |
|       17 |  CR   |   SN    |  AR   |
|       18 |  CT   |   SQ    |  AT   |
|       19 |  CU   |   TL    |  AU   |

Row 9 gives $M-O=K+h_9$. Rows 12 and 13 give the same displacement by going
through N. Equating the expressions gives

$$
K=-I-J+e-h_9-h_{12}-h_{13}.
$$

Now rows 10 through 13 locate L through O by substitution. On the line K through
O lie at $121,178,-218,-274,-339$. Rows 14 through 19 add one Entity each. The
full order is

$$
P,O,N,M,J,I,H,G,C,A,B,D,E,F,K,L,Q,R,S,T,U.
$$

The only open questions, with the judge in the middle, are

$$
CAB,\ CBD,\ ABD,\ CDE,\ ADE,\ CEF,\ AEF,\ CGJ,\ AGJ.
$$

### Seven open questions at fifteen and sixteen decisions

Keep the first four answers. Each column below continues them independently.
Each entry lists the judge, the favored participant and the other participant in
that order.

| Decision | Fifteen decisions | Sixteen decisions |
| -------: | :---------------: | :---------------: |
|        5 |     AH KG CH      |     AH LG CH      |
|        6 |     CJ GI AJ      |     CH IF AH      |
|        7 |     CI NO AI      |     CI JB AI      |
|        8 |     CO GF AO      |     CJ OP AJ      |
|        9 |     CM KL AM      |     CK GJ AK      |
|       10 |     AK PQ CK      |     CN LM AN      |
|       11 |     AP IM CP      |     AL QR CL      |
|       12 |     CL QE AL      |     CQ JN AQ      |
|       13 |     CN MF AN      |     CM RE AM      |
|       14 |     CQ JH AQ      |     CP GF AP      |
|       15 |     CH IF AH      |     CR KH AR      |
|       16 |         —         |     CO NF AO      |

Both examples leave exactly the same seven questions open.

$$
CAB,\ CBD,\ ABD,\ CDE,\ ADE,\ CEF,\ AEF.
$$

### Seven open questions from seventeen decisions onward

Keep the first four answers and use the following rows 5 through 17 together.

| Decision | Judge | Favored | Other |
| -------: | :---: | :-----: | :---: |
|        5 |  AI   |   MH    |  CI   |
|        6 |  CI   |   JF    |  AI   |
|        7 |  CJ   |   KB    |  AJ   |
|        8 |  CL   |   HK    |  AL   |
|        9 |  AG   |   IL    |  CG   |
|       10 |  CN   |   KG    |  AN   |
|       11 |  CO   |   MN    |  AO   |
|       12 |  CP   |   IO    |  AP   |
|       13 |  CK   |   PQ    |  AK   |
|       14 |  CR   |   KO    |  AR   |
|       15 |  AM   |   RS    |  CM   |
|       16 |  CN   |   SE    |  AN   |
|       17 |  CQ   |   HF    |  AQ   |
|       18 |  CQ   |   TR    |  AQ   |
|       19 |  AU   |   TG    |  CU   |
|       20 |  AV   |   US    |  CV   |

This time start with two unknown positions, H and M. Rows 5 through 15 give
$I,J,K,L,G,N,O,P,Q,R,S$ in that order. The last two conditions on the group are
$N-S=E+h_{16}$ and $Q-H=F+h_{17}$. After substitution the coefficients of H and
M in these two equations are

$$
\begin{pmatrix}
9&7\\
-5&-4
\end{pmatrix}.
$$

The determinant is $-1$, so these equations fix H and M for any given errors. On
the line $H=390$ and $M=-486$. Rows 18 through 20 each add one Entity. The full
order is

$$
R,P,M,O,K,J,I,C,A,B,D,E,F,S,N,G,L,H,Q,T,U,V.
$$

The only open questions are

$$
CAB,\ CBD,\ ABD,\ CDE,\ ADE,\ CEF,\ AEF.
$$

## Verification

For the two infinite sequences start with $x_0,x_1,x_2$ equal to the final three
labels of the displayed order in each example. For $i\ge2$, have $(C,x_{i+1})$
favor $(x_i,x_{i-2})$ over $(A,x_{i+1})$. This gives

$$
x_{i+1}=x_i+x_{i-2}+h,\qquad \|h\|<1.
$$

Run `python3 nine.py` to check the finite arithmetic with
[this script](nine.py). It uses the
[rational comparison test](simple_growth.md#how-to-certify-an-individual-answer)
through $x_{10}$ for both sequences and separately for the fifteen- and
sixteen-decision examples. In the seventeen-decision example the extra choice
$q=3/4$ selects weights for L versus M at J.

In each example two planar drawings reverse all the open answers. In units of
$1/9$, take $e=(9,0)$, $h_2=h_3=h_4=(-8,-4)$ and all later errors zero, with one
exception in the nine-question example. Take $B=(14,5)$ in the first drawing and
$B=(14,-30)$ in the second. In the nine-question example also take $h_8=(8,0)$
and $h_8=(0,8)$ respectively. The script verifies every supplied answer and all
the sign changes.

For the
[proof that the recurrence continues](simple_growth.md#why-no-further-judgments-are-lost),
let $Z$ be the leftmost point, $W=-Z$ and $t=\|W\|$. Use a ball of radius $5$
around $W$. Substitution gives the following bounds, where $d$ is a common
denominator for each example.

| Open | $Z$ |   $t$ | $d$ | Position $y$ | $da$ | Bound on $d\|y-aW\|$ |
| ---: | :-: | ----: | --: | :----------: | ---: | -------------------: |
|    9 |  P  | $>76$ |  43 |      S       |  134 |                  443 |
|    9 |  P  | $>76$ |  43 |      T       |  192 |                  660 |
|    9 |  P  | $>76$ |  43 |      U       |  214 |                  786 |
|    7 |  R  | $>99$ | 262 |      T       |  459 |                1,766 |
|    7 |  R  | $>99$ | 262 |      U       |  545 |                2,312 |
|    7 |  R  | $>99$ | 262 |      V       |  571 |                2,542 |

Thus $\|y-aW\|\le5a-1$ and $a\ge3/2$. The script checks $\|y+h+v\|>\|y+h-v\|$
for each of these positions, every successive displacement $v$ in the
corresponding order, and $\|h\|\le1$. Thus the same argument preserves the
order. For all three comparisons of sums of gaps the multiplier is at least
$3/2$. With $b(t)=\sqrt{t^2-5^2}-5>0.9t$, we have $(3/2)b(t)-4>t=\|Z\|$, enough
for all three comparisons.

Every finite prefix from row 13 or row 17 respectively can be continued with
arbitrarily small errors in fresh dimensions. This keeps the labels distinct, so
the proof covers every such prefix.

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
