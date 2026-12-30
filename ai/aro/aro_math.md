# The Mathematics of the Axiomatic Relational Observer

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

December 2026

## Foreword: A Note From Max

The model described in this paper is a proof-of-concept of a non-Transformer
model that uses only geometric operations. The model itself was vibe coded
(though over the course of several weeks, with a fair bit of human interaction
from me) and so it has a ton of rough edges and likely nonsensical internals
that could probably be polished off were some human to care enough about it. For
me, it has done what it needed to (shown that a pure-geometric, symmetric model
can get the same order of magnitude of capability as a Transformer) and I am
moving on to more fundamental research now that I know that this is generally
possible.

## The Axiomatic Relational Observer

The model in
[https://github.com/mkanat/geometric-llm-poc/](https://github.com/mkanat/geometric-llm-poc/)
is called the **Axiomatic Relational Observer (ARO)**. Its central idea is that
language can be modeled as relationships between points in a learned Euclidean
space, with the neural network explicitly operating on the geometry of those
relationships.

The most interesting part is that the architecture imposes mathematical
constraints on how those points can interact, move, and retrieve information
from one another.

If I had to identify the single core construct that distinguishes ARO from a
conventional transformer, it would be **paired bipolar metric-gap attention**,
coupled with a geometrically equivariant feedforward network.

Let's build up the mathematics from first principles.

## 1. What a transformer does

In a conventional transformer, each token has a hidden state

$$
x_i \in \mathbb R^d
$$

To determine what information token $i$ should retrieve from token $j$, we
compute

$$
q_i = W_Qx_i
$$

$$
k_j = W_Kx_j
$$

$$
v_j = W_Vx_j
$$

Then the attention weight is

$$
\alpha_{ij} = \operatorname{softmax}_j
\left(
\frac{q_i^\top k_j}{\sqrt{d_k}}
\right)
$$

And the resulting information is

$$
y_i = \sum_j \alpha_{ij}v_j
$$

The fundamental operation here is a **learned compatibility score** between two
tokens.

Ignoring normalization and positional encoding, that compatibility score is a
bilinear form:

$$
q_i^\top k_j = x_i^\top W_Q^\top W_Kx_j
$$

The model has considerable freedom to learn what compatibility means.

ARO takes a different starting point.

## 2. ARO represents tokens as collections of points

In ARO, each token has two simultaneous representations:

$$
\boxed{
X_i \in \mathbb R^{C\times N}
\qquad
s_i \in \mathbb R^{d_s}
}
$$

The first is its geometric state. The second is its scalar state.

In the default configuration of `aro_lm.py`:

| Parameter | Meaning                    | Default |
| --------- | -------------------------- | ------: |
| $C$       | Geometric channels         |       6 |
| $N$       | Spatial dimensions         |     128 |
| $K$       | Reference frame dimensions |     128 |
| $d_s$     | Scalar dimensions          |     768 |
| $H$       | Attention heads            |       4 |
| $L$       | Layers                     |      14 |

So a token is represented geometrically by six points, each living in a
128-dimensional Euclidean space.

$$
X_i =
\begin{bmatrix}
x_{i,1}\\
x_{i,2}\\
\vdots\\
x_{i,6}
\end{bmatrix}
$$

Each row is a 128-dimensional point.

Although you could flatten this into a 768-dimensional vector, the architecture
treats the channel and spatial dimensions very differently.

For example, a geometric linear projection is

$$
Y_i = WX_i
$$

where

$$
W\in\mathbb R^{C_{\text{out}}\times C_{\text{in}}}
$$

The matrix mixes **channels**, while treating every spatial coordinate
identically.

This distinction turns out to be essential.

### The governing mathematical constraint

Suppose you take the entire geometric representation of the vocabulary and apply
an arbitrary transformation

$$
T(X)=aXR^\top+b
$$

where:

- $a>0$ is a scaling factor.
- $R$ is any orthogonal matrix, including rotations and reflections.
- $b$ is a translation applied to every point.

ARO is designed so that a geometric layer satisfies

$$
\boxed{F(T(X),s)=T(F(X,s))}
$$

And its scalar processing satisfies

$$
\boxed{G(T(X),s)=G(X,s)}
$$

These are called **equivariance** and **invariance**, respectively.

Together they implement the Euclidean similarity group

$$
\operatorname{Sim}(N) = \mathbb R^N\rtimes
(\mathbb R_{>0}\times O(N))
$$

In practical terms, if you rotate the entire learned universe of concepts, move
its origin, or change its unit of measurement, the model should produce exactly
the same token probabilities in exact arithmetic.

The model can use relationships between points, but the arbitrary coordinate
system in which those points are expressed cannot affect its predictions.

This requirement drives almost every unusual architectural decision in ARO.

## 3. The core construct — bipolar metric attention

This is the part I would spend the most time understanding.

The implementation is in `MetricGapAttention`.

### 3.1 Start with ordinary geometric distance

Imagine that each token is projected into a geometric space shared by an
attention head pair.

$$
U_i = W_U(X_i-X_0)
$$

Here $X_0$ is the beginning of the current document, used as a local origin.

The simplest way to measure how closely two tokens are related would be their
squared Euclidean distance:

$$
D_{ij}^2=\|U_j-U_i\|_F^2
$$

The Frobenius norm just means summing squared differences over all the channels
and spatial coordinates.

This gives us a straightforward similarity mechanism. Nearby points receive more
attention.

But there's an immediate problem.

Euclidean distance is symmetric.

$$
D_{ij}=D_{ji}
$$

Language contains many asymmetric relationships.

For example:

- Parent and child.
- Cause and effect.
- Subject and object.
- Country and capital.
- Function and argument.

How do you represent directed relationships using symmetric Euclidean geometry?

### 3.2 Introduce a learned displacement

ARO introduces a learned role displacement $r$.

Instead of measuring the distance from $U_i$ directly, it measures the distance
from a point displaced from $U_i$.

$$
\boxed{
D_+^2(i,j)=
\|U_j-(U_i+r)\|_F^2
}
$$

This changes the question the attention mechanism is asking.

Ordinary distance attention asks:

> Which token is closest to me?

ARO's geometric attention asks:

> Which token is closest to where I would expect a particular relationship to
> take me?

For a simple hypothetical example, imagine that the following relationships
emerge during training:

$$
\text{Paris}-\text{France}\approx r
$$

$$
\text{Tokyo}-\text{Japan}\approx r
$$

$$
\text{Rome}-\text{Italy}\approx r
$$

A head could retrieve a capital by looking near the country representation
displaced by $r$.

The actual model learns these displacements in contextual, projected spaces.
There is no predefined assignment of a head to a semantic relationship.

### 3.3 Give every displacement an opposite

Here is the particularly interesting construction.

ARO creates two attention heads that share the same geometric projection, with
opposite displacements.

$$
\boxed{
\begin{aligned}
D_+^2(i,j)&=\|U_j-U_i-r\|_F^2\\
D_-^2(i,j)&=\|U_j-U_i+r\|_F^2
\end{aligned}
}
$$

One head looks along $+r$.

Its twin looks along $-r$.

The following is a simplified one-dimensional example. The current token is at
zero, with two earlier tokens at $-1$ and $+1$. Move the role displacement
through zero to see how the two heads exchange their preferences. This isolates
the geometric component using the model's attention kernel with $\beta=2$.

|  $r$ | Head | A at $-1$ | Self at $0$ | B at $+1$ |
| ---: | ---- | --------: | ----------: | --------: |
|   -1 | $+r$ |     86.7% |       13.2% |      0.1% |
|   -1 | $-r$ |      0.1% |       13.2% |     86.7% |
| -0.5 | $+r$ |     49.3% |       49.3% |      1.4% |
| -0.5 | $-r$ |      1.4% |       49.3% |     49.3% |
|    0 | $+r$ |     11.7% |       76.7% |     11.7% |
|    0 | $-r$ |     11.7% |       76.7% |     11.7% |
|  0.5 | $+r$ |      1.4% |       49.3% |     49.3% |
|  0.5 | $-r$ |     49.3% |       49.3% |      1.4% |
|    1 | $+r$ |      0.1% |       13.2% |     86.7% |
|    1 | $-r$ |     86.7% |       13.2% |      0.1% |

The important mathematical consequence is an exact reversal identity:

$$
\boxed{
D_+^2(i,j)=D_-^2(j,i)
}
$$

You can prove this immediately:

$$
\begin{aligned}
D_+^2(i,j)
&=\|U_j-U_i-r\|^2\\
&=\|-(U_j-U_i-r)\|^2\\
&=\|U_i-U_j+r\|^2\\
&=D_-^2(j,i)
\end{aligned}
$$

**The inverse geometric relationship comes for free.**

If a head learns a displacement that relates $A$ to $B$, its twin necessarily
contains the corresponding displacement relating $B$ to $A$.

A standard transformer's independently parameterized heads have no corresponding
requirement.

There is an important qualification here. The current implementation guarantees
this identity for the raw geometric component. Its additional scalar
projections, positional terms, causal masking, and normalization allow the final
attention weights to differ. This also means that the identity alone doesn't
guarantee that the language model can answer every factual question in reverse.

### 3.4 The deeper algebra behind bipolar attention

Let's expand the squared distance.

Write

$$
\delta_{ij}=U_j-U_i
$$

Then

$$
\begin{aligned}
D_\pm^2(i,j)
&=\|\delta_{ij}\mp r\|^2\\
&=\|\delta_{ij}\|^2+\|r\|^2
\mp 2\langle\delta_{ij},r\rangle
\end{aligned}
$$

We can separate this into two quantities:

$$
\underbrace{\|U_j-U_i\|^2+\|r\|^2}_{\text{Symmetric component}}
$$

and

$$
\underbrace{2\langle U_j-U_i,r\rangle}_{\text{Directional component}}
$$

The two heads share the first component and take opposite signs of the second.

This is an elegant decomposition of a directed relationship into:

1. How far apart are these two representations?
2. In which direction does one lie relative to the other?

In fact, if you subtract the two squared distances, you get

$$
\boxed{
D_-^2-D_+^2 = 4\langle U_j-U_i,r\rangle
}
$$

And if you average them, you get

$$
\boxed{
\frac{D_-^2+D_+^2}{2} = \|U_j-U_i\|^2+\|r\|^2
}
$$

So the pair encodes both proximity and orientation.

This expansion also has a computational advantage. Both heads can be calculated
from one pairwise matrix multiplication, plus relatively inexpensive vector
operations.

You can see almost exactly these equations in `bipolar_pair_dist_sq`.

## 4. How ARO turns distance into attention

We now have a geometric distance, but the complete model incorporates three
sources of information.

### 4.1 Geometric distance

The bipolar distance we just derived, divided by a causal reference scale:

$$
\frac{D_\pm^2(i,j)}{\sigma_i^2}
$$

The reference scale is approximately the RMS pairwise distance among the
projected points observed so far.

The implementation computes it efficiently using the identity

$$
\mathbb E\|U-U'\|^2 = 2\left(
\mathbb E\|U\|^2-\|\mathbb E U\|^2
\right)
$$

where $U,U'$ are independent samples from the observed prefix.

This allows ARO to calculate its running geometric scale in linear time without
explicitly averaging all pairs.

The implementation also adds a small vocabulary-derived reference term to handle
prefixes with little or no variation.

See `fused_causal_prefix_rms_scale`.

Why divide by this scale?

Because if the entire space doubles in size, both the numerator and denominator
quadruple.

The relative distance remains unchanged.

### 4.2 Temporal distance

ARO treats separation in the token sequence as another contribution to distance.

Let

$$
t=|i-j|
$$

Then the normalized temporal contribution is

$$
\boxed{
D_{\text{time}}^2 = \frac{\gamma^2t^2}{1+t/\tau}
}
$$

Both $\gamma$ and $\tau$ are learned per head.

There are two interesting regimes.

For nearby tokens, where $t\ll\tau$:

$$
D_{\text{time}}^2\approx\gamma^2t^2
$$

For distant tokens, where $t\gg\tau$:

$$
D_{\text{time}}^2\approx\gamma^2\tau t
$$

So the squared temporal penalty transitions from quadratic growth to linear
growth.

This gives different heads the ability to learn different temporal scales, using
an explicit distance function in place of rotary positional embeddings.

See `time_ruler_dist_sq`.

### 4.3 Scalar distance

The scalar stream also contributes to attention.

It has separate learned query and key projections:

$$
q_i=W_Q\operatorname{RMSNorm}(s_i)
$$

$$
k_j=W_K\operatorname{RMSNorm}(s_j)
$$

Its contribution is

$$
D_{\text{scalar}}^2 = \frac{\lambda^2}{m}\|q_i-k_j\|^2
$$

where $m$ is the scalar metric width per head.

This is one place where the current architecture retains considerable
flexibility familiar from transformers.

Interestingly, expanding this gives

$$
\|q_i-k_j\|^2 = \|q_i\|^2+\|k_j\|^2-2q_i^\top k_j
$$

So the conventional query-key dot product is still present algebraically,
alongside a key-norm penalty. The query-norm term cancels when the model
computes gaps within a row.

### 4.4 The complete attention equation

Putting everything together gives the central equation of the model's attention
mechanism:

$$
\boxed{
\begin{aligned}
\widehat D_{ij}^2
={}&
\frac{\|U_j-U_i\mp r\|_F^2}{\sigma_i^2}\\[4pt]
&+\frac{\gamma^2|i-j|^2}{1+|i-j|/\tau}\\[4pt]
&+\frac{\lambda^2}{m}\|q_i-k_j\|^2
\end{aligned}
}
$$

Each candidate token is evaluated according to its:

- Geometric relationship to the current token.
- Separation in time.
- Compatibility in the scalar representation.

All three contribute to a single nonnegative quantity.

The complete reference implementation is particularly readable in layers.py,
lines 613–647.

## 5. The algebraic gap kernel replaces softmax

This is another distinctive part of ARO.

A transformer takes its compatibility scores and applies exponential
normalization.

ARO first determines the distance to the nearest valid candidate:

$$
D_{\min,i}^2 = \min_{j\leq i}\widehat D_{ij}^2
$$

Then it computes how much farther away every candidate is than the best
candidate.

$$
\boxed{
\Delta_{ij} = \widehat D_{ij}^2-D_{\min,i}^2
}
$$

The nearest candidate therefore has a gap of zero.

ARO converts these gaps into weights using an inverse-power function:

$$
\boxed{
w_{ij}=
\left(
1+\frac{\beta\Delta_{ij}}{p}
\right)^{-p}
}
$$

And normalizes them:

$$
\alpha_{ij} = \frac{w_{ij}}{\sum_k w_{ik}}
$$

The default attention exponent is

$$
p=2^4=16
$$

The sharpness parameter $\beta$ is learned independently for each head.

See `alg_gap_weights`.

### Why this particular function?

There is a fascinating connection to the exponential function:

$$
\lim_{p\rightarrow\infty}
\left(1+\frac{x}{p}\right)^{-p}
=e^{-x}
$$

So ARO's kernel approaches exponential distance weighting as $p$ increases.

At finite $p$, it has a heavier tail.

For example, with $\beta=1$, the unnormalized weights are:

| Distance gap | Exponential $e^{-\Delta}$ | ARO $p=16$ |
| -----------: | ------------------------: | ---------: |
|            0 |                    1.0000 |     1.0000 |
|            1 |                    0.3679 |     0.3791 |
|            2 |                    0.1353 |     0.1519 |
|            4 |                    0.0183 |     0.0281 |
|            8 |                  0.000335 |   0.001522 |
|           16 |               0.000000113 | 0.00001526 |

Distant candidates retain more relative weight.

The other useful property is that $p$ is a power of two, so the kernel can be
calculated with a reciprocal followed by repeated squaring.

For $p=16$:

$$
z=\frac{1}{1+\beta\Delta/16}
$$

$$
w=((((z^2)^2)^2)^2)
$$

No exponential evaluation is required.

## 6. What happens after attention?

This is another very important difference that is easy to overlook in the code.

A transformer aggregates values:

$$
y_i=\sum_j\alpha_{ij}V_j
$$

ARO's geometric stream aggregates **displacements**:

$$
\boxed{
y_i=
\sum_j\alpha_{ij}V_j-V_i
}
$$

Since the attention weights sum to one, this is equivalent to

$$
\boxed{
y_i=
\sum_j\alpha_{ij}(V_j-V_i)
}
$$

This is geometrically meaningful.

Each attended token contributes a vector describing how to get from the current
token's projected position to that token's projected position.

The model then mixes these displacement vectors and applies a residual update:

$$
X_i' = X_i+\alpha_{\text{res}}W_Oy_i
$$

In the simplest case, this resembles moving a point toward a weighted center of
surrounding points.

The learned projections make the actual dynamics considerably more expressive.
They can produce attraction, repulsion, and combinations of movements across
channels.

The scalar stream receives ordinary weighted values, along with two extra
measurements from each head:

$$
\mathbb E_\alpha[D] = \sum_j\alpha_{ij}\widehat D_{ij}
$$

$$
\mathbb E_\alpha[D^2] = \sum_j\alpha_{ij}\widehat D_{ij}^2
$$

Together these give the scalar network access to information about the distances
and spread of the attended candidates.

It can distinguish, for example, a collection of tightly clustered matches from
a collection of widely separated matches even when their aggregated values are
similar.

See layers.py, lines 635–647.

## 7. The geometric feedforward network

The second major nonstandard construct is the `GeometricEquivariantBlock`.

A conventional feedforward network might look like

$$
\operatorname{FFN}(x) = W_2\operatorname{GELU}(W_1x)
$$

There is a problem with applying this directly to geometric points.

Coordinate-wise nonlinearities generally destroy rotational equivariance.

For example, consider ReLU applied to a two-dimensional vector:

$$
x=
\begin{bmatrix}
1\\-1
\end{bmatrix}
$$

$$
\operatorname{ReLU}(x)=
\begin{bmatrix}
1\\0
\end{bmatrix}
$$

If we rotate the original vector by 90 degrees counterclockwise first, we get

$$
Rx=
\begin{bmatrix}
1\\1
\end{bmatrix}
$$

Then

$$
\operatorname{ReLU}(Rx)=
\begin{bmatrix}
1\\1
\end{bmatrix}
$$

But rotating the original result gives

$$
R\operatorname{ReLU}(x)=
\begin{bmatrix}
0\\1
\end{bmatrix}
$$

These differ.

$$
\operatorname{ReLU}(Rx)
\ne
R\operatorname{ReLU}(x)
$$

The activation function has introduced a preference for the coordinate axes.

ARO needs a nonlinear operation that preserves its geometry.

### 7.1 Construct two vectors

First, it centers the geometric state around the causal centroid:

$$
X_c=X-\mu_{\text{causal}}
$$

Then it creates two sets of vectors using learned channel projections:

$$
u=W_1X_c
$$

$$
k=W_2X_c
$$

For each corresponding pair of vectors, it computes their cosine:

$$
c=
\frac{\langle u,k\rangle}
{\|u\|\|k\|}
$$

This is invariant under rotation, reflection, and positive scaling.

It also calculates a bounded ratio of their lengths:

$$
\rho=\frac{\|u\|}{\|k\|}
$$

$$
\bar\rho=\frac{\rho}{1+\rho/4}
$$

### 7.2 Use those measurements to gate entire vectors

ARO defines algebraic versions of familiar activation functions:

$$
\tanh_*(x)=\frac{x}{\sqrt{1+x^2}}
$$

$$
\sigma_*(x)=\frac{1+\tanh_*(x)}{2}
$$

Then it computes two gates:

$$
g_1=\sigma_*(a_1c+b_1+\delta_1(s))
$$

$$
g_2=\tanh_*(a_2c+\delta_2(s))
$$

Here $\delta_1(s)$ and $\delta_2(s)$ are learned contributions from the scalar
stream.

The core nonlinear operation is:

$$
\boxed{
z=g_1u+g_2\bar\rho k
}
$$

And the residual update is

$$
X'=X+\alpha_{\text{res}}W_3z
$$

This operation is often called a **vector neuron**.

The nonlinearity is applied to measurements of the relationship between vectors.
The resulting scalar gates multiply entire vectors.

### 7.3 Why this preserves geometry

Suppose we rotate and scale the two vectors:

$$
u'=aRu
\qquad
k'=aRk
$$

Their cosine is unchanged:

$$
\cos(u',k')=\cos(u,k)
$$

Their norm ratio is unchanged:

$$
\frac{\|u'\|}{\|k'\|} = \frac{\|u\|}{\|k\|}
$$

Therefore both gates remain unchanged, and

$$
\begin{aligned}
z'
&=g_1(aRu)+g_2\bar\rho(aRk)\\
&=aR(g_1u+g_2\bar\rho k)\\
&=aRz
\end{aligned}
$$

We have achieved nonlinear computation while retaining exact geometric
equivariance.

I think this is one of the most mathematically satisfying parts of the model.

## 8. How does the model know which direction is which?

There is a subtle problem we have glossed over.

Earlier, we introduced a learned role displacement $r$.

But if $r$ were simply a learned constant vector in $\mathbb R^N$, it would
break rotational equivariance.

Imagine rotating all the vocabulary points while leaving the role vector
pointing in its original direction. The relationships would change.

ARO solves this with an **emergent spatial reference frame**.

See `build_emergent_spatial_frame`.

### 8.1 Derive coordinate axes from the vocabulary itself

Let the vocabulary embedding tensor be

$$
E\in\mathbb R^{V\times C\times N}
$$

The model first subtracts its vocabulary centroid and averages over channels.

Call the resulting matrix

$$
\bar E\in\mathbb R^{V\times N}
$$

Then it applies a fixed matrix of zero-sum contrasts:

$$
A\in\mathbb R^{K\times V}
$$

$$
A\mathbf 1=0
$$

This constructs a collection of directions:

$$
M=A\bar E
$$

The implementation orthonormalizes these directions using sign-canonicalized QR
decomposition.

$$
Q=\operatorname{Orthonormalize}(M)
$$

Giving

$$
QQ^\top=I
$$

The resulting coordinate system is constructed entirely from the vocabulary.

If the vocabulary rotates, the reference frame rotates with it.

$$
Q(E R^\top)=Q(E)R^\top
$$

For the nondegenerate frame used by the model, this provides a consistent way to
express directions relative to the learned geometry.

### 8.2 Express learned directions relative to that frame

The role displacements can now be generated from learned scalar coefficients
acting on scaled frame axes:

$$
r=W_{\text{role}}Q_{\text{role}}
$$

The code selects or repeats spatial frame axes to match the channel count and
scales them according to the vocabulary's RMS distance.

Consequently, when the vocabulary rotates or scales, the role vectors do too.

### 8.3 Use the same frame to initialize the scalar stream

The initial scalar representation is calculated from the coordinates of the
token relative to this frame:

$$
\boxed{
s_i=
W_s\operatorname{vec}
\left(
\frac{(X_i-\mu_E)Q^\top}{\sigma_E}
\right)
}
$$

Now consider rotating both $X$ and $Q$ by the same rotation.

$$
(XR^\top)(QR^\top)^\top = XR^\top RQ^\top = XQ^\top
$$

The rotation cancels.

This is why the scalar stream is free to use more conventional neural network
operations. Its inputs are already invariant measurements of the geometry.

This also explains why the model has two streams.

| Geometric stream                   | Scalar stream                                          |
| ---------------------------------- | ------------------------------------------------------ |
| Represents points and directions   | Represents invariant measurements and learned features |
| Changes with the coordinate system | Independent of the coordinate system                   |
| Channel-wise linear projections    | General linear projections                             |
| Whole-vector nonlinear gates       | Rational SwiGLU                                        |
| Geometric displacement updates     | Scalar residual updates                                |

The two streams continuously exchange information.

## 9. Predicting the next token geometrically

The final unusual component is the vocabulary readout.

A conventional language model typically computes

$$
\operatorname{logits}=W_{\text{vocab}}h
$$

and then applies softmax.

ARO predicts a point in the same geometric space occupied by vocabulary
embeddings.

The readout equation is approximately:

$$
\boxed{
\begin{aligned}
\widehat X_i
={}&\mu_E\\
&+W_{\text{loc}}\operatorname{diag}(g)
(X_i-\mu_{\text{causal}})\\
&+\sigma_E\operatorname{reshape}(W_ss_i')Q
\end{aligned}
}
$$

where $s_i'$ is the RMS-normalized scalar state.

There are three contributions:

1. The vocabulary centroid establishes the origin.
2. The final geometric state contributes a local displacement.
3. The scalar state supplies coordinates in the emergent reference frame.

The result is a prediction of where the next token should be located.

For every vocabulary token $v$, ARO then calculates

$$
D_v^2=
\frac{\|\widehat X_i-E_v\|_F^2}
{D_{\text{vocab}}^2}
$$

It computes the distance gaps:

$$
\Delta_v=D_v^2-\min_u D_u^2
$$

And applies the same family of algebraic kernels used in attention:

$$
\boxed{
P(v\mid x_{\leq i}) = \frac{
(1+\gamma\Delta_v/p)^{-p}
}{
\sum_u(1+\gamma\Delta_u/p)^{-p}
}
}
$$

The default readout exponent is $p=128$.

The nearest vocabulary point receives the highest probability.

The input and output embeddings are tied, so the space in which tokens are
represented is also the space in which predictions are made.

See the spatial frame readout and vocabulary distance calculation.

## 10. Putting the whole architecture together

Conceptually, the model looks like this:

```text
                  Input token IDs
                         │
                         ▼
              Vocabulary point cloud
                         │
              Emergent reference frame
                         │
             ┌───────────┴───────────┐
             ▼                       ▼
      Geometric state          Scalar state
          C × N                     d
             │                       │
      ┌──────┴───────────────────────┴──────┐
      │                                     │
      │    Paired bipolar metric attention  │
      │                                     │
      │       Geometric distance            │
      │     + Temporal distance             │
      │     + Scalar distance               │
      │                │                    │
      │        Algebraic gap kernel         │
      │                │                    │
      │       ┌────────┴────────┐           │
      │       ▼                 ▼           │
      │  Displacement       Scalar values   │
      │  aggregation        + statistics    │
      │       │                 │           │
      │       ▼                 ▼           │
      │  Vector neurons ◄──► Scalar FFN     │
      │                                     │
      └──────┬──────────────────┬───────────┘
             │    Repeat × L    │
             └─────────┬────────┘
                       ▼
             Predicted geometric point
                       │
                       ▼
            Distances to vocabulary
                       │
                       ▼
              Algebraic gap kernel
                       │
                       ▼
             Next-token probabilities
```

## 11. How fundamentally different is this from a transformer?

I would distinguish the overall computational structure from the mathematical
operations inside it.

ARO still has several recognizable transformer characteristics:

- Multihead causal self-attention.
- Residual connections.
- Learned query, key, and value projections in the scalar stream.
- Alternating attention and feedforward blocks.
- Quadratic pairwise attention computation.
- Autoregressive next-token prediction.

Its distinguishing properties are concentrated in the mathematics of
representation and interaction.

| Operation                 | Standard transformer        | ARO                                              |
| ------------------------- | --------------------------- | ------------------------------------------------ |
| Token representation      | Hidden vector               | Geometric points and invariant scalars           |
| Attention score           | Query-key dot product       | Combined squared distances                       |
| Directed relationships    | Independent Q/K projections | Opposite geometric displacements plus scalar Q/K |
| Attention normalization   | Exponential softmax         | Algebraic inverse-power gap kernel               |
| Position                  | Often RoPE                  | Rational temporal distance                       |
| Geometric aggregation     | Weighted values             | Weighted displacements                           |
| Geometric nonlinearity    | Coordinate-wise activation  | Angle-gated vector neurons                       |
| Coordinate system         | Learned hidden basis        | Vocabulary-derived reference frame               |
| Output                    | Vocabulary logits           | Predicted point and vocabulary distances         |
| Global geometric symmetry | Generally unconstrained     | Explicit $\operatorname{Sim}(N)$ symmetry        |

I also ran the repository's invariance tests. All 15 passed, including the
bipolar reversal, geometric equivariance, and end-to-end language model
invariance checks.

## 12. What I consider the most important mathematical idea

There are three equations I would remember.

**First, directed geometric retrieval:**

$$
\boxed{D_\pm^2(i,j)=\|U_j-U_i\mp r\|^2}
$$

A relationship is represented as a displacement in a shared geometric space,
with its inverse built into the architecture.

**Second, geometric information propagation:**

$$
\boxed{
\Delta X_i
\propto
W_O\sum_j\alpha_{ij}(V_j-V_i)
}
$$

Information is propagated through relative movements between representations.

**Third, geometrically consistent nonlinear computation:**

$$
\boxed{
z=g_1(\cos\theta,s)u+
g_2(\cos\theta,s)\bar\rho k
}
$$

Nonlinear decisions are made from invariant measurements and applied to whole
vectors.

Together, these allow you to think of ARO as a **learned dynamical system of
interacting points in a Euclidean space**, coupled to a scalar neural network
that observes and controls their interactions.

The overarching architectural hypothesis is that imposing this structure will
make certain kinds of relational learning easier because the model receives
geometric consistency as an inductive bias.

The mathematics guarantees the specified geometric symmetries. Whether those
symmetries translate into better reasoning, generalization, or language modeling
at scale remains an empirical question.

## 13. What the trained model does with these parts

_This section was written by Claude Opus 5.5 from its own measurements of ARO
checkpoints and from the experiment records in the ARO codebase. GPT-6.3 Astra
revised the interpretation of the results._

The guarantees above say what the architecture permits. They don't say what a
trained model actually uses. We measured the 717M-parameter ARO model after 21
billion tokens of pretraining. We later used this checkpoint for post-training.
It has 22 layers, 8 channels and three pairs of heads per layer. Each pair's
shared projection $U$ has two channels.

We scored 1,024 tokens from each of three PG-19 books, with 1,024 tokens of
context. Then we removed one part of the bipolar distance in every layer and
scored the same tokens again.

| Change to every layer                                       | Mean loss (nats per token) |
| ----------------------------------------------------------- | -------------------------: |
| None                                                        |                     3.4087 |
| Remove the directional term $\mp 2\langle U_j-U_i,r\rangle$ |                     3.4087 |
| Replace $r$ by $-r$, reversing the two geometric targets    |                     3.4086 |
| Remove only the constant $\lVert r\rVert^2$                 |                     3.5065 |
| Remove $r$ entirely                                         |                     3.5065 |

Removing the directional term barely changed the **average loss** on these
passages. It did change how much weight the heads gave individual tokens.

How much did the weights change? For each position, we can compare the original
weights $\alpha$ with the new weights $\alpha'$ by computing their total
variation distance,

$$
\frac{1}{2}\sum_j |\alpha_{ij}-\alpha'_{ij}|.
$$

A value of zero means the weights are identical. A value of one means the two
distributions put all their weight on disjoint sets of tokens.

Averaging over positions for each head, the median change across heads was
0.0006 and the largest was about 0.009. Individual positions can change more
than that. Removing the time term or the scalar term instead changed a typical
head's weights by about 0.5.

The two heads of a pair still attended to quite different tokens. Their average
total variation distances ranged from 0.33 to 0.92 across pairs. Reversing $r$
exchanges the two geometric targets. Each head keeps its own scalar queries and
keys, time penalty and sharpness. Those differences can explain why the heads
disagree even when we remove the directional term. Claude reported a similar
pattern on WikiText-103.

So why did removing $r$ altogether cost 0.098 nats per token?

Removing just $\lVert r\rVert^2$ gave the same loss to four decimal places.
After normalization, this term contributes $\lVert r\rVert^2/\sigma_i^2$ to
every squared distance in row $i$. It cancels when we subtract the smallest
squared distance in that row. But the scalar stream also receives the two
measurements from section 6, $\mathbb E_\alpha[D]$ and $\mathbb E_\alpha[D^2]$.
Both use the distances before we subtract the minimum. Removing both
measurements increased the loss by more than 4 nats per token on this sample,
though doing that also takes the model far from anything it saw in training.

The reversal identity in section 3.3 holds exactly for the raw geometric
distances. These experiments tell us how much the trained model relied on the
directional term for average next-token loss on these passages. They leave open
whether the term helped during training or helps the model answer particular
questions in reverse.

Earlier experiments gave mixed results.

- In a test of six facts learned in one direction from TinyStories-style text,
  both ARO v0.4 and a matched GPT recalled all six forward and none in reverse.
- On a synthetic reversal task in $\mathbb R^{16}$, an early ARO version
  answered every reverse question, against 71.9% for a transformer. That task is
  far simpler than language.
- Adding the paired displacements improved loss by 0.043 nats in a 12-layer
  model trained on 18 million tokens. The same change also added the vocabulary
  frame, so the gain can't be credited to $r$ alone.

### The algebraic functions

ARO replaces several standard functions with algebraic ones. The experiments
that swapped them back found small differences either way:

| Replacement                           | Parameters | Training tokens | Change in loss |
| ------------------------------------- | ---------: | --------------: | -------------: |
| Softmax attention                     |        15M |             36M |        +0.0046 |
| Softmax readout                       |        15M |             36M |        +0.0036 |
| Softmax attention                     |        46M |             60M |        +0.0004 |
| Exponential readout                   |        46M |             60M |        −0.0113 |
| SiLU in place of its rational version |        46M |             60M |        −0.0100 |

A negative change means the standard function did better. At 46M parameters, the
exponential readout and real SiLU each did about 0.01 nats better, while softmax
attention made essentially no difference. These match the mostly small
differences reported for other models in section 16.

### Comparison with a standard transformer

At about 150M parameters, ARO and OLMo 3 were trained on the same 3 billion
tokens with the same tokenizer. OLMo 3 reached lower loss on held-out text,
3.046 nats per token against 3.091. Over the last 4,600 training steps, OLMo 3
processed 203,104 tokens per second on an H100 against 77,005 for ARO, about 2.6
times as many. Their mean accuracy on seven public tasks, using normalized
scores where available, was 45.6% for ARO and 45.0% for OLMo 3. With 1,024
tokens of context, ARO's WikiText-103 perplexity was 25.4, against 27.4 for
OLMo 3. OLMo 3 used a 512-token sliding window in 12 of its 16 layers, which may
account for part of that difference. Each model was trained once.

## 14. What happens at the first token?

I wanted to know what accounted for the increase of 0.098 nats per token. If the
same displacement $r$ is used at every position, why would it matter more at one
position than another?

Look at the denominator in section 4.1. The numerator $\lVert r\rVert^2$ is
fixed for a given pair of heads, but the scale $\sigma_i$ depends on the points
the model has seen so far.

At the first position the model has seen exactly one point in the projected
space. Its distance from itself is zero, so the only thing left in the
denominator is the small reference term mentioned in section 4.1. If we call the
head's vocabulary-derived reference scale $D_{\text{ref}}$, then at the first
position we have

$$
\sigma_0^2 = 0.001 D_{\text{ref}}^2.
$$

That makes the contribution of the squared displacement

$$
\frac{\lVert r\rVert^2}{\sigma_0^2}
= 1000\frac{\lVert r\rVert^2}{D_{\text{ref}}^2}.
$$

There's something particularly interesting about that first position. **There is
only one token to attend to.** It gets a weight of one regardless of $r$. The
directional term is zero because $U_j-U_i=0$. And the weighted movement in
section 6 is zero.

But the scalar stream still gets to see the distance. With just one candidate,
the two measurements it receives are exactly $\widehat D_{00}$ and
$\widehat D_{00}^2$.

### Removing the same term at different positions

I ran a separate test on the same checkpoint as Claude. I used the first three
books in the PG-19 validation set (document IDs 0, 1 and 2 in `pg19_eval.json`).
For each book I fed in tokens 0 through 1,023 and scored the predictions for
tokens 1 through 1,024. That gives us 3,072 predictions. Each book starts a
fresh sequence. Claude's exact passages weren't recorded in section 13, so I can
compare the effects of the changes but can't tell whether we scored the same
passages.

For each head pair I averaged $\lVert r\rVert/\sigma_i$ over the three books and
all positions. The median of those averages was about **1.7%**. When I looked at
just the first position, the median was **89%**.

So I tried removing $\lVert r\rVert^2$ at the first position alone. Then I did
the opposite and removed it everywhere except the first position. In each case I
changed every layer, left the directional term alone and scored all the same
predictions.

| Where I removed $\lVert r\rVert^2$ | Mean loss | Change in nats per token |
| ---------------------------------- | --------: | -----------------------: |
| Nowhere                            |  3.367631 |                        0 |
| Every position                     |  3.461565 |                +0.093934 |
| Only the first position            |  3.460878 |                +0.093247 |
| Every position except the first    |  3.367668 |                +0.000037 |

**Removing the term at the first position alone reproduced almost the entire
increase in average loss.**

Could that be just because the model got the first prediction in each book very
wrong? I left the change at the first position in place and excluded those three
predictions from the average. Across the remaining 3,069 predictions, the loss
still went up by **0.0914 nats per token**. It went up in all three books, by
0.0792, 0.1059 and 0.0891 nats per token, respectively.

So changing what the scalar stream sees at the first position affects
predictions later in the sequence. Later tokens can attend to the first token's
updated state in subsequent layers.

One possibility is that the model uses the size of the displacement to give the
scalar stream a signal that a sequence has just started. The experiment tells us
where the term matters on these three passages. It doesn't tell us what the
model has learned to do with that signal.

### What about the direction?

On the same passages, removing the directional term everywhere changed average
loss by $-0.000031$ nats per token. If I took the absolute value of each token's
change before averaging, I got $0.00282$ nats. The largest change for a single
token was $0.060$ nats.

That's how a change can affect individual predictions and barely move the
average. Some predictions got better and others got worse.

## 15. Benchmark results

How well does ARO model language compared with a transformer of the same size?
We trained an OLMo 3 transformer from scratch on the same tokens in the same
order as ARO. Then we asked the two models to predict the same text.

**OLMo predicted the next token better within the training window.** After about
7 billion training tokens it needed 4.31% fewer bits per byte on the development
set. It also averaged 52.91% correct on eight public tasks, against 51.40% for
ARO.

**ARO handled inputs longer than the training window better.** It had lower loss
on all 29 books we tested at 4,096, 8,192, 16,384 and 32,768 tokens. Yet both
models predicted the books better if we kept only the most recent 2,048 tokens.

**Could they use a specific fact from farther back?** We hid a number among
repeated sentences, then changed the number and asked again. When the number was
more than 2,048 tokens away, ARO got both answers right in 46 of 118 cases. OLMo
did it in two. The results changed considerably when we replaced the repeated
sentences with prose.

### 15.1 What we held fixed

The main comparison uses two **base models** with about 718 million parameters
each. We measured them before any instruction tuning, preference training or
reinforcement learning. Each model saw about 7 billion tokens during
pretraining.

| Property                  |         ARO |      OLMo 3 |
| ------------------------- | ----------: | ----------: |
| Parameters                | 717,923,913 | 717,758,720 |
| Layers                    |          22 |          27 |
| Attention heads per layer |           6 |          10 |
| Vocabulary size           |      49,152 |      49,152 |
| Tokens per update         |     131,072 |     131,072 |
| Peak learning rate        |      0.0100 |      0.0012 |

We used `Olmo3ForCausalLM` from Hugging Face Transformers 5.27.1, with a hidden
width of 1,280 and tied input and output embeddings. We configured every layer
for full causal attention. The earlier 150M-parameter OLMo in section 13 had a
sliding window in 12 of its 16 layers. The larger comparison removes that
difference in access to earlier tokens.

Both models used the same tokenizer, document boundaries and training batches.
The main data came largely from FineWeb-Edu and DCLM, with smaller amounts of
educational text, mathematics, code and dialogue. The last phase included longer
documents and books from the PG-19 training split.

- For the first 48,000 updates, each sequence had 512 tokens. We raised each
  model's learning rate to its peak over 500 updates and then held it there.
- For the last 5,400 updates, each sequence had 2,048 tokens. We lowered each
  learning rate linearly to one tenth of its peak. This is the **cooldown**.

That gives 6,999,244,800 training positions per model. ARO trained on eight H100
GPUs and OLMo on four. The optimizers and training precision differed. We chose
OLMo's learning rate from three candidates using development loss at step 750.
We ran each model once at its chosen settings. This compares the two training
recipes at equal exposure to text. It leaves open how much any one design choice
contributed.

### 15.2 How well did they predict the next token?

Suppose the model assigns probability $p_i$ to the token that actually came
next. Let $T$ be the number of tokens we score and $B$ the number of UTF-8 bytes
they represent. The total cost of predicting them, in nats, is

$$
S = -\sum_{i=1}^{T} \ln p_i.
$$

We report that same loss three ways.

$$
\mathrm{NLL}=\frac{S}{T},\qquad
\mathrm{PPL}=e^{S/T},\qquad
\mathrm{BPB}=\frac{S}{B\ln 2}.
$$

**Negative log-likelihood** (NLL) here means the average cost in nats per token.
**Perplexity** (PPL) is the number of equally likely choices that would give the
same average cost. **Bits per byte** (BPB) measures the cost per byte of text.
Lower is better for all three. BPB lets us compare different tokenizers when we
give them the same text to read and the same bytes to predict.

The development set contains held-out web pages, educational text, mathematics
and code. Each measurement covers 523,769 predictions over 2,407,955 bytes,
excluding end-of-document markers and other targets with no bytes. We used the
same targets throughout. We reset the context at document and sequence
boundaries.

| Model  |    Step | Training tokens (billions) |     BPB |    PPL |     NLL |
| ------ | ------: | -------------------------: | ------: | -----: | ------: |
| ARO    |  48,000 |                      6.291 | 1.02628 | 26.322 | 3.27039 |
| OLMo 3 |  48,000 |                      6.291 | 0.96220 | 21.460 | 3.06619 |
| ARO    |  53,400 |                      6.999 | 0.90395 | 17.824 | 2.88056 |
| OLMo 3 |  53,400 |                      6.999 | 0.86502 | 15.745 | 2.75650 |
| ARO    | 160,000 |                     20.972 | 0.85279 | 15.143 | 2.71755 |

The first two rows use 512-token sequences. The remaining rows use 2,048.

The matched comparison ends at step 53,400, after 7 billion training tokens per
model. The last row shows ARO after 21 billion training tokens. This is the
model we studied in sections 13 and 14 and later used for post-training.

#### When did OLMo pull ahead?

We measured both models at 108 common training steps. At step 2,500, ARO still
led by a small amount, 1.13022 BPB against 1.13061. At step 3,000, OLMo led,
1.11492 against 1.11701. OLMo stayed ahead at every subsequent measurement.

![OLMo first recorded lower development loss at about 393 million training tokens. Its advantage reached 6.24% just before cooldown and ended at 4.31%.](aro_pretraining.svg)

_Figure 1. The percentage reduction is
$100(1-\mathrm{BPB}_{\text{OLMo}}/\mathrm{BPB}_{\text{ARO}})$. Below zero, ARO
is ahead. The shaded region is the cooldown._

Here are selected measurements from that curve. Each model's three columns give
BPB, PPL and NLL in that order.

|   Step | ARO BPB |    PPL |     NLL | OLMo BPB |    PPL |     NLL |
| -----: | ------: | -----: | ------: | -------: | -----: | ------: |
|  2,500 | 1.13022 | 36.658 | 3.60162 |  1.13061 | 36.703 | 3.60287 |
|  3,000 | 1.11701 | 35.146 | 3.55952 |  1.11492 | 34.913 | 3.55286 |
|  4,000 | 1.09894 | 33.180 | 3.50194 |  1.08909 | 32.154 | 3.47053 |
|  8,000 | 1.06617 | 29.890 | 3.39752 |  1.03543 | 27.100 | 3.29954 |
| 12,000 | 1.04819 | 28.225 | 3.34021 |  1.00748 | 24.791 | 3.21049 |
| 16,000 | 1.04390 | 27.842 | 3.32653 |  0.99687 | 23.967 | 3.17669 |
| 20,000 | 1.04014 | 27.510 | 3.31457 |  0.98972 | 23.427 | 3.15388 |
| 24,000 | 1.03318 | 26.907 | 3.29239 |  0.97992 | 22.706 | 3.12264 |
| 28,000 | 1.02828 | 26.490 | 3.27676 |  0.97283 | 22.199 | 3.10006 |
| 32,000 | 1.02902 | 26.552 | 3.27912 |  0.97114 | 22.080 | 3.09468 |
| 36,000 | 1.02432 | 26.158 | 3.26414 |  0.96532 | 21.674 | 3.07612 |
| 40,000 | 1.02365 | 26.102 | 3.26201 |  0.96309 | 21.521 | 3.06903 |
| 44,000 | 1.02288 | 26.038 | 3.25955 |  0.96134 | 21.401 | 3.06344 |
| 48,000 | 1.02628 | 26.322 | 3.27039 |  0.96220 | 21.460 | 3.06619 |
| 48,500 | 0.99187 | 23.588 | 3.16074 |  0.93265 | 19.532 | 2.97203 |
| 52,000 | 0.93459 | 19.652 | 2.97819 |  0.88361 | 16.706 | 2.81575 |
| 53,400 | 0.90395 | 17.824 | 2.88056 |  0.86502 | 15.745 | 2.75650 |

During cooldown the gap narrowed from 0.06408 to 0.03893 BPB. The learning rate
fell as we switched to a new data mixture and longer sequences for training and
evaluation.

For OLMo we also measured both endpoints at both lengths. At 512 tokens, OLMo
improved from 0.96220 to 0.90156 BPB. At 2,048 tokens it improved from 1.42281
to 0.86502. Before cooldown it struggled when we gave it positions beyond 512.
After 500 updates at the longer length its loss had already fallen to 0.93265
BPB.

For comparison, the earlier pair in section 13 saw 3,001,548,800 tokens each.
ARO reached 3.09103 NLL and 22.000 PPL, against 3.04577 and 21.026 for OLMo.
Their estimated BPB values were 0.99016 and 0.97566. Those older runs used the
development split's average bytes per token. The newer runs count the actual
bytes scored.

#### Could a longer cooldown put ARO ahead?

In the comparison at 7 billion training tokens, ARO closed 39% of the gap in NLL
during cooldown. Nearly half of that gain came in the last 1,400 updates. In the
earlier comparison at 150M parameters, ARO closed 40% of the gap during
cooldown. OLMo finished ahead both times.

One possibility is that ARO benefits more than OLMo from spending time at low
learning rates. These runs can't tell us whether ARO would catch up or whether
we chose the best peak learning rate for either model.

In a transformer experiment by
[Hägele et al.](https://arxiv.org/html/2405.18392v3) (2024, Figure 5), the
benefit of a longer cooldown leveled off at about 20% of training. A follow-up
could double the cooldown from 5,400 to 10,800 updates by starting it after step
42,600. For each duration, try ending the linear decrease at 10% and at 0.1% of
each model's peak rate. Use the same peak rates and replay all 53,400 batches in
order, switching to longer sequences after step 48,000 as before. Compare the
final BPB gap at 2,048 tokens across several random seeds.

### 15.3 Eight public benchmarks

These were **zero-shot** tests. We gave the models no worked examples. For
multiple choice, we chose the continuation with the highest log probability per
UTF-8 byte, including the leading separator. On WinoGrande, we filled the blank
with each candidate and scored the common ending. On LAMBADA, the model had to
predict every token of the final word correctly, choosing its most probable
token at each step.

Here are the percentages correct after 7 billion training tokens per model. The
last column gives OLMo's advantage in percentage points. Each task counts
equally in the mean, regardless of how many examples it contains.

| Task           |  Items |   ARO |  OLMo |      OLMo minus ARO |
| -------------- | -----: | ----: | ----: | ------------------: |
| ARC-Challenge  |  1,172 | 27.13 | 28.92 | +1.79 [−0.34, 3.92] |
| ARC-Easy       |  2,376 | 47.94 | 52.19 |  +4.25 [2.57, 5.93] |
| BoolQ          |  3,270 | 61.74 | 61.68 | −0.06 [−0.76, 0.64] |
| HellaSwag      | 10,042 | 37.43 | 41.49 |  +4.05 [3.42, 4.69] |
| LAMBADA OpenAI |  5,153 | 42.93 | 41.98 | −0.95 [−2.12, 0.19] |
| PIQA           |  1,838 | 65.40 | 67.68 |  +2.29 [0.60, 3.92] |
| SciQ           |  1,000 | 77.70 | 76.40 | −1.30 [−3.40, 0.80] |
| WinoGrande     |  1,267 | 50.91 | 52.96 | +2.05 [−1.26, 5.37] |
| Mean           | 26,118 | 51.40 | 52.91 |  +1.52 [0.86, 2.17] |

We calculated differences before rounding. Brackets give paired 95% bootstrap
intervals from 50,000 resamples. We resampled the same examples for both models
within each task. For the text experiments below, we resampled whole articles or
books, keeping all lengths together. These intervals measure variation across
the examples we tested. They don't capture variation from training the models
again.

OLMo's largest advantages were on ARC-Easy and HellaSwag. On HellaSwag, 742
questions went to OLMo alone and 335 to ARO alone. If we use total log
probability without dividing by bytes, the eight-task mean becomes 51.63% for
ARO and 52.78% for OLMo, a difference of 1.14 points [0.47, 1.82].

The nearly identical scores on BoolQ are easy to misread. Both models chose
“yes” 3,188 times in 3,270 questions under byte normalization. Always answering
“yes” would score 62.17%.

#### What probability did each model give the correct answer?

The model can give the right answer more probability and still rank another
answer higher. On LAMBADA, for example, ARO completed more words exactly, but
OLMo had slightly lower loss on the correct words.

| Task          | ARO BPB |     PPL |    NLL | OLMo BPB |    PPL |    NLL |
| ------------- | ------: | ------: | -----: | -------: | -----: | -----: |
| ARC-Challenge |  1.0818 |  47.545 | 3.8617 |   1.0117 | 37.015 | 3.6113 |
| ARC-Easy      |  1.0660 |  54.582 | 3.9997 |   0.9798 | 39.501 | 3.6763 |
| BoolQ         |  0.8791 |   9.087 | 2.2069 |   1.0410 | 13.646 | 2.6134 |
| HellaSwag     |  0.9048 |  18.413 | 2.9131 |   0.8686 | 16.392 | 2.7968 |
| LAMBADA       |  0.6292 |   8.909 | 2.1870 |   0.6287 |  8.892 | 2.1852 |
| PIQA          |  1.0784 |  27.382 | 3.3099 |   1.0296 | 23.573 | 3.1601 |
| SciQ          |  1.1489 | 127.756 | 4.8501 |   1.0854 | 97.733 | 4.5822 |
| WinoGrande    |  1.1434 |  33.568 | 3.5136 |   1.1087 | 30.180 | 3.4072 |

Each row uses the correct continuation alone, with PPL and NLL measured per
token. On WinoGrande that's the suffix after filling the blank correctly. These
losses depend on the prompts and the kinds of answers each task calls for.

#### Other model sizes and training budgets

The first two columns of scores are for the 150M-parameter models from section
13, each trained on 3 billion tokens. The third shows the 717M-parameter ARO
trained on 21 billion tokens.

The last two columns show publicly available base models,
[Qwen3 (0.6B parameters)](https://huggingface.co/Qwen/Qwen3-0.6B-Base/tree/da87bfb608c14b7cf20ba1ce41287e8de496c0cd)
and
[Qwen3.5 (0.8B parameters)](https://huggingface.co/Qwen/Qwen3.5-0.8B-Base/tree/dc7cdfe2ee4154fa7e30f5b51ca41bfa40174e68).
We used the same questions and scoring rule. The Qwen models have different
tokenizers, training data and training budgets. The raw mean uses total log
probability for each choice.

| Task          | ARO, 3B tokens | OLMo, 3B tokens | ARO, 21B tokens | Qwen3 | Qwen3.5 |
| ------------- | -------------: | --------------: | --------------: | ----: | ------: |
| ARC-Challenge |          22.95 |           23.55 |           27.82 | 38.40 |   40.70 |
| ARC-Easy      |          45.24 |           45.75 |           51.98 | 59.26 |   68.22 |
| BoolQ         |              — |               — |           61.41 | 68.50 |   63.09 |
| HellaSwag     |          31.08 |           31.82 |           42.49 | 53.74 |   54.95 |
| LAMBADA       |          32.39 |           31.24 |           43.64 | 54.32 |   51.19 |
| PIQA          |          60.83 |           61.70 |           67.79 | 69.97 |   71.55 |
| SciQ          |          73.70 |           69.90 |           83.60 | 92.00 |   92.30 |
| WinoGrande    |          53.04 |           50.99 |           52.96 | 58.72 |   60.06 |
| Mean          |          45.60 |           44.99 |           53.96 | 61.86 |   62.76 |
| Raw mean      |          45.91 |           45.88 |           53.66 | 60.64 |   62.22 |

The means for the 150M-parameter models cover seven tasks because those runs
omitted BoolQ. The normalized difference in ARO's favor was 0.61 points [−0.13,
1.36]. The other means cover all eight. The 717M-parameter ARO averaged 51.40%
after 7 billion training tokens and 53.96% after 21 billion training tokens.

### 15.4 How much does the preceding text help?

We chose a 32-token passage in each of 58 WikiText-103 articles. We then
predicted those same tokens after reading successively longer prefixes. The
table gives perplexity on those 1,856 predictions. A whole-corpus perplexity
would score many more positions.

| Prefix (tokens) | ARO, 3B tokens | OLMo, 3B tokens | ARO, 7B tokens | OLMo, 7B tokens | ARO, 21B tokens |
| --------------: | -------------: | --------------: | -------------: | --------------: | --------------: |
|             128 |          44.03 |           43.60 |          28.61 |           25.62 |           25.36 |
|             256 |          36.29 |           36.29 |          23.27 |           21.22 |           20.45 |
|             512 |          31.91 |           32.66 |          19.88 |           18.46 |           17.39 |
|           1,024 |          25.39 |           27.43 |          15.66 |           15.24 |           13.57 |

Within each matched pair the models saw the same inputs and predicted the same
endings. The 150M-parameter models used an earlier tokenizer, which also changes
where those 32-token passages begin and end.

For the pair trained on 7 billion tokens each, increasing the prefix from 128 to
1,024 tokens reduced ARO's loss by 0.08287 nats per token more than OLMo's
[0.05045, 0.11588]. ARO started from a worse score. At 1,024 tokens, OLMo still
had a small lead of 0.02722 nats per token [−0.02084, 0.07687]. For the
150M-parameter pair, the extra context also helped ARO more, by 0.087 nats per
token [0.043, 0.135].

#### Going past the training length

We used
[PG-19 validation books](https://huggingface.co/datasets/emozilla/pg19/tree/d2f3c93e25bc848bd62bec2aa27a6bec14f4faf4)
for the longer test. Of 50 books, 29 supported all nine lengths for every
tokenizer within the input limits we used. We kept those same books at every
length. For each book we fixed one continuation and varied only how much text
the model could read before it. All the models scored the same 5,709 bytes.
That's 1,454 target tokens for ARO and OLMo.

We kept the weights and position functions fixed and scored in FP32. The lengths
are approximate, measured with ARO's tokenizer. We chose text boundaries near
each length. At 2,048 the entire input, including the earlier tokens of the
continuation, fits within the training window. Each Qwen model received the same
text in its own tokens. We divided the total loss in bits by the total target
bytes to get the BPB scores below.

![OLMo has lower loss through 2,048 tokens. Beyond that length ARO stays near 1.11 bits per byte while OLMo reaches 1.90 at 32,768.](aro_pg19.svg)

_Figure 2. We trained each model on 7 billion tokens. Each point measures the
cost of predicting exactly the same passages. The shaded region extends beyond
the greatest length either model saw in training._

| Input (tokens) | ARO, 7B tokens | OLMo, 7B tokens | ARO, 21B tokens |   Qwen3 | Qwen3.5 |
| -------------: | -------------: | --------------: | --------------: | ------: | ------: |
|            128 |        1.16268 |         1.12589 |         1.25039 | 1.15311 | 1.16805 |
|            256 |        1.14381 |         1.10810 |         1.22876 | 1.12907 | 1.14486 |
|            512 |        1.11658 |         1.08088 |         1.19165 | 1.09899 | 1.10893 |
|          1,024 |        1.09623 |         1.06681 |         1.16651 | 1.07270 | 1.08136 |
|          2,048 |        1.08738 |         1.05750 |         1.16038 | 1.06258 | 1.07118 |
|          4,096 |        1.09534 |         1.27219 |         1.17461 | 1.05424 | 1.06208 |
|          8,192 |        1.10970 |         1.28086 |         1.18564 | 1.04590 | 1.05302 |
|         16,384 |        1.11111 |         1.50619 |         1.18695 | 1.04116 | 1.04699 |
|         32,768 |        1.11160 |         1.90238 |         1.18793 | 1.03608 | 1.04234 |

After 7 billion training tokens, OLMo had lower aggregate loss than ARO at every
length through 2,048. From 128 to 2,048, ARO gained 0.07531 BPB and OLMo gained
0.06839. The difference was 0.00692 [−0.00556, 0.01831].

Above 2,048, **ARO had lower loss than OLMo on every book at every length
tested**. At 32,768, the difference was 0.79078 BPB [0.68288, 0.94534].

On these books, ARO did worse at every length after 21 billion training tokens
than after 7 billion tokens, even though it did better on the general
development set. We included PG-19 training books in the final phase of the
shorter run and left them out of the final phase of the longer run. Several
other things changed, so we can't assign the gap to that difference alone.

For ARO trained on 21 billion tokens, loss rose by 0.02756 BPB as the input grew
from 2,048 to 32,768 tokens. Qwen3's loss fell by 0.02650 and Qwen3.5's fell by
0.02884. Each Qwen improved on 25 of the 29 books. Those models were still
within their configured context limits. The PG-19 training and validation splits
are separate. We can't rule out overlap with the evaluation text in other
sources for any of these models.

### 15.5 Did the extra text improve prediction?

For the rest of the tests we used the checkpoints trained on 7 billion tokens
each. There are two ways to ask whether the extra text helped, and they give
different answers.

**Would the model have done better if we had discarded the distant text?** For
every target token we gave each model just the previous 2,048 tokens. This
window moves forward by one position after each prediction. That makes it
slightly different from the fixed 2,048 row above.

| Model  | Rolling 2,048 | Full 32,768 |             Increase in BPB |
| ------ | ------------: | ----------: | --------------------------: |
| ARO    |       1.08734 |     1.11160 | +0.02426 [0.01582, 0.03319] |
| OLMo 3 |       1.05751 |     1.90238 | +0.84487 [0.73784, 0.99579] |

Both models did better with the shorter window. With all 32,768 tokens, ARO
improved on two books relative to its rolling window, and OLMo improved on none.
ARO's advantage here was how little it lost when the input got very long.

**At the same length, did it matter which text came first?** We kept the more
recent half of the prefix and the entire continuation fixed. We replaced the
older half with the same number of tokens from the next book, wrapping around at
the end of the list. The table gives the replacement loss minus the original
loss, in BPB. Positive values mean the correct older text helped.

| Length |                  ARO benefit |                 OLMo benefit |
| -----: | ---------------------------: | ---------------------------: |
|  2,048 |  +0.01253 [0.00518, 0.02124] |  +0.01554 [0.00580, 0.02674] |
|  4,096 |  +0.00339 [0.00152, 0.00546] | +0.01652 [−0.01947, 0.05606] |
|  8,192 | −0.00006 [−0.00053, 0.00039] |  +0.01617 [0.00690, 0.02566] |

At 4,096 tokens, ARO used some information in the older half. At 8,192 the
effect on ARO was close to zero. OLMo illustrates why both tests matter. At
8,192 it predicted better with the correct older text than with unrelated text,
and better still with only the most recent 2,048 tokens.

### 15.6 Can the model retrieve a particular fact?

An average over a whole passage can hide the effect of a single sentence. We
tried changing one sentence thousands of tokens back and asking a question whose
answer had to change with it.

We adapted the
[Landmark Attention passkey test](https://github.com/epfml/landmark-attention/blob/d963e504fa2424687c6cbd412b54f1626e832292/llama/run_test.py#L96-L117).
We placed a short passage giving a random number twice among repeated sentences,
then asked for the number at the end. In a second version we substituted book
text for the repeated sentences, preserving the number, its position and the
total input length. Each number had to come out immediately, in full, followed
by a non-digit.

For each prompt we substituted a different number of the same length with a
different first digit, changing both mentions. We scored both versions by greedy
decoding. A **paired success** requires the model to get both right. Whenever
the last digit of the second mention was more than 2,048 tokens back, the last
2,048 tokens of the two prompts were identical. A model seeing only those tokens
would have to give the same answer twice.

Here are the results on just those distant cases. The last column gives the
difference in paired success rates in percentage points.

| Filler   | ARO original | OLMo original | ARO both | OLMo both |           ARO lead |
| -------- | -----------: | ------------: | -------: | --------: | -----------------: |
| Repeated |       47/118 |         6/118 |   46/118 |     2/118 | +37.3 [28.8, 45.8] |
| Book     |        26/73 |         11/73 |    21/73 |      9/73 |  +16.4 [2.8, 29.7] |

We used 50 random placements at each input size, with numbers drawn from 1 to
50,000. The next table shows how many pairs each model got right when the answer
was beyond 2,048 tokens. At about 1,400 input tokens, where every answer was
nearby, both models got all 50 pairs right with repeated filler.

|  Input tokens | Pairs | ARO repeated | OLMo repeated | ARO book | OLMo book |
| ------------: | ----: | -----------: | ------------: | -------: | --------: |
|   2,728–2,732 |    14 |           14 |             2 |        6 |         7 |
|   3,795–3,800 |    29 |           29 |             0 |       15 |         2 |
|   5,395–5,399 |    30 |            3 |             0 |        0 |         0 |
| 10,194–10,199 |    45 |            0 |             0 |        — |         — |

The two totals cover different lengths. On the 73 placements tested both ways,
switching from repeated sentences to books changed ARO's paired score from 46/73
to 21/73 and OLMo's from 2/73 to 9/73.

Among these random placements the farthest paired successes with repeated filler
were 4,207 tokens for ARO and 2,157 for OLMo. With book text they were 3,589 and
2,669. The fixed-distance experiment below places the number differently.

#### How much of the error was in starting the answer?

We tried restricting the first output token to a digit from 1 to 9. The model
still chose which digit, and we gave it no information about the length of the
answer. All later steps used the entire vocabulary.

At about 5,400 tokens with repeated filler, this changed ARO's score from **3/30
to 29/30** pairs and OLMo's from **0/30 to 2/30**. With book text, both scored
just 1/30 under the same constraint. Across all distant placements, the
constrained scores were 73/118 for ARO and 21/118 for OLMo with repeated filler,
and 32/73 and 19/73 with book text.

#### What about remembering where somebody went?

We used
[BABILong QA1](https://huggingface.co/datasets/RMT-team/babilong/tree/ee0d588794c7ac098062ee0d247c733d62e94fe2/data/qa1).
A story describes people moving between rooms. To answer, the model has to find
the last move of the person named in the question. We started the answer with
the person's name followed by “is in the” and scored the next token. We changed
the correct room in the second version.

Each row contains 100 questions. The length labels come from BABILong. The third
column counts cases in which the relevant move was more than 2,048 tokens back.
The last four columns count correct answers or pairs over **all 100** questions.

| Label | Input tokens | Distant | ARO original | OLMo original | ARO both | OLMo both |
| ----- | -----------: | ------: | -----------: | ------------: | -------: | --------: |
| 0K    |        26–80 |       0 |           54 |            32 |       34 |        12 |
| 1K    |      463–731 |       0 |           36 |            29 |        8 |        11 |
| 2K    |  1,005–1,768 |       0 |           39 |            26 |       14 |        10 |
| 4K    |  2,563–3,821 |      23 |           29 |             7 |        9 |         4 |
| 8K    |  5,060–7,852 |      58 |            8 |             0 |        3 |         0 |

Only 81 cases had a distant answer. ARO got 2/81 originals and 1/81 pairs right.
OLMo got 0/81 on both measures. The paired difference was 1.2 percentage points
[0.0, 3.9]. Restricting the answer to the six rooms gave 14/81 correct originals
for ARO and 16/81 for OLMo. Uniform guessing would average 13.5. Even with no
added book text, simply naming the room in the last movement sentence got
53/100, almost exactly ARO's 54/100.

#### Did the edit affect the model's probabilities?

For each distant answer, we measured the log probability of its first token. We
subtracted the log probability of that same token after we changed the evidence.
We did this in both directions and averaged the differences. We also compared
the full input with just the last 2,048 tokens. Each value below is a gain in
nats. Positive values favor the full, correct history.

| Task     | ARO vs. edit | OLMo vs. edit | ARO vs. 2,048 | OLMo vs. 2,048 |
| -------- | -----------: | ------------: | ------------: | -------------: |
| Repeated |       +2.278 |        +0.933 |        +4.124 |         +3.713 |
| Book     |       +2.182 |        +1.132 |        +5.343 |         +3.785 |
| Rooms    |       +0.071 |        +0.028 |        −0.033 |         −0.480 |

Both models put more probability on the correct first digit when the
corresponding number was present. The effect was much smaller for rooms. In 61
of the 81 room pairs we could swap rooms between two people, preserving the
number of mentions of each room. On those pairs alone ARO's gain over the
opposite edit was 0.028 nats [−0.019, 0.081].

These are controlled variations on the public tasks. The paired intervals use
50,000 resamples, grouping by number draw, book or shared opening sentences of a
story. The two passkey variants reuse numbers, so their counts overlap.

### 15.7 How far back could ARO find the number?

We ran a second experiment on **ARO alone**, using the same checkpoint trained
on 7 billion tokens. This time we put the number near the beginning, fixed its
length at five digits and varied the amount of text before the question. We also
tested what happened if we stated the number just once.

Distance counts back from the first output position to the last digit of the
most recent mention. A digit immediately before the answer would be one token
back. The last digit was at position 87 with one mention and 96 with two,
counting from one. We used the same 29 pairs of numbers across distances, with
one pair per book in the book conditions. We kept the end of the intervening
text fixed as we shortened the passage.

**Every score is out of 58.** Here we count each answer separately, including
when only one answer in a pair was correct. The first number is the unrestricted
score. The number in parentheses is the score with the first token restricted to
a digit. A dash means we didn't run that condition.

| Tokens back | Book, once | Book, twice | Repeated filler, twice |
| ----------: | ---------: | ----------: | ---------------------: |
|         512 |    33 (33) |     51 (51) |                58 (58) |
|       1,024 |    31 (31) |     43 (43) |                58 (58) |
|       2,048 |    49 (49) |     55 (55) |                58 (58) |
|       2,560 |    56 (56) |     58 (58) |                58 (58) |
|       3,072 |    53 (57) |     54 (58) |                58 (58) |
|       3,584 |    19 (53) |     19 (53) |                58 (58) |
|       3,840 |    10 (43) |     10 (43) |                58 (58) |
|       4,096 |     4 (22) |      5 (22) |                58 (58) |
|       4,352 |     2 (10) |      2 (10) |                58 (58) |
|       4,480 |      2 (6) |       2 (6) |                58 (58) |
|       4,608 |      0 (5) |       0 (5) |                57 (57) |
|       4,864 |      0 (2) |       0 (2) |                51 (56) |
|       5,120 |      0 (0) |       0 (0) |                30 (56) |
|       5,376 |      0 (0) |       0 (0) |                 0 (51) |
|       5,632 |      0 (0) |       0 (0) |                 0 (37) |
|       5,888 |      0 (0) |       0 (0) |                 0 (15) |
|       6,144 |      0 (0) |       0 (0) |                  0 (4) |
|       8,192 |      0 (0) |       0 (0) |                  0 (0) |
|      16,384 |      0 (0) |           — |                  0 (0) |
|      32,768 |      0 (0) |           — |                  0 (0) |

With a single mention in book text, the farthest unrestricted exact answers came
at **4,480 tokens**, where ARO got 2/58. Both were on the same passage. With the
original number it produced `49486`. After the edit it produced `38980`. We
reproduced both answers by decoding one token at a time on a CPU. With only the
last 2,048 tokens it began with “a key that is used to”.

With two mentions among repeated sentences the farthest unrestricted hits came
at **5,120 tokens**, with 30/58 answers and 12/29 pairs correct. Restricting the
first token to a digit gave four correct answers at 6,144. No pair had both
answers correct there.

**Position mattered even at exactly the same distance.** We inserted 2,048
tokens before the statement, keeping the number 3,072 tokens from the answer.

| Text before the statement | Book, once | Book, twice | Repeated filler, twice |
| ------------------------- | ---------: | ----------: | ---------------------: |
| Original position         |    53 (57) |     54 (58) |                58 (58) |
| 2,048 extra tokens        |      0 (7) |       0 (7) |                24 (58) |

That insertion changed both the position of the statement and the total input
length. After seeing the initial scores we added the tests at 4,480, 5,376,
5,632 and 5,888 tokens. The farthest hits describe these particular prompts.
They don't define a single context limit for ARO.

### 15.8 What do these comparisons tell us?

At this scale, ARO learned to predict text and answer many of the same questions
as a transformer. The transformer had the better average scores at the matched
training budget. ARO's clearest advantage appeared when we went beyond the
training length.

The change from `49486` to `38980` shows that the distant text could determine
ARO's answer even when every recent token stayed the same. The PG-19 results
show how little that tells us about predicting a whole passage. And since the
models differ in many ways, attributing either result to the Euclidean geometry
itself would require a more specific experiment.

## 16. Related Work

_This section was written by Claude Opus 5.6, based on its own search of the
literature. "We did not find" means just that. It isn't proof that nobody has
done it before._

Most of ARO's individual parts are known, some of them for decades. We did not
find another published model that puts them together, or three of the specific
choices described above:

- two causal language model heads that share one learned displacement and use it
  with opposite signs,
- a reference frame built from contrasts of the vocabulary, which supplies both
  the displacements and the scalar input,
- a text model whose output stays the same under every similarity transformation
  of its vocabulary while its other weights stay fixed.

### Displacements as relationships

The idea that a relationship is an offset between points is well established.
[Mikolov et al.](https://arxiv.org/abs/1301.3781) (2013) solved word analogies
by adding and subtracting word vectors.
[TransE](https://proceedings.neurips.cc/paper/2013/hash/1cecc7a77928ca8133fa24680a88d2f9-Abstract.html)
(2013) learns one vector per relationship in a knowledge graph, so that a
subject plus the vector lands near the object. It uses the same vector to rank
candidates in both directions.

Our shifted distance is older still. The slide-vector model of
[Zielman and Heiser](https://doi.org/10.1007/BF02294474) (1993) represents
asymmetric data by adding one shared displacement to the difference between two
points before measuring its length. We could not get the full paper, and rely on
its abstract and the formula in the first author's software manual. The reversal
identity and the split into proximity and orientation follow from that formula
in a line or two.

The displacement has also been used in attention:

- **Both signs**: [Zhang, Winn and Tomioka](https://arxiv.org/abs/1611.02266)
  (2016) attend over stored entities with a Gaussian centered at the subject
  plus a learned displacement. In one variant, the inverse relationship is the
  same Gaussian with the displacement negated. They look up entities in a
  knowledge base, and negate the displacement only after training.
- **Self-attention heads**:
  [Cordonnier, Loukas and Jaggi](https://arxiv.org/abs/1911.03584) (2019) give
  each head a learned displacement $\Delta$ and the score
  $-\alpha\lVert(k-q)-\Delta\rVert^2$. Here $k$ and $q$ are pixel positions in
  an image, and no two heads are tied together.
- **Tied heads**: [Sidharth S S](https://arxiv.org/abs/2611.38680) (2026) reuses
  one head's query projection as another's key projection. With two heads, the
  raw scores are transposes of one another, as ours are. There is no
  displacement or distance.

There's also a simpler way to see what the pair computes. Within a row, we can
drop every term that doesn't depend on the candidate $j$. What is left of
$D_\pm^2(i,j)$ is

$$
\lVert U_j\rVert_F^2-2\langle U_i\pm r,U_j\rangle_F.
$$

So the geometric part of each head is attention with the same projection for
queries and keys, a penalty on large keys, and a learned bias of $+r$ or $-r$
added to the query. How much the two heads disagree about two candidates depends
on $r$ and the candidates. The current token affects it only through the scale
$\sigma_i$.

#### Evidence against constant displacements

[Berglund et al.](https://arxiv.org/abs/2309.12288) (2023) named the "reversal
curse", in which language models trained on "A is B" fail to learn "B is A".
Would a shared displacement help? The existing evidence is mixed:

- [Merullo, Eickhoff and Pavlick](https://arxiv.org/abs/2305.16130) (2023) found
  that language models answer some questions, including questions about
  capitals, by adding a vector.
- [Kim et al.](https://arxiv.org/abs/2509.21993) (2025) tested whether models
  store relationships as constant displacements. This failed for almost every
  relationship, even in models that had overcome the reversal curse. Matrices
  fit better, with the transpose giving the inverse.
- [RotatE](https://arxiv.org/abs/1902.10197) (2019) points out that a
  translation can represent a symmetric relationship, such as "is married to",
  only if it is zero.
- [Linzen](https://arxiv.org/abs/1606.07736) (2016) showed that much of the
  success of word analogies comes from words being near each other, rather than
  from the offset.

"Has capital" is close to a best case, because each country generally has one
capital. A single displacement can't place one subject exactly at several
different objects. Another approach to reversal, by
[Du](https://proceedings.mlr.press/v306/du26a.html) (2026), learns a reflection
instead of a translation. Applying it twice returns to the starting point.

### Attention from distances

[Kim, Papamakarios and Mnih](https://arxiv.org/abs/2006.04710) (2020) replaced
the dot product with squared Euclidean distance and tested it in a language
model. [Kundu et al.](https://arxiv.org/abs/2605.02144) (2026) use Gaussian
weights on distances without query or key projections. In
[Millidge et al.](https://arxiv.org/abs/2202.04557) (2022), swapping Euclidean
similarity into a small language model made relatively little difference.

#### The gap kernel

The algebraic gap kernel is a known function. Physicists
[Hansmann and Okamoto](https://arxiv.org/abs/cond-mat/9710306) (1997) weight
protein shapes by

$$
w(E)=\left(1+\beta\frac{E-E_{\min}}{m}\right)^{-m},
$$

which is ours with energy in place of squared distance and $m$ in place of $p$.
It is an example of a Tsallis $q$-exponential, with $q=1-1/p$.
[Da Costa and Modenesi](https://arxiv.org/abs/2608.02938) (2026) use the same
family to normalize attention on graphs, including the shift by the best score.
Their scores are not distances, and they learn $q$.

The closest use in a language model is
[Robust Filter Attention](https://arxiv.org/abs/2509.04154) (Racioppo, 2025),
which weights tokens by an inverse power of one plus a squared distance.
[McCarter](https://arxiv.org/abs/2310.18805) (2023) uses inverse distance
weights in small classifiers. Neither subtracts the smallest distance. We did
not find a language model that does so with a kernel like this one.

What does the subtraction accomplish? After normalization, the weights

$$
\left(1+\frac{\beta\widehat D_{ij}^2}{p}\right)^{-p}
\quad\text{and}\quad
\left(1+\frac{\beta_i'\Delta_{ij}}{p}\right)^{-p},
\qquad
\beta_i'=\frac{\beta}{1+\beta D_{\min,i}^2/p},
$$

are the same. Without the subtraction, a head gets less sharp as its nearest
match gets farther away. With it, the sharpness stays at $\beta$.

#### Combining distances, position and scale

- **Several scores in one head**: the invariant point attention in
  [AlphaFold2](https://doi.org/10.1038/s41586-021-03819-2) (Jumper et al., 2021)
  adds a scalar dot product, a pair term and a squared distance between points.
  The [Geometric Algebra Transformer](https://arxiv.org/abs/2305.18415) (Brehmer
  et al., 2023) also combines distances with scalar products.
- **The time penalty**: [KERPLE](https://arxiv.org/abs/2205.09921) (Chi et
  al., 2022) derives learned position penalties from a broad class of
  distance-like kernels. By our calculation, $t^2/(1+t/\tau)$ belongs to that
  class, though they don't test it. The same function smooths images in
  [CT reconstruction](https://doi.org/10.1118/1.2789499) (Thibault et al.,
  2007). We did not find it used for position in attention.
- **Statistics of the prefix**: [Conv-TasNet](https://arxiv.org/abs/1809.07454)
  (Luo and Mesgarani, 2018) and [Megalodon](https://arxiv.org/abs/2404.08801)
  (Ma et al., 2024) normalize activations by the running mean and variance. We
  did not find the running spread used as the scale of attention distances.
- **Distance moments**:
  [Principal Neighbourhood Aggregation](https://arxiv.org/abs/2004.05718) (Corso
  et al., 2020) passes along the mean and standard deviation of messages in a
  graph. We did not find the moments of attention distances used as features.

### Geometry that follows a change of coordinates

ARO's geometric stream draws on a large body of work, mostly about molecules and
three-dimensional shapes:

- **Channels of vectors**: [Vector Neurons](https://arxiv.org/abs/2104.12229)
  (Deng et al., 2021) introduced features that are lists of vectors, mixed only
  across channels. Their nonlinearity removes the part of $u$ that points
  against $k$. ARO uses the name for a different operation, with two smooth
  gates and a bounded length ratio. We did not find that exact formula
  elsewhere.
- **Vector and scalar streams**: [PaiNN](https://arxiv.org/abs/2102.03150)
  (Schütt, Unke and Gastegger, 2021) keeps both, and exchanges information
  through gates and inner products.
- **Weighted movements**: [EGNN](https://arxiv.org/abs/2102.09844) (Satorras,
  Hoogeboom and Welling, 2021) moves each point by a weighted sum of its
  displacements from other points.
  [Villar et al.](https://arxiv.org/abs/2106.06610) (2021) show in any number of
  dimensions that rotation-equivariant functions can be built from invariant
  scalars multiplying vectors.
- **Similarity transformations**:
  [Farina and Slade](https://arxiv.org/abs/2105.14058) (2021) and
  [Hendriks et al.](https://arxiv.org/abs/2404.17365) (2024) handle changes of
  scale along with rotations, reflections and translations in graph networks.
  [Wang, Chen and Zhu](https://arxiv.org/abs/2509.26631) (2025) do so for
  rotation, translation and scale in a transformer for three-dimensional shapes.

#### Frames built from the data

[Kaba et al.](https://arxiv.org/abs/2211.06489) (2022) describe how to express
an input in a frame computed from the input itself, run any network, and convert
the answer back. They use Gram-Schmidt, which like our QR decomposition gives a
frame that rotates with the data. [Lin et al.](https://arxiv.org/abs/2406.07598)
(2024) use QR directly and note that it needs full rank. These frames come from
each individual input. ARO's comes from the vocabulary, so every document shares
it.

This work also shows a limit on what the symmetry tells us. With $K=N$ and a
full-rank frame, the coordinates $(X_i-\mu_E)Q^\top/\sigma_E$ keep everything
about $X_i$ except the choice of coordinate system. An ordinary transformer that
received only those coordinates would have the same invariance. If ARO
generalizes better than other models, the invariance alone won't explain why.

### Language models with geometric states or outputs

The closest whole model we found is by
[Nunley](https://arxiv.org/abs/2602.18417) (2026). Each token is an orthogonal
matrix, which we can read as several points in one space. Attention and
prediction both use the inner product of matrices. For orthogonal matrices,
ranking by that product is the same as ranking by distance. Rotating all the
tokens and output matrices together leaves its predictions unchanged, by our own
calculation. It has no displacements, scalar stream or symmetry under
translation and scale.

[Yukhimchuk et al.](https://arxiv.org/abs/2606.16461) (2026) modify GPT-2 and
Llama so that rotating the embeddings leaves the model's behavior unchanged, as
long as the weights are rotated to match. In ARO, only the vocabulary moves.

Predicting tokens by distance is also known:

- [Harmonic loss](https://arxiv.org/abs/2502.01628) (Baek et al., 2025) sets the
  probability of a token proportional to $d_v^{-n}$, where $d_v$ is the distance
  to its embedding. They train a model the size of GPT-2 small with tied
  embeddings. ARO's readout matches this formula when $n=2p$ and its sharpness
  $\gamma$ equals $p/\min_u D_u^2$. ARO instead learns one $\gamma$ for all
  predictions.
- [RiLM](https://arxiv.org/abs/2609.10305) (Li, 2026) applies softmax to
  negative squared distances from tied embeddings, in a recurrent model without
  attention.
- [Gao et al.](https://arxiv.org/abs/1910.12554) (2019) compare output kernels
  in a recurrent language model, including both distances and inverse powers of
  distances.

### What the published results suggest

None of these experiments tests ARO's combination, but they give us some idea of
what to expect from its parts.

| Work         | What changed                | Result for the change | Baseline |
| ------------ | --------------------------- | --------------------: | -------: |
| Nunley       | Matrix-valued tokens        |  1.614 bits/character |    1.664 |
| Kundu et al. | Gaussian distance attention |       0.819 bits/byte |    0.788 |
| Baek et al.  | Inverse-power readout       |            3.146 loss |    3.159 |
| Gao et al.   | Distance readout            |       46.8 perplexity |     46.8 |
| Gao et al.   | Inverse-power readout       |      103.0 perplexity |     46.8 |

Lower is better in every row, and each row uses its own data and models. Nunley
reports a single run of a model with about 100,000 parameters. Kundu et al. use
0.42 times as many parameters as their baseline. Baek et al. use different
learning rates for the two models.

Most of the differences are small. The exception is the inverse-power readout of
Gao et al., which did far worse. Their kernel is $1/(1+\lVert W_v-h\rVert^p)$,
with an outer exponent of one and no subtraction of the minimum. Baek et al.
succeeded with a much steeper power, so the exponent and scale of a heavy-tailed
readout may matter a great deal.
