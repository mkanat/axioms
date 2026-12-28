# Five exceptional planar patterns

This supplies the arithmetic step of the
[four-Entity classification](four_costs.md). The five Orderings below admit
planar drawings. **None admits a planar drawing whose squared lengths are
rational up to a common scale.**

Use the rank digits of $AB,AC,AD,BC,BD,CD$, with $0,1,2$ standing for positive
squared lengths $a<b<c$. Put

$$
F(p,q,r)=p(p-q)^2+qr^2-3pqr,\qquad
J(a,b,c)=a^2b+b^2c+ac^2-5abc.
$$

Direct substitution in the Gram matrix from the classification gives

| Digits | $-\det(2G)/2$ |
| ------ | ------------- |
| 001201 | $F(a,b,c)$    |
| 002212 | $F(c,a,b)$    |
| 011122 | $F(b,c,a)$    |
| 012221 | $F(c,b,a)$    |
| 002112 | $J(a,b,c)$    |

Neither polynomial has a real linear factor. A factor independent of the last
variable would have to divide every coefficient in that variable, which is
impossible. Substituting $r=up+vq$ into $F$ leaves the coefficient of $p^3$
equal to one. Substituting $c=ua+vb$ into $J$ gives coefficients $u^2$ and $v$
on $a^3$ and $b^3$, so both would have to vanish, leaving $a^2b$.

## Reduction to two rational equations

For $F=0$ put $u=q/p$, $v=r/p$. Then $(2v-3)^2=17-4(u+1/u)$. Putting $x=-4u$ and
$y=x(2v-3)$ gives the first equation in this table.

| Equation           | All possible rational $x$ |
| ------------------ | ------------------------- |
| $y^2=x(x+1)(x+16)$ | $-16,-4,-1,0,4$           |
| $y^2=x(x^2+22x-7)$ | $-7,0,1$                  |

The proof of the table follows below. Since $u>0$ and $u\ne1$, we must have
$u=4$ or $1/4$, both giving $v=3/2$. Thus only $p<r<q$ and $q<p<r$ are possible,
excluding all four rows involving $F$.

For $J=0$ put $u=b/a$, $v=c/b$, $w=a/c$. Then $u+v+w=5$ and $uvw=1$.
Substitution of $x=1-4/u$ and $y=4(v-w)/u$ gives the second equation. The table
forces $u=1/2$ or $4$. Since $u>1$, we would have $u=4$ and $v=w=1/2$,
contradicting $v>1$.

## Proof of the table

We give an elementary descent so the check does not require a database of
rational points. Write both equations as

$$
y^2=x(x^2+Ax+B),\qquad (A,B)=(17,16)\ \text{or}\ (22,-7).
$$

Call $x$ a solution if it has a rational $y$. Put $d=A^2-4B$. For $y\ne0$ define

$$
s=x+A+B/x,\qquad D(x)=\frac{(x^2-B)^2}{4y^2}
=\frac{s+d/s-2A}{4}.
$$

Then $D(x)$ is a solution. It is a square, and $D(x)^2+A D(x)+B=(s-d/s)^2/16$.
Also $D(B/x)=D(x)$.

### Large solutions grow under $D$

For a reduced fraction $x=m/n$, $n>0$, write $H=\max(|m|,n)$. Before
cancellation $D(x)$ has numerator $U^2$ and denominator $4mnT$ with

$$
U=m^2-Bn^2,\qquad T=m^2+Amn+Bn^2.
$$

The common divisor is at most $4(B^2d)^2\leq 4\cdot57600^2$. Indeed $U$ is
coprime to $n$, its common divisor with $m$ divides $B$, and its common divisor
with $T$ divides $Bd$. For the last claim, modulo that divisor we have
$Am+2Bn=0$ and $m^2=Bn^2$. Square the first relation and use the second.

The larger of $U^2$ and $|4mnT|$ is at least $H^4/4$. This is immediate when
$B=-7$ or $|U|\geq H^2/2$. In the remaining case $B=16$, $|m|=H$ and
$H/6<n<H/3$. Use $T=(m+n)(m+16n)$ in the denominator. Consequently

$$
H(D(x))\geq \frac{H^4}{16\cdot57600^2}>H\qquad(H>4000).
$$

For $H\leq4000$ the [integer check](four_costs.py) gives precisely the table
above. The denominator must be a square, because $y^2=mT/n^3$ in lowest terms.
So it suffices to try $n=v^2$ for $1\leq v\leq63$ and $-4000\leq m\leq4000$,
testing coprimality and whether $mT$ is a nonnegative square. Every listed
solution either has $y=0$ or maps to another listed solution under $D$.

### How the descent works

Suppose there is an unlisted solution $x$. We will find another rational
solution $z$ such that

$$
D^2(x)=D^3(z),
$$

where superscripts denote iteration. The right side cannot come from a listed
solution. Thus $H(D^2(z))<H(D^2(x))$ by the growth just proved. Choosing an
unlisted solution with smallest $H(D^2(x))$ gives a contradiction.

We use a simple observation about square factors. In $y^2=x(x^2+Ax+B)$, every
prime occurring to odd exponent in a nonzero $x$ must divide $B$. The
denominator is a square, and a prime dividing the numerator $m$ but not $B$
cannot divide $T$.

### First equation

Here $B=16$ and $d=225$. We may assume $x>0$. If $x<0$, replace it by
$-(x+16)/(x+1)$. An unlisted negative solution lies strictly between $-16$ and
$-1$. This replacement is positive and takes $s$ to $225/s$, still a square
since $s=(y/x)^2$. Hence it gives a solution and leaves $D(x)$ unchanged.

The positive $x$ is a square. The only alternative by the observation would be
$x=2r^2/t^2$ with $r,t$ coprime integers, requiring

$$
2r^4+17r^2t^2+8t^4
$$

to be a square. For odd $r$ this is 2, 3 or 6 modulo 8. For even $r$ it is 8 or
12 modulo 16. Neither is possible.

Now write $x=r^2/t^2$ in lowest terms. The numerators $r^2+t^2$ and $r^2+16t^2$
have a square product. Their common divisor divides 15 and is prime to 3, since
two coprime squares cannot sum to zero modulo 3. Thus $x+1,x+16$ are either both
squares or both five times squares.

In the first case set $h=x$. In the second case use the line through $(x,y)$ and
$(4,20)$ with slope $m=(y-20)/(x-4)$. The third intersection has first
coordinate $h=m^2-21-x$, as seen from

$$
w(w+1)(w+16)-(20+m(w-4))^2=(w-4)(w-x)(w-h).
$$

Substituting $w=0,-1,-16$ shows that $4xh$, $5(x+1)(h+1)$ and $20(x+16)(h+16)$
are squares. Hence $h,h+1,h+16$ are squares. The value $h=0$ would give $m=5$
and $x=4$, already excluded. Moreover $D(h)D(x)=16$. To check this, use
$x+h=m^2-21$ and $xh=4(m-5)^2$ to get

$$
(x^2-16)(h^2-16)=16(20+m(x-4))(20+m(h-4)).
$$

In either case $D^2(h)=D^2(x)$ because $D(16/u)=D(u)$.

Finally choose positive rational $e,f,g$ with $h=e^2$, $h+1=f^2$, $h+16=g^2$.
Put $z=(e+f)(e+g)$. Then $z+1=(e+f)(f+g)$ and $z+16=(e+g)(f+g)$. Their product
with $z$ is a square, and

$$
z^2-16=2e(e+f)(e+g)(f+g).
$$

So $D(z)=h$ and $D^3(z)=D^2(x)$, completing this descent.

### Second equation

Here $B=-7$ and $d=512$. We may replace $x$ by $B/x$ to make it positive,
preserving both $s$ and $D(x)$. Again $x$ is a square. The only alternative is
$x=7r^2/t^2$, requiring

$$
7r^4+22r^2t^2-t^4
$$

to be a square. If $r,t$ have opposite parity this is 7 modulo 8, and if both
are odd it is 12 modulo 16.

The two numbers $u=2x+A\pm2\sqrt{x^2+Ax+B}$ are rational because $x$ is a
square. They have positive sum and product $d=512$. Each satisfies

$$
(u-A)^2-4B=4xu,\qquad u(u^2-2Au+d)=4xu^2.
$$

Apply the square-factor observation to the second identity, whose right side is
a square. Each $u$ is a square or twice a square. Their product forces one to be
a square. Choose that one.

The equation $z^2+(A-u)z+B=0$ has a rational root because its discriminant is
$4xu$. This $z$ is a solution since $z(z^2+Az+B)=uz^2$. Using $s(z)=u$ gives
$D(z)=x$ for the positive $x$ chosen above, which has the same image under $D$
as the original one. Hence $D^3(z)=D^2(x)$ as required.
