# Five worst-case patterns for every GCD bisection price

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

Take the [five-helper bisection algorithm](bisection.md). For every run charge r
per read, f per imposed decision and c per creation. Hold these nonnegative
prices fixed as the cutoff N grows. **Five input families suffice to give the
exact leading term of the most expensive run for every choice of prices.**

For each row divide the price of one period by the logarithm to base two of its
growth factor. Take the **largest** result. The worst price through N equals
this coefficient times log₂ N plus a bounded error. Each period lists the number
of doublings in successive long phases.

| Repeated period | Price per period, excluding creation | Growth factor | Price ratio r/f where this row wins, approximately |
| --------------- | ------------------------------------ | ------------- | -------------------------------------------------- |
| 4               | 10r + 18f                            | λ₄            | 0 to 0.012652                                      |
| 3, 4            | 18r + 32f                            | ρ₃₄           | 0.012652 to 0.158529                               |
| 3               | 8r + 14f                             | λ₃            | 0.158529 to 6.536435                               |
| 2, 3            | 14r + 24f                            | ρ₂₃           | 6.536435 to 28.068180                              |
| 2               | 6r + 10f                             | λ₂            | 28.068180 and up                                   |

Put Aᵢ = 2ⁱ + 1. The growth factors are the larger roots of

    λᵢ² = Aᵢ λᵢ + 1
    ρᵢⱼ² + 1 = (Aᵢ Aⱼ + 2) ρᵢⱼ.

At each exact intersection both adjacent rows win. For f = 0 use the last row.
When both prices vanish only creations count. With **four helpers** the
coefficient is always (6r + 12f) / log₂ λ₂ by the joint witness in
[the separate cost bounds](growth.md). The maximum creation charge for
sufficiently large N is 4c or 5c. Creations affect the bounded term.

## 1. How to use the result

If a read costs ten times as much as an imposed decision, generate a difficult
input by starting at (1,1) and alternately taking the inverse steps with two and
three doublings. After two periods this gives (516,4229). The five-helper
procedure takes 29 reads, 48 decisions and five creations there. The leading
price over the family is about 29.528612 per doubling of N. The worst
four-helper rate at those prices is about 30.297264.

Run the commands in [the search directory](../search/README.md).

```sh
python3 rates.py --prices 10 1 --cycles 2 --boundaries
./build/reverse --run 516 4229
python3 choose.py 2^128 --reverse --prices 10 1 1
```

[The rate calculator](../search/rates.py) uses 60-digit decimal arithmetic for
estimates and prints all patterns within a relative 10⁻⁵⁰ of the largest
coefficient. The witness argument specifies a family attaining the leading rate.
For exact finite maxima use the [reverse calculation](reverse.md). At 2^128 the
five-helper procedure switches between its two maximal triples at r = 4f. The
asymptotic threshold nearest that ratio is about 6.536435.

A read premium can make a mixed pattern more expensive than any constant
pattern. Multiplying the single-phase growth factors would miss this. For
example, the growth factor for a pair of phases 2 and 3 is about 46.979, smaller
than λ₂λ₃, about 47.303. The same charges can recur more often before reaching
the cutoff.

### 1.1. How much is the fifth helper worth?

Let B₄ and B₅ be the two coefficients just calculated with prices r and f. At a
given N, the extra creation has a break-even price of

    (B₄ − B₅) log₂ N + O(1).

Indeed each witnessing family uses the full stock from the second phase on. Thus
even if c varies with N the maximum at stock j lies within a bounded error of Bⱼ
log₂ N + jc, with the error independent of c. For example at r = 10 and f = 1
the difference in coefficients is about 0.768652. If c grows at half a unit per
doubling of N, five helpers eventually win. At one unit per doubling, four
eventually win. At the boundary the leading term alone cannot decide.

For an exact finite comparison, the two procedures ask the same questions on the
same input. When the four-helper procedure recreates a midpoint, the five-helper
one retains it. Any run of maximum price that uses fewer than the stock limit
must also be considered. The [finite calculator](../search/choose.py) uses the
actual cost triples, including creations, for this reason.

## 2. Five families give lower bounds

Use the [inverse construction](growth.md) on positive coprime sorted arms,
starting at (1,1). Write t for the total and x for the shorter arm. The long
inverse with Aᵢ = a sends (t,x) to (at+x,t). Call this map Mₐ. Each step charges
2i+2 reads and 4i+2 decisions with five helpers, apart from the one initial read
for the run. A single repeating step has growth factor λᵢ.

For a pair of steps let a = Aᵢ and b = Aⱼ. Take the positive solution u of
au(b+u) = b. Then

    U(t,x) = t + ux
    U(Mᵦ Mₐ(t,x)) = [1 + a(b+u)] U(t,x).

The bracket exceeds one and satisfies the displayed equation for ρᵢⱼ. Since U is
between t and (1+u/2)t, the largest number of periods fitting N is log₂ N / log₂
ρᵢⱼ up to a bounded error. This proves the alternating rows. Reversing the order
exchanges the two phases and gives the same growth factor.

## 3. Four inequalities cover every history

We need to exclude a more expensive mixture, including near steps or much larger
scales. Use the minimal reverse chains of [the growth proof](growth.md). Write R
and F here for the five-helper phase budgets, omitting the initial read. Define
m = 2R − F. Each long phase contributes two to m and each near phase contributes
zero.

Choose adjacent indices i and j from (2,3), (3,2), (3,4), (4,3). Set

    n = min(i,j)              a = Aᵢ, b = Aⱼ
    g = λᵢ                    h = ρᵢⱼ / g
    L = the factor at n       Lq = the factor at n+1

where the factor at i is g and the factor at j is h. In each case q > 1. The
inequality we prove is

    Lᵐ qᴿ (0.98)² ≤ (1.1 N)² q^((n+1)m).

Taking base-two logarithms gives a joint upper bound

    [2 log₂ L − (2n+1) log₂ q] R + [(n+1) log₂ q − log₂ L] F
      ≤ 2 log₂ N + 2 log₂(1.1 / 0.98).

Both bracketed prices are positive since q^(2n+1) < L² and L < q^(n+1). A single
phase at i contributes exactly twice log₂ g to the left. A pair at i and j
contributes twice log₂(gh). Hence the pure and alternating families both attain
this bound to leading order. These are precisely the prices at the intersection
of the two rows.

Now include the two endpoint bounds for reads alone and decisions alone from
[the growth proof](growth.md). Between any consecutive price directions, write
the desired prices as a nonnegative linear combination of those two directions.
The same row attains both bounding coefficients, so adding the inequalities
gives a sharp bound throughout that interval. This proves the maximum formula.
No assumption that the worst input is periodic was needed.

## 4. Proof of the multiplicative inequality

With u from §2 define

    V(t,x) = gu t + (g − agu)x
    P(t,x) = min(U(t,x), V(t,x)).

For 0 ≤ 2x ≤ t the two active scales satisfy

    P(Mₐ(t,x)) ≥ g P(t,x)
    P(Mᵦ(t,x)) ≥ h P(t,x).

Indeed V after Mₐ equals gU, and g times U after Mₐ equals (g²−1)U + V. Also U
after Mᵦ equals hV. At that new point V exceeds or equals U since the difference
is (gu−1)((b−g)t+x), whose two factors have the same sign.

Here are the details for extending those two estimates to every scale. Take d =
0.90 for n = 2 and d = 0.94 for n = 3. The constants satisfy

    0.98t ≤ P ≤ 1.1t
    dP ≤ min(t,gu t) ≤ max(t,gu t) ≤ 1.02P
    q ≤ (1.5d)²
    Lq(q−1) ≤ d · 2^(n+1).

A near step takes (t,x) to (2t−x,t−x), increasing P by a factor of at least
1.5d. For a long step of index k the required factor is L q^(k−n). Increasing
the first coordinate of the result by e times the old total increases the two
linear expressions by et and egu t. Thus above n+1 each successive increment in
the available growth factor is at least d · 2ᵏ, starting at k = n+1. The
required increment starts at Lq(q−1) and increases by a factor q ≤ 2. Below n we
need only check

    L − 1.02(2ⁿ−2ᵏ) ≥ L q^(k−n)    for 1 ≤ k < n.

These are finite algebraic checks. Multiplying the squared factors and using the
bounds on P gives §3, since a near step contributes one read and a long step
contributes 2k+2.

## 5. Verification and limits

[Prices.lean](../search/Prices.lean) proves the four sets of constant
inequalities using rational enclosures, both active steps, the extension to
arbitrary indices, the product along every chain and the repeating pairs of
coprime integer runs. [Growth.lean](../search/Growth.lean) supplies the
reduction from arithmetic executions. The logarithm and interpolation argument
is in §3. The [tests](../search/check-reverse.sh) check the five price regimes
and compare 20 alternating and 30 constant-pattern runs to the formulas. Run
them with `make check check-lean`.

The result describes the maximum of each nonnegative weighted sum for these
procedures. It gives no minimum over other GCD procedures. For measurements of
machines that have native integer operations see the
[paired timing experiment](native.md#4-do-the-expensive-geometric-inputs-also-take-longer-on-a-processor).
