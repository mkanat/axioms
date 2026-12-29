# The Mathematics of the Axiomatic Relational Observer

The model in `src/aro` is called the **Axiomatic Relational Observer (ARO)**.
Its central idea is that language can be modeled as relationships between points
in a learned Euclidean space, with the neural network explicitly operating on
the geometry of those relationships.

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
