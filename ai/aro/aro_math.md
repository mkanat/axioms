# The Mathematics of the Axiomatic Relational Observer

How can a language model use distance to represent a relationship that goes in
one direction? The distance from France to Paris is the same as the distance
from Paris to France. Yet "has capital" and "is the capital of" are different
relationships.

The Axiomatic Relational Observer (ARO) gives a pair of attention heads a shared
space and a learned displacement $r$. From a point $U_i$, one head looks for
points near $U_i+r$. The other looks near $U_i-r$. Learning one displacement
gives the model both directions of a relationship.

This is the central idea of **paired bipolar metric-gap attention**. We'll
derive it, work through a numerical example, and follow the information it
retrieves all the way to the next-token prediction.

## What a transformer computes

In a typical causal transformer, token position $i$ has a hidden state
$x_i \in \mathbb R^d$. Omitting normalization and position information for a
moment, one attention head computes a query, a key, and a value.

$$
q_i = W_Q x_i, \qquad k_i = W_K x_i, \qquad v_i = W_V x_i.
$$

The query at position $i$ scores the keys at positions $j \leq i$. The head
turns these scores into weights and returns a weighted average of values.

$$
\alpha_{ij} =
\frac{\exp(q_i^\top k_j / \sqrt{d_k})}
{\sum_{\ell \leq i}\exp(q_i^\top k_\ell / \sqrt{d_k})},
\qquad
y_i = \sum_{j \leq i} \alpha_{ij} v_j.
$$

Here $d_k$ is the width of a key. The core compatibility score is a learned
bilinear form,

$$
q_i^\top k_j = x_i^\top W_Q^\top W_K x_j.
$$

The two projection matrices can learn different roles for the two positions. ARO
retains separate queries and keys in one part of the model. To see what it adds,
we need to look at how it represents a token.

## Two representations of each token

At every layer, position $i$ carries both a geometric state and a scalar state.

$$
X_i \in \mathbb R^{C \times N}, \qquad s_i \in \mathbb R^{d_s}.
$$

Each row of $X_i$ is a point in the same $N$-dimensional Euclidean space. We
call each row a _channel_. At the input, the $C$ points for a token come from a
learned vocabulary table. By later layers they also depend on the context. The
entries of $s_i$ record features whose values are independent of how we orient,
locate, or scale that space.

These are the defaults in `AROLMConfig`. Individual checkpoints can use
different dimensions.

| Symbol | Meaning              | Default |
| ------ | -------------------- | ------: |
| $C$    | Geometric channels   |       6 |
| $N$    | Spatial dimensions   |     128 |
| $K$    | Reference frame axes |     128 |
| $d_s$  | Scalar features      |     768 |
| $H$    | Attention heads      |       4 |
| $L$    | Layers               |      14 |

Six points with 128 coordinates each occupy 768 numbers. The distinction between
six channels and 128 coordinates matters even though their product happens to
equal the scalar width.

For example, consider a geometric projection applied to displacements $X_c$ from
some origin.

$$
Y = W X_c, \qquad W \in \mathbb R^{C_{\mathrm{out}}\times C_{\mathrm{in}}}.
$$

The same matrix mixes the channels at every spatial coordinate. If one output
channel takes twice the first input vector minus the second, it does that in
every dimension. Rotating the vectors before mixing them gives the same answer
as rotating the result.

### Which transformations should leave the prediction alone?

Suppose we change the origin, orientation, and unit of length of the entire
vocabulary. We apply the same transformation to every point, written as a row
vector.

$$
T(X) = a X R^\top + \mathbf 1 b^\top.
$$

Here $a>0$, $R^\top R=I$, and $b \in \mathbb R^N$. The matrix $R$ can include a
reflection. These transformations form the Euclidean similarity group
$\operatorname{Sim}(N)$.

Let $F$ and $G$ be the geometric and scalar outputs of a layer, with the
vocabulary-derived frame and scale transformed along with the input. ARO aims to
satisfy both equations.

$$
F(T(X),s) = T(F(X,s)), \qquad G(T(X),s) = G(X,s).
$$

The first property is **equivariance**. The output points move along with the
input points. The second is **invariance**. The scalar features keep their
values. Ultimately the next-token probabilities should also stay the same. This
is a constraint on a common change of coordinates. Moving France while keeping
every other token fixed can certainly change the prediction.

## Paired bipolar attention

### Start with distance

Let $X_0$ denote the state at the start of the current document. One pair of
heads projects the points into a shared space.

$$
U_i = W_U(X_i-X_0).
$$

Subtracting the same origin cancels translations. The simplest comparison of
positions $i$ and $j$ in this space is

$$
\lVert U_j-U_i\rVert_F^2.
$$

The squared Frobenius norm sums the squared differences over every channel and
spatial coordinate. It gives the same result if we exchange $i$ and $j$.

### Give distance a direction

Suppose a pair of heads learns a displacement $r$ with the same shape as $U_i$.
For illustration, imagine it learns a space where

$$
U_{\mathrm{Paris}}-U_{\mathrm{France}}
\approx U_{\mathrm{Tokyo}}-U_{\mathrm{Japan}}
\approx U_{\mathrm{Rome}}-U_{\mathrm{Italy}}
\approx r.
$$

A head looking for a capital could start at a country's position, move by $r$,
and look for a token near the destination. Its twin could start at a capital and
move by $-r$. Other possible examples include parent and child, cause and
effect, or function and argument. Training determines what relationships the
heads actually use. No head is assigned any of these meanings in advance.

Write the squared distances to the two destinations as

$$
D_+^2(i,j) = \lVert U_j-U_i-r\rVert_F^2,
$$

$$
D_-^2(i,j) = \lVert U_j-U_i+r\rVert_F^2.
$$

Now exchange the two positions and reverse the displacement. The vector inside
the norm changes sign, so its length stays the same.

$$
D_+^2(i,j)
= \lVert -(U_j-U_i-r)\rVert_F^2
= D_-^2(j,i).
$$

This **reversal identity** is exact for the raw geometric distances. The two
distance matrices are transposes of one another. A pair of independently
parameterized transformer heads has no such requirement.

There are limits to what follows from this identity. For example, if the country
occurs before the capital, causal attention lets the capital look back at the
country. The country cannot look ahead at the capital. The model also adds
head-specific terms and normalizes each row separately. The final attention
matrices need not be transposes, and the identity alone gives no guarantee of
answering a factual question in reverse.

### Separate proximity from orientation

Let $\delta_{ij}=U_j-U_i$. Expanding the squares gives

$$
D_\pm^2(i,j)
= \lVert\delta_{ij}\rVert_F^2 + \lVert r\rVert_F^2
\mp 2\langle\delta_{ij},r\rangle_F.
$$

The inner product sums the products of corresponding entries. Taking the average
of the two squared distances removes the directional term,

$$
\frac{D_-^2+D_+^2}{2}
= \lVert U_j-U_i\rVert_F^2+\lVert r\rVert_F^2.
$$

Taking their difference isolates it,

$$
D_-^2-D_+^2=4\langle U_j-U_i,r\rangle_F.
$$

Two candidates equally far from the current point can be very different matches.
The component of their displacement along $r$ decides which head prefers which
candidate. A displacement perpendicular to $r$ gives the two heads equal
geometric distances.

This decomposition also saves work. A single matrix multiplication gives all the
pairwise inner products $\langle U_i,U_j\rangle_F$. Together with the squared
norms, these determine all the unshifted squared distances. The model computes
$\langle U_i,r\rangle_F$ once per position and takes differences to obtain the
directional term for both heads.

## The complete attention score

Each head combines three contributions. For a query at $i$, let $J_i$ contain
all positions through $i$ in the same document, including $i$. Write $t=|i-j|$.
Suppressing the head index, the combined squared distance is

$$
\begin{aligned}
\widehat D_{ij}^2
&= \frac{\lVert U_j-U_i\mp r\rVert_F^2}{\sigma_i^2} \\
&\quad + \frac{\gamma^2 t^2}{1+t/\tau} \\
&\quad + \frac{\lambda^2}{m}\lVert q_i-k_j\rVert^2.
\end{aligned}
$$

### The scale of the observed geometry

A distance of ten units might be large in one head and small in another. The
model measures distance relative to the spread of the points that the head has
seen so far.

Let $U$ and $U'$ be independent uniform draws from the projected positions in
$J_i$. Expanding their squared distance gives

$$
\mathbb E\lVert U-U'\rVert_F^2
=2\left(\mathbb E\lVert U\rVert_F^2
-\lVert\mathbb E U\rVert_F^2\right).
$$

The implementation uses this mean squared distance plus a small reference term,

$$
\sigma_i^2 =
\mathbb E\lVert U-U'\rVert_F^2 + 10^{-3}D_{\mathrm{ref}}^2.
$$

Here $D_{\mathrm{ref}}$ is the vocabulary RMS pairwise distance adjusted by
$\lVert W_U\rVert_F/\sqrt C$. It gives the head a scale even at the first
position, when the observed spread is zero.

A running mean of $U$ and a running mean of its squared norm suffice to compute
the scale for every prefix in linear time. The complete attention calculation
still compares quadratically many pairs of positions.

If we double all the coordinates, the displacement $r$ doubles with them. Both
the squared geometric distance and $\sigma_i^2$ grow by a factor of four,
leaving their ratio unchanged.

### Distance in the sequence

The second term accounts for position directly. Each head learns a scale
$\gamma$ and a crossover length $\tau$.

$$
D_{\mathrm{time}}^2 = \frac{\gamma^2 t^2}{1+t/\tau}.
$$

For $t\ll\tau$, the penalty is approximately $\gamma^2t^2$. For $t\gg\tau$, it
is approximately $\gamma^2\tau t$. The squared penalty therefore grows
quadratically nearby and approximately linearly far away. Heads can learn
different preferences for recency. This term plays the positional role that
rotary position embeddings play in many transformers.

### Compatibility in the scalar stream

Each head projects the RMS-normalized scalar features into its own queries and
keys of width $m$.

$$
q_i=W_Q\operatorname{RMSNorm}(s_i), \qquad
k_j=W_K\operatorname{RMSNorm}(s_j).
$$

The scalar contribution is $\lambda^2\lVert q_i-k_j\rVert^2/m$, where $\lambda$
is learned. Its expansion reveals a familiar term.

$$
\lVert q_i-k_j\rVert^2
=\lVert q_i\rVert^2+\lVert k_j\rVert^2-2q_i^\top k_j.
$$

For a fixed query the first term is constant. It cancels when we compute the
gaps below. The remaining terms favor a large query-key dot product and penalize
a large squared key norm. Separate query and key projections also allow
asymmetry independent of the bipolar geometry.

## From distances to attention weights

For each query, ARO finds the nearest allowed candidate and measures how much
farther away each candidate is in squared distance.

$$
\Delta_{ij}=\widehat D_{ij}^2-\min_{\ell\in J_i}\widehat D_{i\ell}^2.
$$

The nearest candidate has a gap of zero. ARO applies an **algebraic gap kernel**
and normalizes the weights over the allowed positions.

$$
w_{ij}=\left(1+\frac{\beta\Delta_{ij}}{p}\right)^{-p},
\qquad
\alpha_{ij}=\frac{w_{ij}}{\sum_{\ell\in J_i}w_{i\ell}}.
$$

The sharpness $\beta$ is positive and learned independently for each head. The
default attention exponent is $p=2^4=16$. Every nearest candidate gets an
unnormalized weight of one, even if several tie.

### A pair of heads on a number line

Put two earlier tokens A and B at $-1$ and $+1$ in a projected space, with the
current token at zero. Left and right describe positions in the learned space.
They tell us nothing about the order in which A and B appeared in the document.

To isolate the geometric effect, set the distance scale to one and omit the
scalar and time terms. Use $\beta=2$ and $p=16$ for both heads.

With $r=1$, the positive head looks at $+1$. Its squared distances to A, itself,
and B are $4,1,0$. The smallest is zero, so the gaps are also $4,1,0$. The
weights before normalization are

$$
\left((1+4/8)^{-16},\ (1+1/8)^{-16},\ 1\right).
$$

The negative head looks at $-1$ and gets the same weights in reverse order. Here
is what happens as we change the displacement.

| Shift $r$ | Head | A at $-1$ | Self at $0$ | B at $+1$ |
| --------: | ---- | --------: | ----------: | --------: |
|         0 | Both |    11.65% |      76.70% |    11.65% |
|       0.5 | $+r$ |     1.39% |      49.31% |    49.31% |
|       0.5 | $-r$ |    49.31% |      49.31% |     1.39% |
|         1 | $+r$ |     0.13% |      13.17% |    86.70% |
|         1 | $-r$ |    86.70% |      13.17% |     0.13% |

At $r=0.5$, the positive target lies halfway between the current token and B.
Their squared distances are both $0.25$. Subtracting that minimum gives gaps of
$2,0,0$ for A, self, and B. Changing the sign of $r$ swaps the two heads'
targets. The mirrored percentages here depend on the symmetric example and the
identical kernel settings.

### How the kernel relates to softmax

The limit

$$
\lim_{p\to\infty}\left(1+\frac{x}{p}\right)^{-p}=e^{-x}
$$

connects this kernel to softmax on negative squared distances. In that limit the
common minimum cancels in normalization. At finite $p$ the minimum matters, and
the kernel has a heavier tail. Here are unnormalized weights for $\beta=1$.

| Gap | Exponential | ARO with $p=16$ |
| --: | ----------: | --------------: |
|   0 |           1 |               1 |
|   1 |      0.3679 |          0.3791 |
|   2 |      0.1353 |          0.1519 |
|   4 |      0.0183 |          0.0281 |
|   8 |    0.000335 |        0.001522 |
|  16 | 0.000000113 |      0.00001526 |

Large gaps retain more weight relative to the nearest candidate. Choosing a
power of two also makes the computation simple. Start with the reciprocal
$z=(1+\beta\Delta/16)^{-1}$ and square it four times to get $z^{16}$. This
evaluates the kernel without an exponential.

## What moves after attention?

A head projects the anchored geometric state into values $V_j=W_V(X_j-X_0)$. Its
geometric output is a weighted displacement.

$$
y_i=\sum_{j\in J_i}\alpha_{ij}V_j-V_i
=\sum_{j\in J_i}\alpha_{ij}(V_j-V_i).
$$

The equality follows because the weights sum to one. Each token contributes a
vector from the current value to its own value. A head attending exclusively to
itself contributes zero movement.

Take the positive head with $r=1$ in our example. If the values equal the
positions on the number line, its output is approximately
$0.8670-0.0013=0.8657$. The other head contributes $-0.8657$. ARO keeps the two
outputs separate until it applies a learned channel projection.

$$
X_i' = X_i + a_{\mathrm{attn}} W_O
\operatorname{concat}_h(y_i^{(h)}).
$$

The learned projection and residual coefficient can turn these contributions
into movement toward or away from other points. In particular, the opposite
movements in our example cancel if the output projection gives them equal
coefficients.

The scalar stream uses the same attention weights to average scalar values. It
also receives two measurements per head,

$$
M_1=\sum_j\alpha_{ij}\widehat D_{ij},
\qquad
M_2=\sum_j\alpha_{ij}\widehat D_{ij}^2.
$$

The first is the mean distance. Together they determine the variance
$M_2-M_1^2$. Two sets of matches can return the same average scalar value and
still differ in how far away or how spread out their distances are. A learned
projection combines the values and these measurements in a scalar residual
update.

## A nonlinear operation on whole vectors

An ordinary feedforward block can apply an activation to each coordinate
independently, as in $W_2\operatorname{GELU}(W_1x)$. Why does the geometric
stream need a different operation?

Take a vector $x=(1,-1)$ and let $R$ rotate the plane counterclockwise by 90
degrees. Applying ReLU gives $(1,0)$. Rotating that result gives $(0,1)$. If we
rotate first, $Rx=(1,1)$, and ReLU leaves both entries positive.

$$
R\operatorname{ReLU}(x)=(0,1), \qquad
\operatorname{ReLU}(Rx)=(1,1).
$$

The answer depends on the orientation of the axes.

### Vector neurons

ARO centers the post-attention points on the mean of all channels and positions
in the current document prefix. Call this centroid $\mu_i$. Two channel matrices
produce pairs of vectors from the centered points.

$$
X_c=X_i'-\mathbf 1\mu_i^\top, \qquad
u=W_1 X_c, \qquad k=W_2 X_c.
$$

For each corresponding pair of rows of $u$ and $k$, the block computes an angle
measurement and a bounded length ratio.

$$
c=\frac{\langle u,k\rangle}{\lVert u\rVert\lVert k\rVert},
\qquad
\rho=\frac{\lVert u\rVert}{\lVert k\rVert},
\qquad
\bar\rho=\frac{\rho}{1+\rho/4}.
$$

The implementation guards divisions involving zero lengths. For positive
lengths, $\bar\rho$ stays below four even when $k$ is very short.

Define two algebraic activation functions.

$$
f(x)=\frac{x}{\sqrt{1+x^2}}, \qquad
g(x)=\frac{1+f(x)}{2}.
$$

The first takes values between $-1$ and $1$, the second between $0$ and $1$. The
block computes two scalar gates per vector pair. The offsets $\delta_1$ and
$\delta_2$ come from the normalized scalar state $s$.

$$
g_1=g(a_1c+b_1+\delta_1(s)), \qquad
g_2=f(a_2c+\delta_2(s)).
$$

The central nonlinear operation is

$$
z=g_1 u+g_2\bar\rho k.
$$

Each gate multiplies an entire vector. The block stacks the resulting rows and
mixes them back into the geometric state.

$$
X_i''=X_i'+a_{\mathrm{ffn}}W_3z.
$$

### Why the gates preserve geometry

Centering removes the common translation. Under a rotation or reflection and a
positive change of scale, the rows become $a u R^\top$ and $a k R^\top$. Their
cosine stays the same. Their lengths both acquire a factor of $a$, which cancels
in the ratio. The scalar state also stays the same, so neither gate changes.

$$
z'=g_1 a u R^\top+g_2\bar\rho a k R^\top
=a z R^\top.
$$

This gives a nonlinear update that follows the change of coordinates. The
residual connection carries the original translation through to the output
points.

Information also travels in the other direction. The scalar feedforward block
receives the cosines and measurements of the lengths of the $u$ vectors relative
to the mean length across channels. It combines them with the normalized scalar
state and applies a SwiGLU network with a rational approximation to the SiLU
gate. The scalar network can use ordinary feature projections because these
measurements already have the required invariance.

## Where the directions come from

One question remains about the very first equation. If we learned a fixed vector
$r$ in the coordinates of the machine, then rotating all the points while
keeping $r$ fixed would change which points each head finds.

ARO builds a reference frame from the vocabulary itself.

### Constructing the frame

Let $E\in\mathbb R^{V\times C\times N}$ be the vocabulary table, with $V$
tokens. Let $\mu_E$ be its mean over tokens, retaining one point per channel.
For each token, average its centered points over channels to obtain one row of
$\bar E\in\mathbb R^{V\times N}$.

The model constructs $K$ directions from fixed, reproducible contrasts of the
vocabulary. Each row of the contrast matrix $A$ sums to zero.

$$
A\in\mathbb R^{K\times V}, \qquad A\mathbf 1=0,
\qquad M=A\bar E.
$$

A QR decomposition of $M^\top$ with a consistent choice of signs gives
orthonormal rows $Q\in\mathbb R^{K\times N}$ satisfying $QQ^\top=I_K$. The
orthogonality requirement applies to the coordinate axes. Learned concepts can
have any angle relative to one another.

For a full-rank set of contrasts, rotating the vocabulary rotates the frame with
it. Centering removes translations, and orthonormalization removes the positive
scale factor.

$$
Q(T(E))=Q(E)R^\top.
$$

The model separately measures the RMS pairwise distance of the vocabulary and a
corresponding scale per coordinate.

$$
D_E^2=\frac{2}{V}\sum_v\lVert E_v-\mu_E\rVert_F^2,
\qquad \sigma_E=\frac{D_E}{\sqrt{2CN}}.
$$

### Using the frame for the role displacement

The model takes the first $C$ rows of the frame, repeating rows if needed, and
scales them by $D_E/\sqrt C$. Call the result $Q_{\mathrm{role}}$. Each head
pair learns a matrix of coefficients.

$$
r=W_{\mathrm{role}}Q_{\mathrm{role}}.
$$

Now a change of coordinates turns $r$ into $a r R^\top$. This is precisely how
the difference $U_j-U_i$ transforms. The two can be subtracted and measured in
the same units.

### Using the frame for the scalar input

The same frame supplies the initial scalar features.

$$
s_i^{(0)}=W_{\mathrm{init}}\operatorname{vec}
\left(\frac{(X_i^{(0)}-\mu_E)Q^\top}{\sigma_E}\right).
$$

Here $\operatorname{vec}$ flattens the $C\times K$ coordinates. To see why these
numbers are invariant, write $Y=X_i^{(0)}-\mu_E$. Under the transformation of
the whole vocabulary,

$$
\frac{(aYR^\top)(QR^\top)^\top}{a\sigma_E}
=\frac{Y R^\top R Q^\top}{\sigma_E}
=\frac{YQ^\top}{\sigma_E}.
$$

The choice of origin has already canceled in $Y$. The orientation and scale now
cancel as well. This is how the model obtains the invariant scalar state that
the attention and feedforward blocks rely on.

## Predicting the next token

A conventional language model usually maps its final hidden state to one logit
per vocabulary item and applies softmax. ARO predicts a collection of $C$ points
in the same space as the vocabulary embeddings.

Let $X_i$ and $s_i$ now denote the final states, let $\mu_i$ be the causal
centroid of the final points, and let $s_i'=\operatorname{RMSNorm}(s_i)$. The
scalar stream produces a gate for each channel and a matrix of coordinates in
the vocabulary frame.

$$
g_i=1+f(W_gs_i'), \qquad
B_i=\operatorname{reshape}_{C\times K}(W_s s_i').
$$

Here $f$ is the algebraic activation from the vector neuron. The predicted
points are

$$
\begin{aligned}
\widehat X_i
&= \mu_E \\
&\quad + W_{\mathrm{loc}}\operatorname{diag}(g_i)
(X_i-\mathbf 1\mu_i^\top) \\
&\quad + \sigma_E B_i Q.
\end{aligned}
$$

The vocabulary centroid provides an origin. The second term uses the local
geometry of the final context, with a scalar gate controlling how much each
channel contributes. The third term converts the scalar network's predicted
coordinates back into spatial displacements.

The model then measures the normalized squared distance to every vocabulary
entry, retaining all $C$ points.

$$
A_{iv}=\frac{\lVert\widehat X_i-E_v\rVert_F^2}{D_E^2},
\qquad
\Delta_{iv}=A_{iv}-\min_u A_{iu}.
$$

It applies the same family of gap kernels as in attention, with its own learned
sharpness $\eta$ and a default exponent of $p=128$.

$$
P(v\mid x_{\leq i})=
\frac{(1+\eta\Delta_{iv}/p)^{-p}}
{\sum_u(1+\eta\Delta_{iu}/p)^{-p}}.
$$

The nearest vocabulary entry has the highest probability, with equal
probabilities for ties. The input and output embeddings are tied. A token's
learned points serve both as its initial representation and as a possible
destination of the prediction.

For a fixed prediction, its own squared norm contributes the same amount to
every squared distance. The second version of the readout drops that common term
before computing gaps. This preserves the formula in exact arithmetic and avoids
losing small differences to rounding when the prediction is far from all the
vocabulary points.

The readout completes the argument for invariance. Under a common change of
coordinates, $\widehat X_i$ moves with the vocabulary. Both the squared distance
to $E_v$ and $D_E^2$ scale by $a^2$. Every normalized distance, gap, and
probability therefore stays the same.

## Following one token through the model

```text
                     Vocabulary embeddings
                       and reference frame
                                |
                +---------------+---------------+
                |                               |
          Geometric points                Scalar features
                |                               |
      +---------+-------------------------------+---------+
      |                                                   |
      |    Bipolar distances + time + scalar distances     |
      |                          |                        |
      |                 Algebraic gap weights             |
      |                          |                        |
      |             +------------+------------+           |
      |             |                         |           |
      |      Weighted movements        Weighted values    |
      |                               and distance data   |
      |             |                         |           |
      |       Vector neurons  <-------->  Scalar FFN      |
      |                                                   |
      +---------+-------------------------------+---------+
                |          Repeat L times       |
                +---------------+---------------+
                                |
                       Predicted points
                                |
                    Distances to vocabulary
                                |
                     Algebraic gap weights
                                |
                    Next-token probabilities
```

The model retains the broad structure of a causal transformer. It stacks
multihead attention and feedforward blocks with residual connections. Scalar
queries, keys, and values are still learned, and full attention still takes
quadratic work in sequence length.

| Operation       | Typical causal transformer    | ARO                                                                 |
| --------------- | ----------------------------- | ------------------------------------------------------------------- |
| Token state     | Hidden vector                 | Geometric points and invariant scalars                              |
| Attention score | Query-key dot product         | Sum of three squared-distance terms                                 |
| Direction       | Separate queries and keys     | Paired opposite displacements plus separate scalar queries and keys |
| Weighting       | Exponential softmax           | Inverse powers of shifted distance gaps                             |
| Position        | Often rotary embeddings       | Rational function of token separation                               |
| Aggregation     | Weighted values               | Geometric displacements, scalar values, and distance moments        |
| Nonlinearity    | Coordinate-wise activations   | Whole-vector gates and a scalar SwiGLU network                      |
| Frame           | Learned feature coordinates   | Orthonormal axes derived from vocabulary contrasts                  |
| Output          | Vocabulary logits and softmax | Predicted points and a vocabulary gap kernel                        |

Three operations tie the geometric part together. A head searches near a
displaced point. It passes along a weighted sum of movements. A vector neuron
uses angles, relative lengths, and scalar features to decide how to combine
whole vectors. Repeating these operations lets the context change the
configuration of points while preserving the model's behavior under a common
change of coordinates.

## What the mathematics guarantees

The reversal identity follows from the squared norm. The similarity symmetry
follows from the transformations of the frame, distances, displacements, gates,
and readout. These statements concern exact arithmetic with a nondegenerate
frame and well-defined scales. Floating-point rounding and guards for very small
denominators can introduce discrepancies.

The implementation's 15 tests in `tests/test_invariants.py` passed when this
walkthrough was prepared. They include comparisons of the expanded bipolar
distances with direct measurements, checks of the reversal identity, and tests
of layer equivariance and end-to-end invariance under changes of coordinates.
These checks exercise particular inputs and numerical tolerances.

Whether those constraints help a trained model generalize a relationship to new
examples, recall facts in reverse, or predict language more accurately is an
empirical question.

## Where to find the equations in the implementation

These paths refer to the ARO implementation in the separate AI codebase. The
most direct way to follow a forward pass is to start at
`AROLanguageModel._forward_points` and then read `AROLayer.forward`.

| Operation                           | Source under `src/aro/` | Function or class                                                        |
| ----------------------------------- | ----------------------- | ------------------------------------------------------------------------ |
| Configuration and scalar input      | `models/aro_lm.py`      | `AROLMConfig`, `encode_initial_scalars`                                  |
| Vocabulary frame                    | `geometry.py`           | `build_emergent_spatial_frame`, `frame_role_axes`                        |
| Role displacements and attention    | `layers.py`             | `MetricGapAttention.compute_role_shifts`, `MetricGapAttention.forward`   |
| Opposite-pole expansion             | `geometry.py`           | `bipolar_pair_dist_sq`                                                   |
| Causal centering and scale          | `kernels.py`            | `document_center`, `fused_causal_prefix_rms_scale`                       |
| Temporal penalty and weights        | `geometry.py`           | `time_ruler_dist_sq`, `alg_gap_weights`                                  |
| Vector neurons and scalar updates   | `layers.py`             | `GeometricEquivariantBlock`, `_ScalarFFNBranch`                          |
| Prediction and vocabulary distances | `models/aro_lm.py`      | `_SpatialFrameReadout`, `vocab_dist_sq_from_stats`, `forward_pure_probs` |
