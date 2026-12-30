# Recovering two functions selected by hidden groups

We learned the group assignment and the parameters of both functions from the
ranks alone. Each of the three interaction lists took **872 bytes**, including
all switches, compared with 147,274 bytes packed. All 294,528 ranks came back
exactly.

This follow-up used the generating family after the [blind test](../). The
search knew the form of the two functions, the range of their arguments and the
rule for choosing between them. It received no group labels, numbers or
generation seeds.

## The rule

Each Entity has a group bit and two numbers $x$ and $y$ from 0 through 15. Let
$v(i,j)$ be the rank minus one.

- In the same group, $v(i,j)$ is the remainder of $x_i+x_j$ divided by 16.
- In opposite groups, $v(i,j)=|y_i-y_j|$.

## Finding the groups

Write one row per Entity. Replace every entry by its parity, 0 for even and 1
for odd. Fill self positions with zero, as adding an Entity's number to itself
always gives an even result. If the first bit in a row is 1, flip **every** bit
in that row.

Why can there be at most four different rows? For a fixed group, start from the
parities of the $x$ values within the group and the $y$ values outside. For
Entity $i$, flip the within-group positions if $x_i$ is odd. Flip the outside
positions if $y_i$ is odd. This works because addition and subtraction give the
same parity, and taking the remainder modulo 16 preserves parity.

If $x_i$ and $y_i$ have the same parity we flip either everything or nothing.
Both choices give the same row after fixing the first bit. If the parities
differ, flipping either set of positions also gives the same row after fixing
the first bit. That gives two possible rows per group.

When there are exactly four patterns, each group contributes two and neither can
share a pattern with the other. Only three partitions remain. Pick a pattern and
try each of the three others as its partner.

## Finding the parameters

For each candidate partition, use three distinct Entities $a,b,c$ in the same
group. Then

$$
2x_a = v(a,b)+v(a,c)-v(b,c) \pmod{16}.
$$

An odd remainder rules out the partition. Otherwise take half the remainder for
$x_a$ and recover each other $x_i$ in that group by subtracting $x_a$ from
$v(a,i)$ modulo 16. Choosing the other solution for $x_a$ adds 8 to every number
in that group modulo 16, leaving every sum unchanged. Repeat with the other
group and check all within-group ranks.

Find two Entities $p,q$ from opposite groups with $v(p,q)=15$. They must have
numbers 0 and 15 in some order. Choose $y_p=0$ and $y_q=15$. Every Entity in
$q$'s group has $y_i=v(p,i)$, and every Entity in $p$'s group has
$y_i=15-v(i,q)$. The other choice reflects the entire scale and gives the same
distances. Check all remaining ranks.

The [program](recover.cpp) tries all three partitions and accepts only results
that decode to the original file byte for byte. Each trial takes work
proportional to the number of pairs. This implementation keeps the square table
in memory. An individual lookup needs just the two group bits and the
appropriate two numbers.

## Measurements and limits

| Test                                     | Files | Valid partitions per file | Bytes per file |
| ---------------------------------------- | ----: | ------------------------: | -------------: |
| Interaction inputs u103, u110, u117      |     3 |                         1 |            872 |
| Fresh seeds 34001 through 34100          |   100 |                         1 |            872 |
| Change one entry by flipping its low bit |     1 |                         0 |        147,274 |
| Restrict $y$ to 0 through 14             |     1 |                         0 |        147,274 |
| Set $y=x$ everywhere                     |     1 |                         0 |        147,274 |

The [measurements](results.csv) include a four-byte format tag and four-byte
Entity count, 96 bytes of group bits and 768 bytes for the two four-bit numbers
per Entity. A bit per pair for the switch alone would take 36,816 bytes. The
decoder is shared across inputs.

The last three tests modify the first fresh example separately. The program
requires four normalized patterns, at least three Entities in each group and an
opposite-group pair at distance 15. The altered example produced more than four
patterns. The other two controls are valid members of the family that the
procedure misses. Failure leaves the original file intact.

## Worst-case cost for this family

At 768 Entities the **864 bytes of parameters** are optimal in the worst case
for a whole-byte description given the family and Entity count. This bound
excludes the eight-byte header.

There are $2^{9n}$ assignments of the nine bits per Entity. Consider the
assignments in which each group has both endpoints of the $y$ scale, and at each
endpoint there are Entities of both $x$ parities. Each of these eight
requirements fails on a fraction $(63/64)^n$ of assignments. So at least a
fraction $1-8(63/64)^n$ meet all eight. At $n=768$ this exceeds 0.99995.

Every such assignment has four normalized patterns. Within a group both parity
cases occur. For two Entities in different groups, compare their rows on the
columns belonging to the first group. The two rows cannot be equal or
complements, because those columns include Entities with the same $y$ and
opposite $x$ parities. Thus the patterns of the two groups are disjoint.

At most 48 of these assignments can produce any one table. There are at most
three partitions, two names for the first group, two choices for the initial $x$
in each group and two orientations of the $y$ scale. The recovery steps fix
everything else. So there are more than $2^{9n-6}$ distinct tables. Even
counting the empty string, there are fewer than $2^{9n-6}$ byte strings of
length at most 863. Some table therefore needs at least 864 bytes. Storing the
nine bits per Entity always suffices when given an assignment.

## Reproduction

Prepare the [blind files](../) first. From the repository root with Bash and GCC
16.2, run

```sh
d=ai/inference/experiments/functional/multiple/interaction
out=$(mktemp -d)
g++ -Wall -Wextra -O3 -std=c++20 "$d/recover.cpp" -o "$out/recover"
prlimit --as=268435456 -- "$out/recover" tmp/fc-multi/blind/{u103,u110,u117}.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```

The program generates fresh cases and controls even if no file paths are
supplied. Each fit sees only an encoded rank list.
