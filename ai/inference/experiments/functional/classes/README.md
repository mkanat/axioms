# Recovering arithmetic rules on hidden classes

The [permuted polynomial test](../panel/) has 6,119 Entities in random order. A
hidden formula supplied their ranks. The generator then changed 28,574 ranks to
accommodate the original word decisions.

From the edited list alone, the [search](classes.cpp) assigned a number from 0
through 31 to each Entity. Call the two numbers for a pair $a$ and $b$. Set
$u=a(a-1)/2$ and $v=b(b-1)/2$. The fitted rank was

$$
1+\left[\big(10+2(a+b)+6(u+v)+13(av+bu)+13uv\big)\bmod 16\right],
$$

where we take the remainder before adding one. **The formula reproduced every
one of the 18,718,021 ranks before the edits.** It has different coefficients
from the original because the search assigned different numbers. The model takes
3,841 bytes including the labels. Restoring the edits costs another 35,563
bytes.

We knew the generators and designed the polynomial search after seeing the
32-class result. The program receives no class assignments, coefficients, word
decisions or unedited ranks. A separate [check](check.py) regenerates the
unedited input and compares every predicted entry before applying corrections.
The same test succeeded on the ordinary quartic and addition inputs. It says how
well we can recover these particular planted rules. Neither search found an
arithmetic rule on the [graph and word-vector lists](../).

## Computing the minimum number of classes

Suppose a function assigns one class $c(i)$ to each Entity and returns
$T(c(i),c(j))$ for a pair. The table $T$ may specify any rank for each pair of
classes, including a class with itself. For now allow no exceptions.

Two Entities can share a class exactly when they give identical ranks with every
third Entity. To see this, exchanging the two Entities then leaves every entry
unchanged. If we can exchange A with B and B with C, we can exchange A with C by
performing the first exchange, the second and the first again. Thus the
exchangeable Entities form classes. Exchanges within those classes can take any
pair to any other pair of the same classes, so the table is well-defined.
Different classes cannot be merged.

The program compares weighted row sums after excluding the two relevant
positions. If the sums match it checks all remaining positions individually. The
resulting minimum class counts for the graph and vector lists are **5,419 and
6,118**. For the edited permuted polynomial we need 6,065. Even very few edits
per row can break almost all of the equalities. This bound concerns the number
of distinct labels in this particular model. It gives no lower bound on the size
of an arbitrary formula.

## Finding classes with exceptions

[Navlakha, Rastogi and Shrivastava](https://navlakhalab.net/pubs/sigmod2008.pdf)
represent a graph by groups of vertices, relations between the groups and edge
corrections. Here every pair has one of sixteen ranks. We fit a symmetric table
of the most frequent ranks between groups and search for arithmetic rules on
that table.

1. Describe each Entity by 128 ranks against the same evenly spaced list of
   Entities. Use rank 1 in a self position. Count the disagreements between two
   descriptions to measure their difference.
2. For up to 16 classes, start with the first Entity. Choose each subsequent
   center as the Entity farthest from its nearest center. For more classes
   sample centers with probability proportional to the square of that distance,
   starting with a uniform draw.
3. Assign each Entity to its nearest center. Replace each center by the most
   frequent value in each column of its class and assign the Entities again.
   Stop when assignments stabilize or after five updates.
4. For each pair of classes, take the most frequent rank among all the
   corresponding pairs of distinct Entities. Try the following searches on the
   resulting table. Keep all the original exceptions.

## Recovering the polynomial

Work with the rank minus one. For 16 and 32 classes we try

$$
P(a,b)=A+B(a+b)+C(u+v)+Dab+E(av+bu)+Fuv\pmod{16}.
$$

1. Pick three distinct classes to serve as 0, 1 and 2. Read the six entries for
   these classes including their within-class entries.
2. Determine the six coefficients by taking differences. For example,
   $A=P(0,0)$, $B=P(0,1)-A$ and $C=P(0,2)-A-2B$. Substitution in the remaining
   three entries gives $D$, $E$ and $F$ in that order.
3. For each possible number $x$, calculate the triple of outputs against 0, 1
   and 2. Match the classes to these triples. Require a unique number for each
   class and check the entire table.
4. If this fails, try the next ordered triple of classes.

With 32 classes there are only $32\cdot31\cdot30=29,760$ triples to try. Three
outputs determine a row of this polynomial because its degree in the second
number is at most two. Two identical triples therefore give identical rows. The
procedure rejects ambiguous labelings. It also fails if even one table entry
disagrees with the candidate rule.

## Recovering addition with unknown output symbols

The second search tries 16 classes with a permutation of the sixteen possible
outputs. We try five ways of splitting four bits into digits. Their respective
moduli are $(16)$, $(8,2)$, $(4,4)$, $(4,2,2)$ and $(2,2,2,2)$. Add each digit
separately with its own modulus. For example, the last rule takes the exclusive
OR of the labels.

Choose the first class as zero. Its row has to assign a distinct symbol to each
class, so it gives a way to translate symbols back to classes. Each table entry
now says which class is the sum of two given classes. Try each possible class as
the unit for the first digit and repeatedly add it. If the sums repeat before
covering that digit, discard this choice. For each additional digit, try
extending the labels the same way. Require each new label to be distinct. Check
every entry before accepting a rule. Choosing a different origin translates the
sums by a constant, which the output permutation absorbs.

We tested all five operations on separate sets of 2,048 Entities with shuffled
labels and shuffled output symbols. In a second trial for each, independently
replace roughly 10% of ranks by a different rank. In all ten cases the recovered
rule reproduced the entire clean list. Each clean model used 1,045 bytes. The
noisy versions took 375,754 to 376,855 bytes including corrections. On the
addition input from the panel both searches found exact descriptions of the
clean ranks. The polynomial saved five bytes over the addition rule.

## Measurements

Sizes are in bytes. The baseline uses a single class with the same correction
options. The other columns show the smallest complete representation in this
search. [All trials](results.csv) include the number of errors for each fitted
model. Each packed input takes 9,359,021 bytes.

| Input            | One class | Best model             | Model bytes | Corrections |     Total |
| ---------------- | --------: | ---------------------- | ----------: | ----------: | --------: |
| Graph            | 3,578,747 | 4 classes              |       1,548 |   2,967,551 | 2,969,099 |
| Word vectors     | 8,521,556 | 128 classes            |       9,496 |   7,962,752 | 7,972,248 |
| Addition         |   175,603 | Polynomial, 16 classes |       3,076 |      35,434 |    38,510 |
| Quartic          |   102,456 | Polynomial, 32 classes |          36 |      35,675 |    35,711 |
| Permuted quartic |   467,127 | Polynomial, 32 classes |       3,841 |      35,563 |    39,404 |
| Hierarchy        |   442,089 | 256 classes            |      22,580 |     121,568 |   144,148 |

For the permuted quartic the unrestricted 32-class table already took only
39,665 bytes. Identifying the polynomial saved another 261 bytes. The large
saving came from finding the classes. On the ordinary quartic the labels repeat
every 32 Entities so the model can store just one period.

The format stores the ten-byte input header, two bytes for the class count, one
byte for the rule and flags, fixed-width class labels and four-bit table entries
or coefficients. A flag permits storing only the first $k$ labels for $k$
classes if they repeat exactly. The ordinary correction stream contains
differences modulo 16, one byte per pair. Below 1% errors we also try three
bytes for the count, the true ranks at all errors, then the numbers of correct
predictions before each error in base 128 with continuation bits. Compress
either with Zstandard level 3 and keep the shorter one. Omit the stream when
there are no errors. The decoder checks every result from the serialized bytes.
The counts exclude the shared code. Corrections require sequential decoding.

## Reproduction

Prepare the [two word lists](../) and [panel inputs](../panel/) first. Run from
the repository root with GCC 16.2, libzstd 1.6.0 and NumPy 2.5.5.

```sh
d=ai/inference/experiments/functional/classes
out=$(mktemp -d)
g++ -O3 -march=native -std=c++23 -Wall -Wextra "$d/classes.cpp" -lzstd -o "$out/run"
SAVE_MODELS="$out" "$out/run" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin \
    tmp/fc-panel/addition.bin tmp/fc-panel/permuted.bin tmp/fc-panel/hierarchy.bin \
    tmp/fc-panel/quartic.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
.venv/bin/python "$d/check.py" "$out"
```

For a single file in the same 6,119-Entity format, run
`"$out/run" --single path/to/ranks.bin`.
