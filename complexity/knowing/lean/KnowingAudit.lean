import Knowing
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean Knowing ComplexityTheory

-- The right side of each theorem must be about the decision on complete tapes.
example (s : List Bool) : Book.necessary s = true ↔ ∃ f : Computability.ThreeSATInstance,
    Book.write f = s ∧ forced f.clauses (fun _ => none) :=
  Book.necessary_spec s

example : P = NP ↔ Book.necessary ∈ P := Book.forced_iff_p
example : NP = coNP ↔ Book.necessary ∈ NP := Book.short_iff
example : Book.counter ∈ NP := Book.verifier
example : ComparableSAT <-> P = NP := comparable_iff
example : LogComparable Book.counter ↔ P = NP := log_comparable_iff
example : FPparallel = FPlog ↔ P = NP := parallel_eq_log_iff
example : LT1 Book.counter ↔ P = NP := lt1_iff
example : WalshComparable Book.counter ↔ P = NP := walsh_iff
example : PairScores Book.counter ↔ P = NP := pairs_iff
example : KernelTest Book.counter ↔ P = NP := kernel_iff
example : SparseVote Book.counter ↔ P = NP := vote_iff
example : MajoritySparse Book.counter ↔ P = NP := majority_iff
example : DisjunctiveSparse Book.counter ↔ P = NP := disjunctive_iff
example : PrintedTests Book.counter ↔ P = NP := printed_iff
example : ListsAnswers Book.counter ↔ P = NP := lists_answers_iff
example : (∃ A, PSelective A ∧ TruthTable Book.counter A) ↔ P = NP := selective_iff
example : (∃ A, BoundedApprox A ∧ TruthTable Book.counter A) ↔ P = NP := bounded_iff

example (g : ℕ → ℕ) (t : Fast.E Fast.unary g) (h : SuperLog g) :
    FPparallelUpTo g ⊆ FPlog ↔ P = NP := superlog_iff t h

example : ListsOutputs ↔ P = NP := outputs_iff
example : SingleYes Book.counter ↔ P = NP := single_yes_iff
example : ChosenParity Book.counter ↔ P = NP := parity_iff

example : PrintedParity Book.counter ↔ P = NP := printed_parity_iff
example : BatchParity Book.counter ↔ P = NP := batch_parity_iff

example : LossTest Book.counter ↔ P = NP := loss_test_iff
example : AcceptsSmallBias Book.counter ↔ P ≠ NP := accepted_iff

example : HardLists false Book.counter ↔ P ≠ NP := hard_tests_iff
example : HardLists true Book.counter ↔ NP ≠ coNP := hard_proofs_iff
example : HardAll false Book.counter ↔ P ≠ NP := all_tests_iff
example : HardAll true Book.counter ↔ NP ≠ coNP := all_proofs_iff
example : OneImplication false Book.counter ↔ P = NP := find_implication_iff
example : OneImplication true Book.counter ↔ NP = coNP := certify_implication_iff

example (m k b : ℕ) (hk : 0 < k) (room : b*m ≤ 2^k) :
    Feedback.BiasedAtMost b (Feedback.samples m k) :=
  Feedback.samples_bias m k b hk room

example {m b : ℕ → ℕ} (u : Fast.E Fast.unary m) (t : Fast.E Fast.unary b) :
    Fast.E Fast.unary (fun n => Feedback.samples (m n) (Feedback.lengthBits (m n) (b n))) :=
  (Feedback.fixedFamily u t).2.2.2.2.1

example {Y : Type} {D : Y → Type} [∀ i, Finite (D i)]
    (bad : ℕ → (∀ i, D i) → Prop) (uses : ∀ j, Layers.LocalEvent (bad j))
    (finite : ∀ s : Finset ℕ, ∃ (W : Type) (_ : Fintype W) (_ : Nonempty W)
      (draw : W → ∀ i, D i), ∀ j ∈ s, Layers.Experiment j (fun w => bad j (draw w))) :
    ∃ a, ∀ j, ¬bad j a :=
  Layers.simultaneous bad uses finite

example {V F G : Type} [Fintype V] [DecidableEq V] [Field F] [Fintype G] [DecidableEq G]
    {K : ℕ} (h : Deform.GridScheme V F G K) : Fintype.card V ^ 2 ≤ 663552 * K^3 :=
  Deform.cubic h

example {V F G : Type} [Fintype V] [DecidableEq V] [Field F] [Fintype G] [DecidableEq G]
    {K : ℕ} (h : Deform.PairScheme V F G K) : Fintype.card V ≤ 40*K+8 :=
  Deform.linear h

example : LogComparable FormulaSAT.sat ↔ P = NP := FormulaSAT.comparable_iff
example : LT1 FormulaSAT.sat ↔ P = NP := FormulaSAT.threshold_iff
example (w : List Bool) : FormulaSAT.sat w = true ↔
    ∃ f : Computability.ThreeSATInstance, Computability.encodeThreeSAT f = w ∧ f.IsSatisfiable :=
  FormulaSAT.spec w



open Isolation in
example {q d : ℕ} (v : Table (d*2^1) (Tag q)) (x y z : Tag d) (i : Fin d) (j : Fin q) :
    let g := fun t => block (bits d) v t i j
    g (fun a => (x a ^^ y a) ^^ z a) = ((g x ^^ g y) ^^ g z) :=
  binary_affine v x y z i j

open Isolation in
example {g : ℕ → ℕ} (reg : Regular g) (fast : SmallIterate g) (e : ℕ) :
    ∃ j N : ℕ, ∀ x ≥ N, (jump g e)^[j] x ≤ Nat.log 2 x + 1 :=
  terminal reg fast e

open Isolation in
example {g : ℕ → ℕ} (reg : Regular g) (slow : ¬SmallIterate g) (h a N : ℕ) :
    ∃ n ≥ N, (Nat.log 2 n+2)^a < Layers.cutoff g n h :=
  room reg slow h a N

open Advice Patterns in
example {X : Type} [Fintype X] {k : ℕ}
    (R : Rules X) (c : Finset X) (pos : 0 < k)
    (ok : Covers R k) (same : Uniform R k) (legal : Allowed R Finset.univ c) :
    ∃ p : Program X (12*k), p.Fits ∧ ∀ x b, p.check R x b ↔ (x ∈ c ↔ b) :=
  common_advice R c pos ok same legal

open Advice Patterns in
example {X A : Type} [Fintype X] [Fintype A] {d : ℕ}
    (short : Fintype.card A < (small (Finset.univ : Finset X) d).card)
    (read : A → X → Prop) :
    ∃ c : Finset X, Allowed (few X d) Finset.univ c ∧ ∀ a, ¬∀ x, (x ∈ c ↔ read a x) :=
  insufficient short read

open Routing in
example {n m r q k u : ℕ} [NeZero n] [NeZero r] {J X : Type} [Fintype J] [DecidableEq J] [Nonempty J]
    [Fintype X] [Nonempty X] {R L : ℕ} {D W : ℝ}
    {S : Finset (Fin q)} {b : Fin n} {V : S → Test (Fin n)}
    {C : Finset (Fin r → Bool)}
    {x y : S → X → Fin n → Bool}
    (hm : 0 < m) (size : m*q ≤ r)
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t z, V t (x t z) (y t z))
    (sound : ∀ t, Sound (V t) (rot (residue n (m*t.val.val)+b)) k)
    (half : 2*(k+u) < n) (room : 4*n^2 ≤ Fintype.card J * u^2)
    (strong : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → k+u < n/r * mismatch x y)
    (stable : ∀ t : Fin q, Preserves C (off m r t))
    (enough : 2 * (2^n)^Fintype.card J * L ≤ C.card * Fintype.card X^Fintype.card J)
    (hl : 0 < L) (hp : 0 < D)
    (supply : Budget V (fun t => rot (residue n (m*t.val.val)+b))
      (fun t => off m r t.val) rot J u C (repeatTo n) D W R) :
    S.card * (D * Real.log L - W) ≤ 2 * D * r * R * Real.log 2 :=
  cyclic_bound hm size inj ok sound half room strong stable enough hl hp supply

open Routing in
example {n h q m k u : ℕ} [NeZero n] [NeZero h] [NeZero q] [NeZero m]
    {J X : Type} [Fintype J] [DecidableEq J] [Nonempty J]
    [Fintype X] [Nonempty X] {R L : ℕ} {D W : ℝ}
    {S : Finset (Fin q)} {b : Fin n} {V : S → Test (Fin n)}
    {C : Finset (Slot q m → Bool)}
    {x y : S → X → Fin n → Bool}
    (fits : h*q ≤ n)
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t z, V t (x t z) (y t z))
    (sound : ∀ t, Sound (V t) (rot (amount fits t.val+b)) k)
    (half : 2*(k+u) < n) (room : 4*n^2 ≤ Fintype.card J * u^2)
    (strong : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → k+u < h/m * mismatch x y)
    (stable : ∀ t : Fin q, Preserves C (layer m t))
    (enough : 2 * (2^n)^Fintype.card J * L ≤ C.card * Fintype.card X^Fintype.card J)
    (hl : 0 < L) (hp : 0 < D)
    (supply : Budget V (fun t => rot (amount fits t.val+b))
      (fun t => layer m t.val) rot J u C (tile n h) D W R) :
    S.card * (D * Real.log L - W) ≤ 2 * D * (q*m : ℕ) * R * Real.log 2 :=
  batch_bound fits inj ok sound half room strong stable enough hl hp supply

open Routing in
example {n h q m : ℕ} [NeZero n] [NeZero h] [NeZero q] [NeZero m] {u d ℓ H : ℕ} {γ : ℝ} {J X : Type} [Fintype J] [DecidableEq J] [Nonempty J]
    [Fintype X] [Nonempty X] {R L : ℕ} {D W : ℝ}
    {S : Finset (Fin q)} {b : Fin n} {V : S → Test (Fin n)}
    {C : Finset (Slot q m → Bool)}
    {x y : S → X → Fin n → Bool}
    (fits : h*q ≤ n)
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t z, V t (x t z) (y t z))
    (close : ∀ t z, rate (move (rot (amount fits t.val+b)) (x t z)) (y t z) ≤ γ)
    (few : ∀ t, (pairs (V t)).card ≤ H)
    (room : 4*n^2 ≤ Fintype.card J * u^2)
    (half : 0 ≤ 1-2*γ)
    (strong : 2*(u:ℝ) < ((h/m * d : ℕ) : ℝ) * (1-2*γ))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (stable : ∀ t : Fin q, Preserves C (layer m t))
    (enough : sparse_room (q*m) d ℓ L (2^n) (Fintype.card J) C.card (Fintype.card X) H)
    (hl : 0 < L) (hp : 0 < D)
    (supply : SparseBudget V (fun t => rot (amount fits t.val+b))
      (fun t => layer m t.val) rot J γ u C (tile n h) D W R) :
    S.card * (D * Real.log L - W) ≤ 2 * D * (q*m : ℕ) * R * Real.log 2 :=
  noisy_batch fits inj ok close few room half strong apart stable enough hl hp supply

open Routing in
example {n h q m P : ℕ} [NeZero n] [NeZero h] [NeZero q] [NeZero m] {γ : ℝ}
    {u d ℓ M U W K Q j A : ℕ} {Y : Outputs}
    {J : Type} [Fintype J] [DecidableEq J] [Nonempty J]
    {R L : ℕ} {D Z : ℝ}
    {S : Finset (Fin q)} {b : Fin n} {C : Finset (Slot q m → Bool)}
    (fits : h*q ≤ n)
    (few : ∀ x v, (Y x v).card ≤ Q) (pos : 0 < M) (size : M = U*2^n*W)
    (which : 2^j = U ∨ 2^j = U*M)
    (dense : U*W*K ≤ total_hits M j n Y)
    (parameters : ∀ t : S, let s := (amount fits t.val+b).val
      (s : ℝ) ≤ γ*n ∧ ∃ F, M = 2^s*(2^A*F) ∧
        collision_room (2^n) M (2^s) (2^A*F) F (P*(2^s*2^A)) K)
    (room : 4*n^2 ≤ Fintype.card J * u^2)
    (half : 0 ≤ 1-2*γ)
    (strong : 2*(u:ℝ) < ((h/m * d : ℕ) : ℝ) * (1-2*γ))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (stable : ∀ t : Fin q, Preserves C (layer m t))
    (enough : sparse_room (q*m) d ℓ L (2^n) (Fintype.card J) C.card (P+1) (4*2^n*Q^4))
    (hl : 0 < L) (hp : 0 < D)
    (supply : ∀ a, (∀ i, rectangle n U a i < M) → ∀ v c e : S → ℕ,
      SparseBudget (fun t => fourTest n Y (rectangle n U a)
        (2^(amount fits t.val+b).val) (v t) (c t) (e t)) (fun t => rot (amount fits t.val+b))
        (fun t => layer m t.val) rot J γ u C (tile n h) D Z R) :
    S.card * (D * Real.log L - Z) ≤ 2 * D * (q*m : ℕ) * R * Real.log 2 :=
  product_bound fits few pos size which dense parameters room half strong apart stable enough hl hp supply

open Routing in
example {R T B k Q G : ℕ} [NeZero R] {Y : WindowOracle R}
    {p : Polynomial ℤ} (h : Y.Sample p T B k Q G) (v : Fin R) :
    ∃ rel, Y.Constructed p T B k v rel ∧ Performance
      (maskedProduct v rel) (multBy R v.val) G (WindowOracle.mass R Q k * 3) :=
  WindowOracle.any_multiplier h v

open Routing in
example {q R : ℕ} [NeZero R] [NeZero q] {K : Type} [Field K] {P : FieldPacking K R}
    (ok : P.Fits q q) (big : P.Fits 1 (q*q)) {τ : K} (nz : τ ≠ 0)
    (root : IsPrimitiveRoot ((τ^2)^q) q) (pq : (q:K) ≠ 0) (A : Fin q → Fin q → K) :
    P.finalRow τ (multBy R (P.lastKey τ q).val (P.repack τ q
      (multBy R (P.firstKey τ q).val (P.firstWord τ A)))) = Function.swap A :=
  P.transpose_products ok big nz root pq A

example (q k : ℕ → ℕ) (fq : Fast.E Fast.unary q) (fk : Fast.E Fast.unary k)
    (small : Fast.Sized Fast.unary (fun n => (q n + k n).choose (k n))) :
    Probes.Via FormulaSAT.sat q k ↔ P = NP := Probes.sat_iff fq fk small

example : Probes.LogTables FormulaSAT.sat ↔ P = NP := Probes.sat_log_iff

example (q k : ℕ → ℕ) (hq : Fast.E Fast.unary q) (hk : Fast.E Fast.unary k)
    (le : ∀ n, k n ≤ q n) (few : Fast.Sized Fast.unary fun n => Probes.volume (q n) (k n)) :
    Probes.Via FormulaSAT.sat q k ↔ P = NP := Probes.sat_volume_iff hq hk le few

example (d : ℕ) :
    ∃ C N : ℕ, ∀ n s b : ℕ, N ≤ n → s ≤ n^d → Packing.solves n ((n+1)/2) s b →
      2 * Nat.log 2 n < b + 2*Packing.digits (Packing.digits n) +
        2*Packing.digits (Packing.digits (Packing.digits n)) + C :=
  Packing.half_negations d

example (d : ℕ) :
    ∃ C N : ℕ, ∀ n s b z : ℕ, ∀ u v : ℝ, N ≤ n → s ≤ n^d → z ≤ n^d →
      1 ≤ (z:ℝ)*(u-v) → Packing.solvesRandom n ((n+1)/2) s b u v →
      2 * Nat.log 2 n < b + Nat.log 2 z + 2*Packing.digits (Packing.digits n) +
        2*Packing.digits (Packing.digits (Packing.digits n)) + C :=
  Packing.random_half d

example {n s t : ℕ} (large : 2 ≤ n) (range : t+2 ≤ n)
    (fits : 2^84 * ((t+2)*Packing.digits n)^3 ≤ n^2)
    (solve : Packing.solves n ((n+1)/2) s 0) : 2^t < s :=
  Packing.Split.monotone_half large range fits solve

open Cslib.Circuits.Monotone.RealWPluck Packing Packing.Split in
example {n k l : ℕ} (big : 10 ≤ l) (m : CellMap (Cells l) n)
    (correct : m.realizes k containsGraph) : hrCol 2 l * hrQ 2 l * l ≤ 8*n^2 :=
  vertex_bound big m correct

open Packing Packing.Split in
example {n s t : ℕ} {p q : ℝ} (large : 2 ≤ n) (range : t+2 ≤ n)
    (fits : 2^84 * ((t+2)*digits n)^3 ≤ n^2)
    (solve : solvesReal n ((n+1)/2) s p q) (gap : 1 ≤ 3*(p-q)) : 2^t < s :=
  real_half large range fits solve gap

open Packing Packing.Smaller in
example {N n s : ℕ} {p q : ℝ} (gap : 1/4 < p-q)
    (solve : solvesWith N ((N+1)/2) n s p q) :
    N^2 ≤ 2^(64 * Nat.sqrt (digits N * (digits (digits N)+20))) *
      (n^2 * digits s + (digits s)^3) :=
  oracle_price gap solve

open Packing Packing.Smaller in
example {N n s : ℕ} (solve : exactWith N ((N+1)/2) n s) :
    N^2 ≤ 2^Packing.Smaller.overhead N * (n^2 * digits s + (digits s)^3) :=
  exact_price solve

open Packing Packing.Local in
example {l k s t : ℕ} {p q : ℝ} (hl : 10 ≤ l) (ht : 0 < t)
    (h : 8192*t*(l+k) ≤ l^2) (solve : onTable l k s p q) :
    (2:ℝ)^t * (p-q) ≤ 3*s+2 :=
  table_gap hl ht h solve

open Packing Packing.Local in
example {N k s : ℕ} {p q : ℝ} (gap : 1 ≤ 3*(p-q))
    (solve : onClique N ((N+1)/2) k s p q) :
    N^4 < 2^252*(digits s*(digits s+k))^3 * (digits N)^6 :=
  Packing.Local.price gap solve

open Packing Packing.Local in
example {n s b : ℕ} {D : Set (Signal (Subsets n))} (code : Inversions.Code (bits n) s b D) :
    ∃ A B, Local.Gates 2 (terminals n) n A ∧ total Finset.univ ∈ A ∧
      Local.Gates 2 (insert (drop (total Finset.univ)) A) (2*n+2*(s-b)) B ∧ ∀ u ∈ D, both B u :=
  simulate code

example (reduction : RoundProof.LogProbes FormulaSAT.sat) : NP = coNP :=
  RoundProof.sat reduction

example {q k : ℕ → ℕ} (via : Probes.Via FormulaSAT.sat q k)
    (count : Fast.E Fast.unary q) (size : Fast.Sized Fast.unary k)
    (few : ∃ c, ∀ n, q n ≤ c * logWidth n) : NP = coNP :=
  RoundProof.sat (RoundProof.via_log via count size few)

open Capacity in
example (q k : ℕ) :
    ∃ n, Attain q k n ∧ effort q k ≤ n + 11*layer q k ∧
      ∀ m, Attain q k m → m ≤ effort q k + 62*layer q k := sharp q k

open Capacity in
example (q k : ℕ) :
    ∃ n, Printed q k n ∧ layer q k + q*bits k ≤ n + q*(q+3) ∧
      ∀ m, Printed q k m → m ≤ layer q k + q*bits k + q*(2*q+13) := parallel q k

open Capacity in
example : ¬ Attain 10 10240 (Fintype.card (Message 10 10)) :=
  too_many (by have h : bits 10240 ≤ 14 := Nat.clog_le_of_le_pow (by decide); omega)

open scoped Classical in
open RowSearch in
example (X I A Y : Type) [Fintype X] [Fintype I] [Fintype A] [Nonempty A] [Fintype Y]
    (read : (X × I → A) → (Y × I → A)) (ask : (Y × I → A) → Y → X)
    (fresh : ∀ u, Function.Injective (ask u))
    (trace : ∀ f y i, f (ask (read f) y,i) = read f (y,i))
    (q n l : ℕ) (width : Fintype.card I = q) (alphabet : Fintype.card A = 2^q)
    (large : 2 ≤ n) (room : q+2*n+2 ≤ n*n) (eq : 2*l + 4*n ≤ q) (le : 2*n ≤ l)
    (few : Fintype.card Y ≤ 2^(q*(l-2*n))) :
    chance (fun f => ∃ L ≤ 2^(n*n), ∃ b, refutes (blocks (read f)) b L) ≤ 1/2^(n*n) :=
  hidden_rows read ask fresh trace width alphabet large room eq le few

open RowSearch in
example {I A J : Type} [Fintype I] [Fintype A] [Fintype J] (addr : J → Entry I A)
    (g : (J → Bool) → Bool) (more : Fintype.card I * Fintype.card A + 1 < Fintype.card J) :
    ∃ y, ¬∃ s : Board I A, ∀ i, lookup s (addr i) = rhs g y (basis i) :=
  unit_exclusion addr g more

open SparseParity in
example {q k : ℕ → ℕ} (hq : Fast.E Fast.unary q) (hk : Fast.E Fast.unary k)
    (cost : ∃ C, ∀ n, ((q n).sqrt+1)*logWidth (q n+k n) ≤ C*logWidth n) :
    Uses FormulaSAT.sat q k ↔ P = NP :=
  sat_price_iff hq hk cost

example : SparseParity.LogUse FormulaSAT.sat ↔ P = NP := SparseParity.sat_log_iff

open SparseParity in
example {g d : ℕ} (base : 2 ≤ g) (pos : 0 < d) :
    ∃ (v : Board (g^d)) (X : Fin (32*(g^d+1)) → Batch.Masks (g^d)),
      (∀ i, (v i).card ≤ (d+1)*(12*d)) ∧ Feedback.BiasedAtMost 2 X ∧
      ∀ j, FitsOn v Finset.univ (64*g^2*((d+1)*(12*d))) (X j) := by
  obtain ⟨v,X,few,bias,all⟩ := linear_obstruction base pos
  rw [show 64*g^2*((d+1)*(12*d)) = toll g d*2 by unfold toll width; ring]
  exact ⟨v,X,few,bias,all⟩

open Encoder in
example {n b r : ℕ} {J H : Type} [Fintype J] [Fintype H] [Nonempty J] [Nonempty H]
    {v : SparseParity.Board n} {M : Hash.Bits n → Blocks.Word → Bool}
    {Y : Hash.Bits n → J → Bool} {q K : ℝ} (t : J × H → Encoder.Reader)
    (first : ∀ x y a, (∀ i, a ∈ v i → (i ∈ x ↔ i ∈ y)) → M x a = M y a)
    (dist : Distance Y 1) (err : avg (loss (target H Y) (output M t)) ≤ 1/64)
    (hb : 0 < b) (hr : 0 < r) (size : 2^(8*(b*r)) ≤ n)
    (pq : 0 < q) (pk : 0 < K) (ins : wires v ≤ q*n)
    (outs : avg (reads (observed M t)) ≤ K)
    (prod : 2^20*q*K ≤ (2:ℝ)^b*r^2*(b*r)) :
    (r:ℝ)^2 < 64*q ∧ (r:ℝ) < 512*K := by
  simpa only [one_mul] using adaptive_lower t first (by norm_num : (0:ℝ) < 1)
    dist (by simpa only [one_mul] using err) hb hr size pq pk ins outs (by simpa only [one_mul] using prod)

open Encoder in
example {n : ℕ} {J H : Type} [Fintype J] [Fintype H] [Nonempty J] [Nonempty H]
    {v : SparseParity.Board n} {M : Hash.Bits n → Blocks.Word → Bool}
    {Y : Hash.Bits n → J → Bool} {q K : ℝ} (trees : J × H → Encoder.Reader)
    (first : ∀ x y a, (∀ i, a ∈ v i → (i ∈ x ↔ i ∈ y)) → M x a = M y a)
    (dist : Distance Y 1) (err : avg (loss (target H Y) (output M trees)) ≤ 1/64)
    (hn : 2 ≤ n) (hq : 1 ≤ q) (hk : 1 ≤ K)
    (ins : wires v ≤ q*n) (outs : avg (reads (observed M trees)) ≤ K) :
    ∃ (a : SparseParity.Board n) (w : Fin (32*(n+1)) → Finset Blocks.Word),
      (∀ i, ((a i).card : ℝ) ≤ 2^41*q) ∧ (∀ j, ((w j).card : ℝ) ≤ 2^41*K) ∧
      Computes a w (middleXor a) (Encoder.encode a w) ∧ Distance (Encoder.encode a w) 1 ∧
      Feedback.BiasedAtMost 2 (sheet a w) :=
  replace_adaptive trees first dist err hn hq hk ins outs

open Comparison in
example {A : Type} {M : ℕ → Finset A} {ps : List ℕ} {n k : ℕ}
    (c : catalog M ps (Finset.range n)) (small : ∀ i < n, (M i).card ≤ k) :
    n ≤ min ((4*k+1)^Comparison.score ps) ((2*ps.sum+1)^k) :=
  Comparison.upper c small

open Comparison in
example {A : Type} {P : ℕ → Program A} {T : Finset A} {ps : List ℕ}
    {h k : ℕ} {V : ℕ → Prop} (ok : ∀ j < 2^h, (P j).fits ps) (small : T.card ≤ k)
    (answers : ∀ j < 2^h, ((P j).out T = true ↔ above V (2^h) j)) :
    (∃ x < 2^h, V x) ↔ ∃ x ∈ locate ps k h P, V x :=
  Comparison.search ok small answers

open Compression Computability Blocks Fast in
example {D : Word → Bool} {b : Bool} {R : Related} {f : Compression.Encoder}
    {a : ℕ → ℕ} (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f) (sep : Separates D b R f)
    (poly : Sized unary a) (c N : ℕ)
    (short : ∀ n ≥ N, ∃ t, 0 < t ∧ t ≤ a n ∧ ∀ l : List Word, l.length = t →
      l.Nodup → (∀ x ∈ l, x.length ≤ n) → Together R l → (∀ x ∈ l, D x = false) →
      (f l).length ≤ t*(c*logWidth n)) : NP = coNP :=
  Compression.logarithmic hard cl fast sep poly c N short

open Compression in
example {b : Bool} (h : Distills FormulaSAT.sat b) : NP = coNP := sat_distillation h

open Compression in
example {b : Bool} {Q : Set (List Bool)} {param : List Bool → ℕ}
    (cross : Crosses FormulaSAT.sat b Q param) (compress : Compressible Q param) :
    NP = coNP := sat_kernel cross compress

open Computability in
example (f : ThreeSATInstance → List Bool) (B : Set (List Bool))
    (fast : ComputableInPolyTime encodeThreeSAT id f)
    (correct : ∀ F, f F ∈ B ↔ F.IsSatisfiable) (K N : ℕ)
    (short : ∀ F : ThreeSATInstance, N ≤ F.numVars → ¬F.IsSatisfiable →
      (K+1)*(f F).length ≤ K*F.numVars.choose 3) : NP = coNP :=
  SATBits.sat_compression f B fast correct K N short

open Computability Blocks in
example {f : ThreeSATInstance → Word} (ne : NP ≠ coNP)
    (fast : ComputableInPolyTime encodeThreeSAT raw f)
    (ok : ∀ F G, f F = f G → (F.IsSatisfiable ↔ G.IsSatisfiable))
    (a N : ℕ) (ha : 1 ≤ a) :
    ∃ F : ThreeSATInstance, N ≤ F.numVars ∧ ¬F.IsSatisfiable ∧
      (F.numVars.choose 3 - (f F).length)^(2*a) ≤ 32^(2*a)*F.numVars^(5*a+1) :=
  SATBits.long_negative ne fast ok a N ha

open Computability in
example (f : CliqueInstance → List Bool) (B : Set (List Bool))
    (time : ComputableInPolyTime encodeClique id f)
    (correct : ∀ I, f I ∈ B ↔ I ∈ cliqueLanguage) (K N : ℕ)
    (short : ∀ I : CliqueInstance, N ≤ I.1.1 → I ∉ cliqueLanguage → I.2 ≤ I.1.1 →
      I.1.1 ≤ I.2^2 → I.2^2 ≤ 9*I.1.1 →
      (K+1)*(f I).length ≤ K*I.1.1.choose 2) : NP = coNP :=
  CliqueBits.clique_compression f B time correct K N short

open Computability in
example (f : CliqueInstance → List Bool) (ne : NP ≠ coNP)
    (time : ComputableInPolyTime encodeClique id f)
    (ok : ∀ I J, f I = f J → (I ∈ cliqueLanguage ↔ J ∈ cliqueLanguage)) (N : ℕ) :
    ∃ I : CliqueInstance, N ≤ I.1.1 ∧ I ∉ cliqueLanguage ∧ I.2 ≤ I.1.1 ∧
      I.1.1 ≤ I.2^2 ∧ I.2^2 ≤ 9*I.1.1 ∧
      (I.1.1.choose 2 - (f I).length)^2 ≤ 100*I.1.1^3 :=
  CliqueBits.long_negative ne time ok N

open Computability Fast CliqueBits in
example {f : CliqueBits.Pack} {N : ℕ} {A : ListOut N}
    (fast : ComputableInPolyTime encodeClique id f)
    (ok : ∀ I J, f I = f J → (I ∈ cliqueLanguage ↔ J ∈ cliqueLanguage))
    (time : E (extra unary (Work N)) A)
    (win : ∀ n, ∀ q : Work N n, (∀ a, (q a).length ≤ n) →
      (∀ a, FormulaSAT.sat (q a) = false) → ¬separates f n q (A ⟨n,q⟩)) :
    P = NP :=
  CliqueBits.search_collapse fast ok time win

open scoped Classical in
open GraphCode.Parity Matrix in
example {V I : Type} [Fintype V] [Fintype I] {U T : Matrix V I F} {L : Matrix I V F}
    {b : V → Fin 5} (h : Rich b U) (left : L*U=1)
    (ok : Simple (Uᵀ*T)) (p : Setting b) :
    Fintype.card (Fiber b U T p) *
      2^(Fintype.card V * Fintype.card I + Fintype.card (Active b)) =
      2^((Fintype.card V).choose 2 + (Fintype.card I+1).choose 2) :=
  cells h left ok p

open GraphCode.Palette in
example {q n a : ℕ} (hq : 0 < q) (hn : 5*q ≤ n) (ha : q ≤ 3*a) :
    2^q * charge q n ^ 2 ≤ (8^a * q^n)^2 := small_loss hq hn ha

open GraphCode.Gap in
example {X w N : ℕ} (low : 1 ≤ X) (small : 4 * (X+w)^w ≤ N)
    (S : Finset ℕ) (range : ∀ a ∈ S, X ≤ a ∧ a ≤ X+w)
    (near : ∀ a ∈ S, ∃ r, Near N a.factorial (2^r)) : S.card ≤ 2 :=
  at_most_two low small S range near

open PublicFilter in
example {X Y Ω Ψ A : Type} [Fintype X] [Fintype Ω] [Fintype Ψ] [Fintype A] {p : ℕ}
    (F : ∀ j : Fin p, Screen X Ω (2^j.val))
    (H : ∀ j : Fin p, Screen Y Ψ (2^(p-(j.val+1))))
    (S : Finset X) (g : A → X → Y) (size : S.card = 2^p) (pos : 0 < p)
    (B : A → Finset X) :
    (pool (fun a => shared (g a) S)).card * Fintype.card (Ψ × Ω × Ω) ≤
      16*p*S.card * (pool (fun a => found F H (g a) S)).card ∧
    S.card * (pool (fun a => exposed F H (g a) (B a))).card ≤
      4*p*(pool B).card * Fintype.card (Ψ × Ω × Ω) :=
  ⟨mixed_hit F H S g size pos,mixed_error F H S g size B⟩

open CircuitBanks CliqueBits Blocks Fast Computability in
example {X I : Type} [Fintype X] [Fintype I] [Code (X ⊕ Key I Symbol)]
    {q : Jobs (I × Fin 5)} {n m h : ℕ}
    {a : Rooms X (Work I n m)} {E : X → X → Prop} {c : X → I → Symbol} {x y : X}
    (law : Local a E (pad (checks q) m)) (small : Small a E h)
    (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (ne : x ≠ y) (room : ∃ b, covered a E x y b)
    (len : ∀ t, (q t).length ≤ n)
    (one : ∀ i j b, FormulaSAT.sat (q ((i,j),b)) = true ↔
       b = observe (words c x y i) j) :
    challenge a E c q ∈ cliqueLanguage ↔ E x y ∧ E y x :=
  edge_answer law small sep many ne room len one

open CircuitBanks PublicFilter in
example (u : ℕ) (pos : 0 < u) :
    ∃ w : Fin (64*u) → Draw (Fin u) CircuitBanks.Symbol,
      separating (fun x i => affine (x : Finset (Fin u)) (w i)) (4*u) :=
  affine_code u pos

open CircuitBanks CliqueBits Blocks Fast Computability in
example {X I : Type} [Fintype X] [Fintype I] [Code (X ⊕ Key I Symbol)]
    {q : Jobs (I × Fin 5)} {n m u b s : ℕ}
    {a : Rooms X (Work I n m ⊕ Stock u b)} {E : X → X → Prop} {c : X → I → Symbol}
    {x y : X} (ok : Certified a E c q s)
    (ne : x ≠ y) (room : ∃ k, accessible a E x y k)
    (one : ∀ i j f, FormulaSAT.sat (q ((i,j),f)) = true ↔
       f = observe (words c x y i) j) :
    largeQuery a E c q ∈ cliqueLanguage ↔ E x y ∧ E y x :=
  large_answer ok ne room one

open GuardProfile.View in
example {X B I Z : Type} [Fintype X] [LinearOrder X] [Fintype I]
    {k d : ℕ} {A : Z → PairView X B I} {S : Finset Z}
    (good : Family A S k d) (rank : Finset I → ℕ)
    (sorted : ∀ z ∈ S, StrictMono (fun x => rank ((A z false).tag (.inl x))))
    {u v : Z} (hu : u ∈ S) (hv : v ∈ S)
    (equal : ∀ m L, (A u m).profile k L ↔ (A v m).profile k L) : u = v :=
  good.injective rank sorted hu hv equal

open GuardProfile CliqueBits Blocks Fast Computability in
example {m : ℕ → ℕ} {f : Pack} (clk : E unary (fun n => GuardProfile.Width (m n)))
    (few : Sized unary (fun n => 2^GuardProfile.Width (m n))) (ok : agrees cliqueLanguage f) :
    (procedure true f m → NP = coNP) ∧ (procedure false f m → P = NP) :=
  ⟨GuardProfile.proof_collapse clk few ok,GuardProfile.search_collapse clk few ok⟩

open RetainedClique CircuitBanks in
example {I D P R X : Type} [Fintype I] [Fintype D] [Nonempty I] {k : ℕ}
    {U : Index D → X → X → Prop} {f : I → D → P → P}
    {g : I → D → P} {mark : Index D → X → I}
    (cap : ∀ t, Capped (U t) k) :
    Capped (RetainedClique.lift U f g mark R k) (amount I D k) :=
  lift_cap cap R

open SpectralCode in
example {V : Type*} [Fintype V] [Nonempty V] {x : V → ℝ}
    {A : V → V → ℝ} {L T : ℝ} (start : 0 ≤ T) (threshold : T ≤ L)
    (entries : ∀ i j, (A i j)^2 ≤ 1)
    (bound : ∀ z, 0 ≤ deficit A L z ∧ deficit A L z ≤ 2*L*square z)
    (len : square x = 3*(Fintype.card V : ℝ)/2)
    (near : deficit A L x ≤ square x) (room : 9*(Fintype.card V : ℝ) ≤ T^2) :
    ∃ s, T^2/300 - 58*T ≤ net A (rounded x s) := by
  obtain ⟨s,hs⟩ := exists_shift start threshold entries bound len near
  exact ⟨s,(margin _ _ room).trans hs⟩

open SpectralCode in
example {V : Type*} [Fintype V] [Nonempty V] {x : V → ℝ}
    {A : V → V → ℝ} {L T : ℝ} (start : 0 ≤ T) (threshold : T ≤ L)
    (entries : ∀ i j, (A i j)^2 ≤ 1)
    (bound : ∀ z, 0 ≤ deficit A L z ∧ deficit A L z ≤ 2*L*square z)
    (len : square x = 3*(Fintype.card V : ℝ)/2)
    (near : deficit A L x ≤ square x) (room : 9*(Fintype.card V : ℝ) ≤ T^2) :
    ∃ s, ∀ k, T^2/300 - 58*T ≤ saving x A s k := by
  obtain ⟨s,hs⟩ := SpectralCode.choose x start threshold entries bound len near
  exact ⟨s,fun k => (margin _ _ room).trans (hs k)⟩

open Unnamed in
example : (carries (Fin 100) 4425 ∧ ¬ carries (Fin 100) 4426) ∧
    (stores (Fin 100) 4426 ∧ ¬ stores (Fin 100) 4425) :=
  ⟨exact_message,exact_storage⟩

open Unnamed in
example : 2^4425 * Nat.factorial 100 ≤
    paths 16 initial * 2^(Nat.choose (100-16) 2) :=
  enough_with_edges

open Unnamed in
example : 2^280 * Nat.factorial 28 * 2^28 <
    2^378 * (2^28 - 378 * tiePrice 13 11 1) :=
  fits_twenty_eight

open Unnamed in
example (d r : ℕ) : History.ways d r ≤ 4 * 2^((r+1)*d) :=
  History.four d r

open Unnamed.FactorMasks GraphCode.Gap in
example {I : Type} {f p : I → ℕ} (h : DistinctPrimes f p)
    {x y : Finset I} {a b r s N : ℕ}
    (reduced : a * (∏ i ∈ y, f i) = b * (∏ i ∈ x, f i))
    (pos : 0 < a) (near : Near N (a*2^r) (b*2^s))
    (left : a ≤ N) (right : b ≤ N) : x = y :=
  separate f p h reduced pos near left right

open scoped Classical in
open Unnamed Unnamed.SwapCode in
example (V : Type) [Fintype V] (b : ℕ)
    (room : 4*b+2 ≤ Fintype.card V) (enough : 8 ≤ Fintype.card V)
    (fits : Fintype.card V^2 ≤ 2^b) :
    let n := Fintype.card V
    let a := 2^(n.choose 2) + n.choose 2 * 2^(n.choose 2 - (n-2))
    let u := Fintype.card (Shape V) * n.factorial
    a ≤ u ∧ u * 2^(5*b) ≤ a * 2^(5*b) + n^11 * 2^(n.choose 2) :=
  ⟨first_correction V,upper_correction V b room enough fits⟩

open Unnamed.SwapCode in
example (n k j t : ℕ) (early : j < k) (small : t ≤ 3) :
    reserve n k (j+1) t / 2^t + 2^(2*j+t) / 2^n * reserve n k (j+1) (t-1)
      ≤ reserve n k j t := reserve_step n k j t early small

open scoped Classical in
open RandomCode in
example {D I W : Type} [Fintype D] [Fintype I] [Nonempty I] [Fintype W]
    (g : D → I → Bool) (f : D → W) (s : Finset W) {ε B a c : ℝ}
    (h : Spread g ε B) (p : 0 < a) (e : ε ≤ a^2)
    (room : ((s.card:ℝ)+1)*B ≤ 2*a^2*Fintype.card D)
    (cheap : mass f sᶜ < (c-3*a)*Fintype.card D) :
    ∃ i, (2-c)*Fintype.card D < 2*(levels g f i:ℝ) :=
  many_levels h f s p e room cheap

open scoped BigOperators in
open RandomCode in
example {X Z R : Type} [Fintype X] [Fintype Z] [Fintype R] [Nonempty Z] [Nonempty R]
    (h : Z → R → X) (u : UniformOutput h) (F : X → ℝ) (G : Z → ℝ) :
    ((𝔼 x, F x) * (𝔼 z, G z))^2 ≤ 𝔼 z, 𝔼 r, F (dilute h z r)^2 * G z^2 :=
  diluted u F G

open PrefixProof in
example {p d a : ℕ} {V : Type} {large : 8*(d+2)^2+1 < p}
    {σ : V → Bool ⊕ Wire (family p d large)} {r : ↥(family p d large).rows}
    {menu : Finset ℕ} {enabled : ℕ → Bool} {F : ℕ → PrefixProof.Clause ℕ}
    {H pool : Finset (PrefixProof.Clause V)}
    (h : ∀ c ∈ H, Projects σ r menu enabled F c) (pi : ByTwo H pool ∅)
    (w : 3*a < p^d) (s : pool.card ≤ 2^a) :
    ∃ v : Bits, ∀ j ∈ menu, enabled j = true → TrueAt v (F j) :=
  short_implies_possible h pi w s

open WidthGame PrefixProof in
example {S V : Type} {G : WidthGame.Game S} {x : S} {p d k a : ℕ} (big : 10*(d+2)^2+1 < p)
    {r : Grid (d+2) (WidthGame.side p d)}
    {σ : V → Bool ⊕ Signal S (Grid (d+2) (WidthGame.side p d)) k}
    {H pool : Finset (PrefixProof.Clause V)}
    (h : ∀ c ∈ H, Fits σ G (options r) r x c) (pi : ByTwo H pool ∅)
    (small : (∀ c ∈ pool, c.card < p^d) ∨ (3*a < p^d ∧ pool.card ≤ 2^a)) :
    Forced G x := family_wins big h pi small

open WidthGame PrefixProof in
example {X S V : Type} [Fintype X] [DecidableEq X] {G : WidthGame.Game S}
    {root : X} {g : X → Finset X} {k w : ℕ} {x : S}
    {σ : V → Bool ⊕ Signal S X k} {H pool : Finset (PrefixProof.Clause V)}
    (deg : ∀ v, (g v).card ≤ 9) (stay : ∀ v, v ∈ g v) (ex : Grows g)
    (size : 10*(2*(9^34*w)+w) ≤ Fintype.card X) (pos : 1 ≤ w)
    (h : ∀ c ∈ H, Fits σ G (WidthGame.neighbors g root) root x c)
    (lose : ¬ Forced G x) (pi : ByTwo H pool ∅) :
    (∃ c ∈ pool, w ≤ c.card) ∧ 1 ≤ pool.card * (3/4:ℝ)^w :=
  bounded_cost deg stay ex size pos h lose pi

open ProofCode in
example {X Z : Type} [Fintype X] [Nonempty X] {f : X → Bool} {R : ProofCode.Rule X}
    {t r n : ℕ} (init : Valid R f) (domain : Fintype.card X ≤ 2^n)
    (len : 0 < t) (slack : 8*r ≤ t) (give : Z → ProofCode.Lists X t)
    (good : ∃ z, ∀ p, f ∘ p ∈ give z p ∧ (give z p).card ≤ 2^r)
    (x : X) (b : Bool) :
    f x = b ↔ ∃ (z : Z) (H : List (ProofCode.Context X t)), H.length = 4*(n+1) ∧
      Valid R (answer (give z) H) ∧ answer (give z) H x = b :=
  checked_table init domain len slack give good x b

open ProofCode in
example {V I T Y Z : Type} [DecidableEq V] {a b w : ℕ}
    (B : ReadBit V I T a w) {code : Finset (ProofCode.Line V) → Z} {accept : Set Z}
    (ok : Separates code accept a b) (gap : 3*b < w)
    {read : Y → T} {y : Y} (key : read y = B.key) (all : Function.Surjective read)
    {s t : T → Bool} (ne : s ≠ t) (collision : code (B.form s) = code (B.form t)) :
    (∃ z, s (read z) ≠ t (read z)) ∧ ∀ z, s (read z) ≠ t (read z) → z ≠ y :=
  wrong_label B ok gap key all ne collision

open ProofCode in
example {V : Type} [DecidableEq V] {F : ProofCode.Formula V}
    {T : Finset V} {b : Bool} {k : ℕ} (cases : UniformClauses F k)
    (size : T.card = k) (pos : 0 < k) :
    ProofCode.uniform T b ∈ F ↔ ∃ w, Proves (residual (query T b) F) ∅ w (2*k) :=
  query_iff cases size pos

open ProofCode in
example {V : Type} [DecidableEq V] {F G H : ProofCode.Formula V}
    {v d w n : ℕ} {σ : V → Option Bool} (s : Stores G F v d) (one : 1 ≤ d)
    (h : Proves (residual σ (F ∪ H)) ∅ w n) :
    Proves (residual σ (G ∪ H)) ∅ (max w v) (d*n) :=
  continued s one h

open scoped BigOperators in
open ProofCode in
example {X J : Type} [Fintype X] [Fintype J] [Nonempty X]
    (h : X → X → X → J → ℝ) (p : X → X → X → ℝ) (B : ℝ)
    (ok : ∀ a b c d, 3*(p a b c + p a b d + p a c d + p b c d) +
      4*correction (ProofCode.score h) a b c d ≤ 12*B) :
    (𝔼 a, 𝔼 b, 𝔼 c, p a b c) ≤ B := ProofCode.pair_bound h p B ok

open Provability Nat.Partrec in
example (P : Panel) (c : Code) :
    P.easy (event (halted c)) ↔ ¬∀ x, ∃ y, y ∈ Code.eval c x :=
  P.machine c

open Provability Nat.Partrec in
example (P : Panel) (L : Verified) (pr : Primrec L.machine) :
    PrimrecPred (event L.ready) ∧ ¬P.easy (event L.ready) ∧
      ∀ i lo, ∃ k ≥ lo, ∃ y ∈ Code.eval (L.machine i) k, ¬L.ready k y :=
  P.sparse L pr

open Provability Nat.Partrec in
example (S : Schedule) (c : Code)
    (start : ∀ i n, S.start i n ↔ i < completed (halted c) n)
    (bad : S.lateErrors) (patch : ∀ t, ∃ i, ∀ m < t, ¬S.fails i m) :
    S.solves ↔ ¬∀ x, ∃ y, y ∈ Code.eval c x :=
  delayed S c start bad patch

-- Ten roles with the minimum integral scale in the route budget.
example : CoreGap.Budget 10 1024 1 32768 10737418240 1310720 (2^60) 1 := by
  constructor <;> decide

-- An exact rate check for the small-clause support bound.
example (n : ℕ) (small : n ≤ 64) : (n:ℝ) * (3/4:ℝ)^19 < 1 := by
  exact PrefixProof.threshold (a:=6) (by decide) small

example {V : Type} [DecidableEq V] {n : ℕ} {ρ : V → ℕ}
    {z : Bool → ℕ → ProofCut.Lit V} {d : ProofCut.Edge n → Fin 3 → ProofCut.Lit V}
    (o : ProofCut.Order ρ z d) (pos : 0 < n) :
    ∃ s, ProofCut.Tree ρ (ProofCut.raw z d) s ∅ ∧ s.Nodup ∧
      (∀ r, r ∈ s) ∧ s.length = 8*n := o.read_once pos

example : ProofCut.Tree ProofCut.Port.rank ProofCut.Port.house
    ProofCut.Port.logbook (ProofCut.Port.signed [-1]) := ProofCut.Port.force

example : ProofCut.SavesAnswer → P = NP := ProofCut.collapse

example {X I V : Type} [Fintype X] [Fintype I] [DecidableEq X] [DecidableEq I]
    (S : X → Finset I) (F : X → I → ProofCut.Line V)
    (more : Fintype.card I < Fintype.card X)
    (single : ∀ x, ProofCut.Contradiction (F x) (S x)) :
    ∃ x, ∃ A : Finset X, x ∉ A ∧ A.card ≤ (S x).card ∧
      ProofCut.Contradiction (F x) (A.biUnion S) :=
  ProofCut.accidental S F more single

example {q r s : ℝ} (hq : 0 ≤ q) (hr : q < r) (hs : q < s) :
    MarkedOracle.guessZero q r s * ((r-q)/r) ≤ 1/2 - q/(r+s) :=
  (MarkedOracle.equal_error hq hr hs).2.2.2

example {I : Type} [Fintype I] (q : I → ℕ) {M : ℕ} {a : ℝ}
    (h : 0 < a) (cap : a * (M + (Fintype.card I : ℝ)) ≤ ∑ i, (q i : ℝ)) :
    M ≤ ∑ i, ⌊(q i : ℝ) / a⌋₊ := MarkedOracle.slots q h cap

example : MarkedOracle.safe 8 0 0 := MarkedOracle.start

example {active : ℕ → ℕ → Prop} (r : MarkedOracle.Priority.Run active)
    (i : ℕ) (often : ∀ k, ∃ n ≥ k, active i n) :
    ∃ t, i ∈ r.paid t := r.fair often

example {J : Type} [Fintype J] (S : Finset J) (p : Equiv.Perm J) (v : J → ℝ)
    (h : ∀ i ∉ S, p i = i) :
    MarkedOracle.Hybrid.gap v (v ∘ p) ^ 2 ≤ 4 * MarkedOracle.Hybrid.mass v S :=
  MarkedOracle.Hybrid.swap v p S h

open SparseQueries in
example {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {D N b T : ℝ} {P : R → Finset C} {k : ℕ} {B : Finset (R → C)}
    (hn : 0 < N) (hb : 0 < b) (ht : 0 < T) (load : D*b ≤ 12*k*T^2)
    (plan : Plan (2/N) k P (fun _ _ => 0) D B) :
    (B.card:ℝ) ≤ (66/(N*b/T^2))^k * ∏ i, ((P i).card:ℝ) :=
  sparse_tail hn hb ht load plan

open MarkedOracle SparseQueries in
example {J : Type} [Fintype J] {g : ℕ → Gate J}
    {x f b z : ℕ → J → Bool} {v u w h : ℕ → J → ℝ}
    {T : ℕ} {ε prob : ℝ} (ht : 1 ≤ T) (he : 0 < ε)
    (p : Forward (2*T) g x f u v) (q : Backward (2*T) g b w h)
    (both : ∀ t < 2*T, ∀ j, x t j ≠ z t j → x t j ≠ f t j ∧ x t j ≠ b t j)
    (reflection : dot (w (2*T)) (u (2*T)) = 1 - 2*prob)
    (small : lost (2*T) x f v + lost (2*T) x b h ≤ ε / (3*T)) :
    |prob - (1 - estimate (2*T) z f v h (w (2*T))) / 2| < ε :=
  acceptance ht he p q both reflection small

open SparseQueries in
example {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    [Nonempty C] {a : Word R C → Weights R C} {H : ℝ} {n : ℕ}
    (run : Online a n H) (z : R → Bool) (k : ℕ) :
    Plan (rate C) k (choices z) (fun _ _ => 0) (n*H) (restrict (choices z) (bad a n k)) :=
  run.tree z k

open SparseQueries Circuit in
example {J R C : Type} [Fintype J] [Fintype R] [Fintype C] [Nonempty C]
    [DecidableEq R] [DecidableEq C]
    (q : Circuit J) (L : Locations J R C) (T k : ℕ) (ε : ℝ)
    (ht : 1 ≤ T) (hk : 1 ≤ k) (he : 0 < ε) (z : R → Bool) :
    (∀ x, (∑ i, ((q.asks L T k ε x i).card:ℝ)) ≤ 24*k*(T:ℝ)^2/ε) ∧
    ((restrict (choices z) (q.failures L T k ε)).card:ℝ) ≤
      (66/((Fintype.card C:ℝ)*ε/(T:ℝ)^2))^k *
        ∏ i, (((choices z : Box R C) i).card:ℝ) :=
  ⟨(q.sparse L T k ε ht hk he).2.2.1,(q.sparse L T k ε ht hk he).2.2.2 z⟩

open SparseQueries MarkedOracle.Hybrid in
example {J R C : Type} [Fintype J] [Fintype R] [Fintype C] [Nonempty C]
    [DecidableEq R] [DecidableEq C]
    (q : Circuit J) (L : Locations J R C) (T k : ℕ) (ε : ℝ)
    (accept : J → Bool) (initial : mass q.start Finset.univ = 1)
    (ht : 1 ≤ T) (hk : 1 ≤ k) (he : 0 < ε) :
    Simulates (2*(2*T)) (3*T*k/ε) (24*k*(T:ℝ)^2/ε)
      ((66/((Fintype.card C:ℝ)*ε/(T:ℝ)^2))^k)
      (fun x y => |mass (q.forward (phases L x) T) (Circuit.yes accept) - y| < ε) ∧
    Simulates T (8*T*k/ε^2) (16*k*(T:ℝ)^2/ε^2)
      ((66/((Fintype.card C:ℝ)*ε^2/(T:ℝ)^2))^k)
      (fun x y => gap (q.forward (phases L x) T) y < ε) :=
  ⟨q.simulate_probability L T k ε accept initial ht hk he,q.simulate_state L T k ε ht hk he⟩

open scoped Classical in
open SparseQueries.Lower in
example {R C A : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {B : ℝ} {m k : ℕ} (out : (R → Option C) → A) (good : (R → Option C) → A → Prop)
    (hk : 1 ≤ k) (hb : 128 ≤ B) (low : B ≤ 16*m) (high : 8*m ≤ B)
    (size : Fintype.card R = 2*m*k) (wide : 256*B ≤ columns C)
    (reads : Reads out (k*B/16))
    (different : ∀ x S, S.card = k → ∀ y, good (old x) y → ¬good (moved x S) y) :
    (B/(32*columns C))^k * Fintype.card (R → Option C) ≤
      ((Finset.univ.filter fun x => ¬good x (out x)).card:ℝ) :=
  lower out good hk hb low high size wide reads different

open SparseQueries.Lower MarkedOracle.Hybrid in
example {R C : Type} [Fintype R] [Nonempty R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {j k : ℕ} {ε : ℝ} (he : 0 < ε) (small : ε ≤ 1/128) (hk : 1 ≤ k)
    (size : Fintype.card R = 2*⌊(↑(j+1:ℕ):ℝ)^2 / ε / 8⌋₊*k)
    (wide : 256*((↑(j+1:ℕ):ℝ)^2/ε) ≤ columns C)
    (out : (R → Option C) → ℝ) (reads : Reads out (k*((↑(j+1:ℕ):ℝ)^2/ε)/16)) :
    ((↑(j+1:ℕ):ℝ)^2/ε/(32*columns C))^k ≤
    fractionBad (fun x y => |mass (final j x) (success R) - y| < ε) out :=
  hard_probability he small hk size wide out reads

section UniversalOracleChecks
open MarkedOracle MarkedOracle.Cuts

example (P : Test) (c : Stamp) (i j : ℕ) :
    Reach P i j ↔ ∃ k, ∀ n ≥ k, label P c i n → label P c j n :=
  reach_iff_almost P c i j

example (G : ℕ → Rosser.Check) (X : ℕ → ℕ → Rosser.Check) (c : Stamp)
    (D : ℕ → ℕ → Prop) (m : ℕ) (ord : Prefix D m)
    (on : ∀ s < m, gateOn G s) (off : ¬gateOn G m)
    (switches : ∀ i j, i ≤ m → j ≤ m → (arcOn X i j ↔ D i j))
    (i j : ℕ) (hi : i ≤ m) (hj : j ≤ m) :
    Almost (mask G X c i) (mask G X c j) ↔ D i j :=
  diagram G X c ord on off switches i j hi hj

example (P N : ℕ → Prop) (ex : ∀ i, P i → ¬N i)
    (pos : ∀ p, P p → ∃ v : Rosser.View P N, Rosser.satisfies v)
    (neg : ∀ q, N q → ∃ v : Rosser.View P N, ¬Rosser.satisfies v) :
    (∀ p, ¬P p) ∧ (∀ q, ¬N q) ∧ Rosser.before P N :=
  Rosser.no_decisions ex pos neg

end UniversalOracleChecks

section BooleanOracleChecks
open MarkedOracle.Cells

example {G : ℕ → Test} {X : Word → Test} {m : ℕ} {B : Block m → Prop}
    (sel : Select G X B) (c : Clock) (D : Block m → Prop) :
    (∀ k, ∃ n ≥ k, D (cut m (row c (eligible G X) n))) ↔ ∃ u, B u ∧ D u :=
  recurrent sel c D

example {A : Type} [LinearOrder A] [Nonempty A] (r : A → Point)
    {m : ℕ} (U V : Block m → Prop) :
    (∃ k, ∀ n ≥ k, U (cut m (r n)) → V (cut m (r n))) ↔
      ∀ x, limit (cells r) x → U (cut m x) → V (cut m x) :=
  implication r U V

end BooleanOracleChecks

section QuantumAdviceChecks
open MarkedOracle MarkedOracle.Advice Matrix

example {W I X : Type} [Fintype W] [Fintype I] [Fintype X] [Nonempty X]
    {f : W → X → ℝ} {ρ e : ℝ} (d : Spread f ρ)
    (P : Matrix W I ℝ) (unit : ∀ w, ∑ i, (P w i)^2 = 1)
    (A : X → Matrix I I ℝ) (sym : ∀ x, (A x)ᵀ = A x)
    (ok : ∀ x, shrink (A x)) (pos : 0 ≤ e)
    (wins : ∀ w, e * Fintype.card X ≤ ∑ x, f w x * readout P (A x) w) :
    (e^2 - ρ) * Fintype.card W ≤ (Fintype.card I : ℝ) :=
  Advice.count d P unit A sym ok pos wins

end QuantumAdviceChecks

section AdvisedRunChecks
open MarkedOracle MarkedOracle.Advice Matrix

example {W I J X : Type} [Fintype W] [Fintype I] [Fintype J] [Fintype X] [Nonempty X]
    {P : Matrix W I ℝ} {q : ℕ} {f : W → X → ℝ} {ρ e : ℝ}
    (d : Spread f ρ) (unit : ∀ w, ∑ i, (P w i)^2 = 1)
    (A : X → Matrix I I ℝ) (sym : ∀ x, (A x)ᵀ = A x)
    (ok : ∀ x, shrink (A x)) (pos : 0 < e) (small : ρ < e^2)
    (r : X → Look.Run J P q) (empty : ∀ w x, 1 - 2 * (r x).ideal w = readout P (A x) w)
    (wins : ∀ w, 2*e * Fintype.card X ≤ ∑ x, f w x * (1 - 2 * (r x).actual w)) :
    (Fintype.card W:ℝ) ≤ Fintype.card I / (e^2 - ρ) + 8*(q:ℝ)^2*Fintype.card I/e :=
  Look.bound d unit A sym ok pos small r empty wins

end AdvisedRunChecks

section AffineAdviceChecks
open AffineAdvice Batch

example {r : ℕ} (a x : Masks (r+1)) (s : Bool) :
    (circuit x).probability (advice a s) (affine a s x) = 1 - AffineAdvice.error :=
  circuit_answer a x s

example {r d : ℕ} {J : Type} [Fintype J] [DecidableEq J]
    (D : Decoder r d J) {a : Masks (r+1)} {s : Bool} (h : passes D a s)
    {R : Operator (Register r)} (state : State R) :
    meanSuccess D R a s ≤ 1 - AffineAdvice.error :=
  defeats D h state

end AffineAdviceChecks

section OneThirdChecks
open AffineAdvice AffineAdvice.Three Batch

example (l : Row) (u : Wire) (x : X) (y : Y) :
    (measurement x y).success (state l u) (target l u x y) = 2/3 :=
  two_thirds l u x y

example {r : ℕ} (w : Key r) (s : Bool) (q : Masks (r+6)) :
    (Three.read q).success (store w s) (affine (slope w) s q) = 2/3 :=
  exact_probability w s q

example {r : ℕ} (B : Masks (r+6) → Readout (Space r)) :
    ∃ w : Key r, ∃ s, ∀ R, State R → accuracy B R (slope w) s ≤ 2/3 :=
  Three.hard B

end OneThirdChecks

-- These computations exercise both decisions and reject malformed strings.
open Book Computability in
example :
    counter (write satWitnessThreeSAT) = true ∧ necessary (write satWitnessThreeSAT) = false ∧
    counter (write unsatWitnessThreeSAT) = false ∧ necessary (write unsatWitnessThreeSAT) = true ∧
    counter [] = false ∧ necessary [] = false ∧
    counter [false, false] = true ∧ necessary [false, false] = false ∧
    counter [false, false, true] = false ∧ necessary [false, false, true] = false := by
  decide +kernel

-- Report the endpoint dependencies before checking the entire development.
run_cmd do
  for name in [
      ``Book.necessary_spec,
      ``Book.forced_iff_p,
      ``Book.short_iff,
      ``Book.complete,
      ``Fast.Small.list_unique,
      ``Fast.Point.restrict,
      ``Fast.Point.exists_bits,
      ``comparable_iff,
      ``log_comparable_iff,
      ``equal_of_comparable_hard,
      ``projections_iff,
      ``lists_answers_iff,
      ``parallel_simulation_iff,
      ``TruthTable.transport,
      ``BoundedApprox.lists,
      ``five,
      ``Table.cannot_fit,
      ``Fast.E.det,
      ``Fast.E.missing,
      ``LT1.printed,
      ``equal_of_lt1_hard,
      ``lt1_iff,
      ``pairs_iff,
      ``kernel_iff,
      ``vote_iff,
      ``majority_iff,
      ``disjunctive_iff,
      ``walsh_iff,
      ``equal_of_walsh_hard,
      ``equal_of_sparse_hard,
      ``superlog_iff,
      ``padded_iff,
      ``outputs_iff,
      ``pattern_iff,
      ``single_yes_iff,
      ``parity_iff,
      ``printed_parity_iff,
      ``batch_parity_iff,
      ``loss_test_iff,
      ``all_recurrences,
      ``Feedback.samples_bias,
      ``accepted_iff,
      ``RefutePattern.target,
      ``hard_recurrences,
      ``hard_tests_iff,
      ``hard_proofs_iff,
      ``all_tests_iff,
      ``all_proofs_iff,
      ``find_implication_iff,
      ``certify_implication_iff,
      ``Feedback.fixedFamily,
      ``Feedback.Cycle.realize,
      ``Fast.E.samples,
      ``Layers.Known.leaf,
      ``Layers.Computes.bound,
      ``Layers.Computes.lookup,
      ``Layers.Computes.pin,
      ``Layers.near_iff,
      ``Layers.near_size,
      ``Layers.one_length,
      ``Layers.simultaneous,
      ``Deform.deficit,
      ``Deform.displacement,
      ``Deform.grid,
      ``Deform.cubic,
      ``Deform.rowCode,
      ``Deform.ofAffine,
      ``Deform.quadratic,
      ``Deform.linear,
      ``FormulaSAT.spec,
      ``FormulaSAT.comparable_iff,
      ``FormulaSAT.five,
      ``FormulaSAT.threshold_iff,
      ``five_complete,
      ``threshold_complete,
      ``Marker.omitSheet,
      ``Marker.trace,
      ``Marker.transfer,
      ``Marker.noProtocol,
      ``Marker.gap,
      ``EmptyBlocks.residual,
      ``EmptyBlocks.Grid.count,
      ``Auxiliary.simultaneous,
      ``Auxiliary.forced_flat,
      ``Auxiliary.compare,
      ``Auxiliary.advised,
      ``Auxiliary.escape,
      ``Isolation.prefix_bound,
      ``Isolation.switch_eq,
      ``Isolation.hidden,
      ``Isolation.threshold,
      ``Isolation.binary_affine,
      ``Isolation.chunk_threshold,
      ``Isolation.all_scales,
      ``Isolation.decide_all,
      ``Layers.Charged.total,
      ``Layers.Bands.run,
      ``Layers.Survey.escape,
      ``Isolation.regular,
      ``Isolation.enough,
      ``Isolation.terminal,
      ``Isolation.room,
      ``Advice.two_samples,
      ``Advice.train,
      ``Advice.missed,
      ``Advice.many_complete,
      ``Advice.panel_majority,
      ``Advice.certify_eq,
      ``Advice.Table.size,
      ``Advice.Table.width,
      ``Advice.budget_le,
      ``Advice.common_advice,
      ``Advice.insufficient,
      ``Routing.branch,
      ``Routing.price_log,
      ``Routing.destinations,
      ``Routing.extract_matching,
      ``Routing.flat_sound,
      ``Routing.trials_sound,
      ``Routing.spread,
      ``Routing.many_matchings,
      ``Routing.shift_bound,
      ``Routing.sample_offsets,
      ``Routing.layout,
      ``Routing.cyclic_bound,
      ``Routing.two_choices,
      ``Routing.tile_distance,
      ``Routing.batch_bound,
      ``Routing.clear_slice,
      ``Routing.sample_pins,
      ``Routing.centers_close,
      ``Routing.count_correct,
      ``Routing.count_incorrect,
      ``Routing.sparse_after,
      ``Routing.sparse_bound,
      ``Routing.noisy_batch,
      ``Routing.fourth_power,
      ``Routing.difference_bound,
      ``Routing.common_slope,
      ``Routing.low_fibers,
      ``Routing.high_fibers,
      ``Routing.one_borrow,
      ``Routing.visible_bits,
      ``Routing.pair_limit,
      ``Routing.many_yes,
      ``Routing.product_to_shift,
      ``Routing.uniform_product,
      ``Routing.product_bound,
      ``Routing.mixed_ratio,
      ``Routing.common_step,
      ``Routing.find_cubes,
      ``Routing.best_line,
      ``Routing.signed_borrow,
      ``Routing.differences_cover,
      ``Routing.origin_cover,
      ``Routing.WindowOracle.table_exists,
      ``Routing.WindowOracle.any_multiplier,
      ``Routing.digit_of_product,
      ``Routing.translated_digit,
      ``Routing.products_from_rows,
      ``Routing.Performance.chain,
      ``Routing.Performance.retain,
      ``Routing.clean_matching,
      ``Routing.row_bound,
      ``Routing.two_transforms,
      ``Routing.chirp_row,
      ``Routing.packed_digit,
      ``Routing.packed_transform,
      ``Routing.FieldPacking.transpose_products,
      ``Routing.FieldPacking.two_product_price,
      ``Routing.read_shift,
      ``Routing.sampled_shift,
      ``Routing.polynomial_shift_bound,
      ``Routing.polynomial_row_bound,
      ``Probes.count_small,
      ``Probes.thin_sets,
      ``Probes.only_path,
      ``Probes.expanded,
      ``Probes.Atoms.kernel,
      ``Probes.probe_kernel,
      ``Probes.collapse,
      ``Probes.sat_iff,
      ``Probes.sat_log_iff,
      ``Probes.Local.collapse,
      ``Probes.limited_hits,
      ``Probes.both,
      ``Probes.fourth,
      ``Probes.sat_volume_iff,
      ``Packing.cost_copies,
      ``Packing.density,
      ``Packing.board_iff,
      ``Packing.table_eq,
      ``Packing.clique_cost,
      ``Packing.trade,
      ``Packing.slack_bound,
      ``Packing.half_negations,
      ``Packing.hardTrial,
      ``Packing.distribution_bound,
      ``Packing.random_bound,
      ``Packing.random_slack,
      ``Packing.random_half,
      ``Packing.Split.split_low,
      ``Packing.Split.half_plane,
      ``Packing.Split.whole,
      ``Packing.Split.projection,
      ``Packing.Split.cost,
      ``Packing.Split.cost_random,
      ``Packing.Split.price,
      ``Packing.Split.half_price,
      ``Packing.Split.monotone_half,
      ``Packing.Split.endpoint_count,
      ``Packing.Split.vertex_bound,
      ``Packing.Split.Rewire.equal,
      ``Packing.Split.cost_real_random,
      ``Packing.Split.real_half,
      ``Packing.Split.random_price,
      ``Packing.Smaller.all_covered,
      ``Packing.Smaller.peak.spread,
      ``Packing.Smaller.rare,
      ``Packing.Smaller.shorten_more,
      ``Packing.Smaller.joint,
      ``Packing.Smaller.all_local,
      ``Packing.Smaller.localKeys.combine,
      ``Packing.Smaller.replace_gate,
      ``Packing.Smaller.Network.track,
      ``Packing.Smaller.narrow_gap,
      ``Packing.Smaller.advantage,
      ``Packing.Smaller.table_advantage,
      ``Packing.Smaller.hierarchy,
      ``Packing.Smaller.Band.budget,
      ``Packing.Smaller.smaller_half,
      ``Packing.Smaller.oracle_price,
      ``Packing.Smaller.exact_price,
      ``Packing.Smaller.Network.connect,
      ``Packing.Smaller.Network.call,
      ``Packing.Local.weighted_hit,
      ``Packing.Local.core.conditional,
      ``Packing.Local.core_trigger,
      ``Packing.Local.rare_values,
      ``Packing.Local.average,
      ``Packing.Local.simultaneous,
      ``Packing.Local.long_failure,
      ``Packing.Local.quantile_bound,
      ``Packing.Local.replace,
      ``Packing.Local.Gates.bound,
      ``Packing.Local.calibrated,
      ``Packing.Local.dominate,
      ``Packing.Local.weak_table,
      ``Packing.Local.transfer,
      ``Packing.Local.graph_gap,
      ``Packing.Local.table_price,
      ``Packing.Local.price,
      ``Packing.Local.complements,
      ``Packing.Local.Gates.dual,
      ``Packing.Local.simulate,
      ``RoundProof.separate,
      ``RoundProof.slots,
      ``RoundProof.common,
      ``RoundProof.sound,
      ``RoundProof.supply,
      ``RoundProof.certificate,
      ``RoundProof.maps,
      ``RoundProof.cell_bound,
      ``RoundProof.label_test,
      ``RoundProof.local_reply,
      ``RoundProof.execute,
      ``RoundProof.treeReader,
      ``RoundProof.sep_cost,
      ``RoundProof.valid_cost,
      ``RoundProof.circuit_cost,
      ``RoundProof.single_query,
      ``RoundProof.compile,
      ``RoundProof.unique_label,
      ``RoundProof.fit,
      ``RoundProof.eliminate,
      ``RoundProof.lists,
      ``RoundProof.collapse,
      ``RoundProof.sat,
      ``Capacity.from_counts,
      ``Capacity.Tree.recover,
      ``Capacity.Tree.hit_bound,
      ``Capacity.Tree.restore,
      ``Capacity.record_count,
      ``Capacity.overhead_cap,
      ``Capacity.packets,
      ``Capacity.upper,
      ``Capacity.upper_general,
      ``Capacity.tight,
      ``Capacity.room_right,
      ``Capacity.combine_read,
      ``Capacity.actual,
      ``Capacity.additive,
      ``Capacity.tiny,
      ``Capacity.distinct_tests,
      ``Capacity.local_tests,
      ``Capacity.lighter,
      ``Capacity.outcomes,
      ``Capacity.high,
      ``Capacity.sparse_effort,
      ``Capacity.one_level,
      ``Capacity.lost,
      ``Capacity.set_scale,
      ``Capacity.accurate,
      ``Capacity.near,
      ``Capacity.sharp,
      ``Capacity.Parallel.universal,
      ``Capacity.raw_table,
      ``Capacity.parallel_upper,
      ``Capacity.all_predicates,
      ``Capacity.parallel,
      ``Capacity.block_parity,
      ``Capacity.too_many,
      ``Capacity.ten_queries,
      ``RowSearch.identical,
      ``RowSearch.collision,
      ``RowSearch.from_pair,
      ``RowSearch.somewhere,
      ``RowSearch.two_rows,
      ``RowSearch.dependence,
      ``RowSearch.witness,
      ``RowSearch.invalid,
      ``RowSearch.evaluation,
      ``RowSearch.independent,
      ``RowSearch.unit_exclusion,
      ``RowSearch.any_prefix,
      ``RowSearch.minimal,
      ``RowSearch.small,
      ``RowSearch.obstruction,
      ``RowSearch.chance_on,
      ``RowSearch.hit_clause,
      ``RowSearch.fix_row,
      ``RowSearch.still_live,
      ``RowSearch.no_short,
      ``RowSearch.copy_cost,
      ``RowSearch.has_copies,
      ``RowSearch.rare_failure,
      ``RowSearch.unlikely,
      ``RowSearch.transcript_bound,
      ``RowSearch.adaptive,
      ``RowSearch.within,
      ``RowSearch.failure_cost,
      ``RowSearch.hidden_rows,
      ``RowSearch.deduced,
      ``RowSearch.opposite,
      ``RowSearch.many_useful,
      ``RowSearch.draw_cost,
      ``RowSearch.birthday,
      ``RowSearch.find_short,
      ``SparseParity.small_top,
      ``SparseParity.one_light,
      ``SparseParity.winner,
      ``SparseParity.keeps,
      ``SparseParity.least_degree,
      ``SparseParity.ratio,
      ``SparseParity.thin_bound,
      ``SparseParity.cancellation,
      ``SparseParity.reduce_spec,
      ``SparseParity.rare,
      ``SparseParity.schedule_spec,
      ``SparseParity.infrequent,
      ``SparseParity.fits,
      ``SparseParity.many_odd,
      ``SparseParity.reject,
      ``SparseParity.winners_time,
      ``SparseParity.thin_time,
      ``SparseParity.cancel_time,
      ``SparseParity.accepts_time,
      ``SparseParity.large_bucket,
      ``SparseParity.screen_time,
      ``SparseParity.excludes,
      ``SparseParity.collapse,
      ``SparseParity.eliminate,
      ``SparseParity.sat_price_iff,
      ``SparseParity.sat_log_iff,
      ``SparseParity.count_missed,
      ``SparseParity.layer,
      ``SparseParity.layered_distance,
      ``SparseParity.realizable,
      ``SparseParity.low_bias,
      ``SparseParity.obstruction,
      ``SparseParity.sample_few,
      ``SparseParity.small_sample,
      ``SparseParity.linear_obstruction,
      ``SparseParity.upper_bound,
      ``Encoder.save_rows,
      ``Encoder.spare_messages,
      ``Encoder.collision,
      ``Encoder.too_close,
      ``Encoder.heavy_sum,
      ``Encoder.light_sum,
      ``Encoder.window_exists,
      ``Encoder.layers_lower,
      ``Encoder.boolean_lower,
      ``Encoder.xor_computes,
      ``Encoder.xor_distance,
      ``Encoder.from_columns,
      ``Encoder.cheap_collision,
      ``Encoder.variable_lower,
      ``Encoder.certificate_lower,
      ``Encoder.Reader.first,
      ``Encoder.adaptive_lower,
      ``Encoder.assemble,
      ``Encoder.avoid_masks,
      ``Encoder.depleted_count,
      ``Encoder.input_code,
      ``Encoder.rare_hit,
      ``Encoder.moment,
      ``Encoder.output_code,
      ``Encoder.dimensions,
      ``Encoder.profile_exists,
      ``Encoder.Profile.build,
      ``Encoder.Necessary.product,
      ``Encoder.threshold,
      ``Encoder.replace_boolean,
      ``Encoder.replace_adaptive,
      ``Comparison.score_prod,
      ``Comparison.merge,
      ``Comparison.reads.rank_bound,
      ``Comparison.ordered,
      ``Comparison.catalog.upper,
      ``Comparison.localize,
      ``Comparison.batch_search,
      ``Comparison.first_parity,
      ``Comparison.transition,
      ``Comparison.table_hit,
      ``Comparison.compares,
      ``Comparison.attainable,
      ``Comparison.Program.missed,
      ``Comparison.compile,
      ``Comparison.Program.charge,
      ``Comparison.Program.fits.steps_bound,
      ``Comparison.near_size,
      ``Comparison.sieve_bound,
      ``Comparison.survives,
      ``Comparison.all_cuts,
      ``Comparison.visit_bound,
      ``Comparison.locate_complete,
      ``Comparison.work_bound,
      ``Comparison.adjacent,
      ``Comparison.hidden_mark,
      ``Comparison.grow_size,
      ``Comparison.grow_complete,
      ``Comparison.two_lists,
      ``Comparison.Stair.join,
      ``Comparison.Stair.parallel,
      ``Comparison.binomial,
      ``Comparison.upper,
      ``Comparison.failed,
      ``Comparison.search,
      ``Comparison.feedback,
      ``Comparison.digit_feedback,
      ``Comparison.or_feedback,
      ``Comparison.four_queries,
      ``Compression.Pass.excludes,
      ``Compression.from_arrays,
      ``Compression.from_cube,
      ``Compression.Cover.accepts,
      ``Compression.read_evidence,
      ``Compression.check_cost,
      ``Compression.pull,
      ``Compression.refute_of_supply,
      ``Compression.collapse,
      ``Compression.collision_of_length,
      ``Compression.promise_compression,
      ``Compression.or_compression,
      ``Compression.and_compression,
      ``Compression.distillation,
      ``Compression.sat_distillation,
      ``Compression.saving,
      ``Compression.kernel,
      ``Compression.sat_kernel,
      ``Compression.arbitrarily_large,
      ``Compression.negative_family,
      ``Compression.Recovers.count,
      ``Compression.Recovers.product,
      ``Compression.long_lists,
      ``Compression.logarithmic,
      ``Compression.set_compression,
      ``Compression.exact_family,
      ``Compression.exact_compression,
      ``SATBits.includes_time,
      ``SATBits.query_spec,
      ``SATBits.query_cost,
      ``SATBits.target_cost,
      ``SATBits.small_sum,
      ``SATBits.formula_iff,
      ``SATBits.explicit,
      ``SATBits.fits,
      ``SATBits.read_cost,
      ``SATBits.count,
      ``SATBits.guarded,
      ``SATBits.certified.yes,
      ``SATBits.supply_values,
      ``SATBits.runs_iff,
      ``SATBits.transition_ok,
      ``SATBits.sat_iff,
      ``SATBits.no,
      ``SATBits.read_iff,
      ``SATBits.realizes,
      ``SATBits.free,
      ``SATBits.different,
      ``SATBits.extra_triples,
      ``SATBits.many_triples,
      ``SATBits.room,
      ``SATBits.side_bound,
      ``SATBits.wire_small,
      ``SATBits.local_cost,
      ``SATBits.paths_cost,
      ``SATBits.board_cost,
      ``SATBits.allowed_cost,
      ``SATBits.sound,
      ``SATBits.supply,
      ``SATBits.read_witness,
      ``SATBits.pass_cost,
      ``SATBits.refute,
      ``SATBits.collapse,
      ``SATBits.sat_compression,
      ``SATBits.recover,
      ``SATBits.Hard.unsat,
      ``SATBits.Hard.count,
      ``SATBits.Hard.long,
      ``SATBits.hard,
      ``SATBits.room_power,
      ``SATBits.loss,
      ``SATBits.rigid,
      ``SATBits.long_negative,
      ``CliqueBits.build_iff,
      ``CliqueBits.build_no,
      ``CliqueBits.build_reads,
      ``CliqueBits.entry_count,
      ``CliqueBits.sound,
      ``CliqueBits.refute,
      ``CliqueBits.hard,
      ``CliqueBits.Hard.count,
      ``CliqueBits.Hard.long,
      ``CliqueBits.long_negative,
      ``CliqueBits.clique_compression,
      ``CliqueBits.independent_long,
      ``CliqueBits.cover_long,
      ``CliqueBits.independent_compression,
      ``CliqueBits.cover_compression,
      ``CliqueBits.search_collapse,
      ``CliqueBits.list_hard,
      ``CliqueBits.missing,
      ``CliqueBits.ceiling,
      ``GraphCode.by_row,
      ``GraphCode.factorial_savings,
      ``GraphCode.profiles,
      ``GraphCode.Parity.correction,
      ``GraphCode.Parity.same_size,
      ``GraphCode.Parity.solvable,
      ``GraphCode.Parity.valid_rank,
      ``GraphCode.Parity.cells,
      ``GraphCode.Palette.split,
      ``GraphCode.Palette.small_loss,
      ``GraphCode.Palette.bucket,
      ``GraphCode.Palette.failed_level,
      ``GraphCode.Window.fits,
      ``GraphCode.Window.supplies,
      ``GraphCode.Window.in_window,
      ``GraphCode.Gap.crosses,
      ``GraphCode.Gap.separated,
      ``GraphCode.Gap.at_most_two,
      ``PublicFilter.linear,
      ``PublicFilter.hit_lower,
      ``PublicFilter.two_draws,
      ``PublicFilter.bucket,
      ``PublicFilter.corruption,
      ``PublicFilter.big_layer,
      ``PublicFilter.detection,
      ``PublicFilter.cover_error,
      ``PublicFilter.wrong_label,
      ``PublicFilter.mixed_hit,
      ``PublicFilter.mixed_error,
      ``CircuitBanks.bank_cap,
      ``CircuitBanks.total_cap,
      ``CircuitBanks.missed,
      ``CircuitBanks.extract,
      ``CircuitBanks.extend,
      ``CircuitBanks.reads,
      ``CircuitBanks.pad_iff,
      ``CircuitBanks.one_output,
      ``CircuitBanks.blank,
      ``CircuitBanks.edge_answer,
      ``CircuitBanks.recover,
      ``PublicFilter.rare,
      ``CircuitBanks.far_separates,
      ``CircuitBanks.affine_code,
      ``PublicFilter.adaptive,
      ``PublicFilter.simultaneous,
      ``CircuitBanks.side_cap,
      ``CircuitBanks.survive,
      ``CircuitBanks.shifts_full,
      ``CircuitBanks.stock_cap,
      ``CircuitBanks.add_stock,
      ``CircuitBanks.ordinary_cap,
      ``CircuitBanks.few_rows,
      ``CircuitBanks.screened_cap,
      ``CircuitBanks.large_blank,
      ``CircuitBanks.large_answer,
      ``GuardProfile.restore,
      ``GuardProfile.star_center,
      ``GuardProfile.View.reconstruct,
      ``GuardProfile.View.Bounds.clean,
      ``GuardProfile.View.synchronize,
      ``GuardProfile.View.both,
      ``GuardProfile.View.Family.multiplicity,
      ``GuardProfile.View.Family.count,
      ``GuardProfile.View.Family.injective,
      ``GuardProfile.losses,
      ``GuardProfile.all_truths,
      ``GuardProfile.filled_cost,
      ``GuardProfile.recover_guards,
      ``GuardProfile.from_report,
      ``GuardProfile.Outside.matches_profile,
      ``GuardProfile.three_guard_bound,
      ``GuardProfile.empty_case,
      ``GuardProfile.subset_case,
      ``GuardProfile.collision.missing,
      ``GuardProfile.proof_collapse,
      ``GuardProfile.search_collapse,
      ``GuardProfile.count_words,
      ``GuardProfile.full_count,
      ``GuardProfile.require_long,
      ``RetainedClique.exclude,
      ``RetainedClique.lift_cap,
      ``RetainedClique.recover,
      ``RetainedClique.agreements,
      ``RetainedClique.two_fail,
      ``RetainedClique.retain,
      ``RetainedClique.advance,
      ``RetainedClique.compact.size,
      ``RetainedClique.scale,
      ``RetainedClique.offers,
      ``RetainedClique.double_loss,
      ``SpectralCode.gain,
      ``SpectralCode.price,
      ``SpectralCode.Symbol.read,
      ``SpectralCode.length_bound,
      ``SpectralCode.errors,
      ``SpectralCode.lengths,
      ``SpectralCode.rayleigh,
      ``SpectralCode.mean,
      ``SpectralCode.exists_shift,
      ``SpectralCode.margin,
      ``SpectralCode.Alphabet.table,
      ``SpectralCode.Alphabet.normalization,
      ``SpectralCode.Alphabet.cost,
      ``SpectralCode.fee_le,
      ``SpectralCode.choose,
      ``SpectralCode.penalty,
      ``SpectralCode.total_penalty,
      ``Unnamed.saves,
      ``Unnamed.changed_count,
      ``Unnamed.one_batch,
      ``Unnamed.upper_bound,
      ``Unnamed.carries_iff,
      ``Unnamed.stores_iff,
      ``Unnamed.shape_bounds,
      ``Unnamed.exact_message,
      ``Unnamed.exact_storage,
      ``Unnamed.signed_fiber,
      ``Unnamed.Clean.tie_total,
      ``Unnamed.Clean.next,
      ``Unnamed.Clean.tree,
      ``Unnamed.enough_with_edges,
      ``Unnamed.walk_mem,
      ``Unnamed.walk_zero,
      ``Unnamed.Clean.left_inverse,
      ``Unnamed.complete_free,
      ``Unnamed.realized,
      ``Unnamed.gram_walk,
      ``Unnamed.WalkGram.hits_bound,
      ``Unnamed.Clean.active_step,
      ``Unnamed.price_step,
      ``Unnamed.fits_twenty_eight,
      ``Unnamed.small_control,
      ``Unnamed.three_probes,
      ``Unnamed.protected_step,
      ``Unnamed.protected_width,
      ``Unnamed.History.four,
      ``Unnamed.terminal,
      ``Unnamed.usable_indicator,
      ``Unnamed.raises,
      ``Unnamed.FactorMasks.second,
      ``Unnamed.FactorMasks.mean,
      ``Unnamed.FactorMasks.pack,
      ``Unnamed.FactorMasks.price_bound,
      ``Unnamed.FactorMasks.bins,
      ``Unnamed.FactorMasks.binary_rigid,
      ``Unnamed.FactorMasks.separate,
      ``Unnamed.FactorMasks.sparse,
      ``Unnamed.SwapCode.fixed_count,
      ``Unnamed.SwapCode.first_correction,
      ``Unnamed.SwapCode.upper_correction,
      ``Unnamed.SwapCode.reserve_step,
      ``Unnamed.SwapCode.pay_counts,
      ``RandomCode.Spread.energy,
      ``RandomCode.Spread.tail,
      ``RandomCode.decoder_gap,
      ``RandomCode.score_levels,
      ``RandomCode.exclude,
      ``RandomCode.many_levels,
      ``RandomCode.diluted,
      ``RandomCode.Lower.product,
      ``RandomCode.Lower.sample,
      ``RandomCode.failed_gap,
      ``PrefixProof.local_support,
      ``PrefixProof.Legal.extend,
      ``PrefixProof.combine,
      ``PrefixProof.length_bound,
      ``PrefixProof.grid_expansion,
      ``PrefixProof.layer_expansion,
      ``PrefixProof.wireTest,
      ``PrefixProof.demand_valid,
      ``PrefixProof.inherit_valid,
      ``PrefixProof.Template.valid,
      ``PrefixProof.prefix_length,
      ``PrefixProof.short_implies_possible,
      ``PrefixProof.pin_valid,
      ``PrefixProof.wide_derived,
      ``WidthGame.fill_cycles,
      ``WidthGame.extend_cycles,
      ``WidthGame.escape,
      ``WidthGame.expands,
      ``WidthGame.mark_follow,
      ``WidthGame.checked,
      ``WidthGame.losing_cost,
      ``WidthGame.small_proof_wins,
      ``WidthGame.family_wins,
      ``WidthGame.clock_space,
      ``WidthGame.gate,
      ``WidthGame.start_enabled,
      ``WidthGame.transfer,
      ``WidthGame.recover_guard,
      ``WidthGame.split_row,
      ``WidthGame.local_cost,
      ``WidthGame.reach_degree,
      ``WidthGame.before_half,
      ``WidthGame.amplified,
      ``WidthGame.bounded_cost,
      ``ProofCode.halving,
      ``ProofCode.weighted,
      ``ProofCode.advice,
      ``ProofCode.unique,
      ``ProofCode.checked_table,
      ``ProofCode.one_component,
      ``ProofCode.game_cost,
      ``ProofCode.Pieces.large,
      ``ProofCode.Resolution.sound,
      ``ProofCode.Small.unsat,
      ``ProofCode.separated,
      ``ProofCode.ReadBit.test,
      ``ProofCode.wrong_label,
      ``ProofCode.Run.sources,
      ``ProofCode.Proves.core,
      ``ProofCode.few_satisfiable,
      ``ProofCode.missing_clause,
      ``ProofCode.miss_query,
      ``ProofCode.query_iff,
      ``ProofCode.Proves.transfer,
      ``ProofCode.Run.trimmed,
      ``ProofCode.lift_proof,
      ``ProofCode.continued,
      ``ProofCode.original,
      ``ProofCode.square_mean,
      ``ProofCode.corrected,
      ``ProofCode.pair_bound,
      ``Provability.step,
      ``Provability.bound,
      ``Provability.rows,
      ``Provability.balanced,
      ``Provability.one_each,
      ``Provability.repeated_iff,
      ``Provability.halts_everywhere,
      ``Provability.Verified.beyond,
      ``Provability.Schedule.hit,
      ``Provability.Schedule.selected,
      ``Provability.Panel.criterion,
      ``Provability.Panel.machine,
      ``Provability.Panel.sparse,
      ``Provability.pair,
      ``Provability.delayed,
      ``CoreGap.close,
      ``CoreGap.Near.fresh,
      ``CoreGap.Room.serve,
      ``CoreGap.Room.allocate,
      ``CoreGap.Room.inspect,
      ``CoreGap.Room.release,
      ``CoreGap.specialize,
      ``CoreGap.on_grid,
      ``CoreGap.Powers.expand,
      ``CoreGap.hybrid_powers,
      ``CoreGap.layout,
      ``CoreGap.choose_seed,
      ``CoreGap.meet,
      ``CoreGap.recover,
      ``CoreGap.Budget.capacity,
      ``CoreGap.Stage.grow,
      ``CoreGap.Stage.look,
      ``CoreGap.Stage.drop,
      ``CoreGap.Desk.opening,
      ``CoreGap.Ready.trim,
      ``CoreGap.Ready.extend,
      ``CoreGap.small_core,
      ``CoreGap.no_tiny_core,
      ``CoreGap.pass_step,
      ``CoreGap.many_lines,
      ``CoreGap.refutation_cost,
      ``ProofCut.no_cycle,
      ``ProofCut.break_only,
      ``ProofCut.full,
      ``ProofCut.lift_model,
      ``ProofCut.project_core,
      ``ProofCut.Tree.sound,
      ``ProofCut.block,
      ``ProofCut.Order.read_once,
      ``ProofCut.Port.force,
      ``ProofCut.Port.covers,
      ``ProofCut.Port.holds,
      ``ProofCut.Port.possible,
      ``ProofCut.Cycle.advance,
      ``ProofCut.Cycle.negative,
      ``ProofCut.at_most_half,
      ``ProofCut.separated_pairs,
      ``ProofCut.separating_seed,
      ``ProofCut.Leaf.fill,
      ``ProofCut.Leaf.read,
      ``ProofCut.Leaf.disabled,
      ``ProofCut.Leaf.same,
      ``ProofCut.Leaf.simultaneous,
      ``ProofCut.Report.count,
      ``ProofCut.Report.hit,
      ``ProofCut.inspect_list,
      ``ProofCut.marked_core,
      ``ProofCut.union_test,
      ``ProofCut.Report.separated,
      ``ProofCut.shared,
      ``ProofCut.accidental,
      ``ProofCut.omit_label,
      ``ProofCut.collapse,
      ``ProofCut.halve,
      ``ProofCut.group_query,
      ``ProofCut.only_one,
      ``MarkedOracle.Spread.energy,
      ``MarkedOracle.Spread.square,
      ``MarkedOracle.polynomial_spread,
      ``MarkedOracle.Visit.constant,
      ``MarkedOracle.Visit.budget,
      ``MarkedOracle.Visit.trade,
      ``MarkedOracle.equal_error,
      ``MarkedOracle.shifts,
      ``MarkedOracle.slots,
      ``MarkedOracle.safe.next,
      ``MarkedOracle.safe.jump,
      ``MarkedOracle.reserve,
      ``MarkedOracle.Priority.scan,
      ``MarkedOracle.Priority.Run.fair,
      ``MarkedOracle.Priority.Run.unbounded,
      ``MarkedOracle.Hybrid.swap,
      ``MarkedOracle.Hybrid.observe,
      ``MarkedOracle.Hybrid.telescope,
      ``MarkedOracle.Hybrid.menu,
      ``MarkedOracle.Hybrid.Profile.count,
      ``MarkedOracle.Hybrid.Profile.finished,
      ``MarkedOracle.Hybrid.Profile.residual,
      ``MarkedOracle.Completion.tower,
      ``MarkedOracle.Completion.reveal,
      ``SparseQueries.chord,
      ``SparseQueries.reveal,
      ``SparseQueries.charge,
      ``SparseQueries.tail_at,
      ``SparseQueries.sparse_tail,
      ``SparseQueries.missing_linear,
      ``SparseQueries.phase_loss,
      ``SparseQueries.Forward.state_bound,
      ``SparseQueries.step_identity,
      ``SparseQueries.corrected,
      ``SparseQueries.acceptance,
      ``SparseQueries.seen_mono,
      ``SparseQueries.book_bound,
      ``SparseQueries.probe_price,
      ``SparseQueries.Plan.batch,
      ``SparseQueries.read_all,
      ``SparseQueries.room,
      ``SparseQueries.Online.resume,
      ``SparseQueries.Online.price,
      ``SparseQueries.Online.error,
      ``SparseQueries.paid,
      ``SparseQueries.joined_book,
      ``SparseQueries.settle,
      ``SparseQueries.Circuit.scan_eq,
      ``SparseQueries.Circuit.visible_output,
      ``SparseQueries.Circuit.lawful,
      ``SparseQueries.Circuit.accurate,
      ``SparseQueries.Circuit.sparse,
      ``SparseQueries.Circuit.inverse_iso,
      ``SparseQueries.Circuit.probability,
      ``SparseQueries.Circuit.simulate_probability,
      ``SparseQueries.Circuit.simulate_state,
      ``SparseQueries.Lower.many,
      ``SparseQueries.Lower.ways,
      ``SparseQueries.Lower.count,
      ``SparseQueries.Lower.confidence,
      ``SparseQueries.Lower.high,
      ``SparseQueries.Lower.lower,
      ``SparseQueries.Lower.prep_norm,
      ``SparseQueries.Lower.rotate,
      ``SparseQueries.Lower.verified_score,
      ``SparseQueries.Lower.separated,
      ``SparseQueries.Lower.hard_probability,
      ``SparseQueries.Lower.hard_state,
      ``SparseQueries.Lower.average_coins,
      ``MarkedOracle.Cuts.settled,
      ``MarkedOracle.Cuts.reach_iff_almost,
      ``MarkedOracle.Cuts.reaches_zero,
      ``MarkedOracle.Cuts.no_zero,
      ``MarkedOracle.Cuts.no_return,
      ``MarkedOracle.Cuts.gate_matrix,
      ``MarkedOracle.Cuts.diagram,
      ``MarkedOracle.Cuts.actual,
      ``MarkedOracle.Rosser.pi_two,
      ``MarkedOracle.Rosser.no_decisions,
      ``MarkedOracle.Cells.eventual,
      ``MarkedOracle.Cells.often,
      ``MarkedOracle.Cells.final_choices,
      ``MarkedOracle.Cells.recurrent,
      ``MarkedOracle.Cells.limit_closed,
      ``MarkedOracle.Cells.represented,
      ``MarkedOracle.Cells.nonempty_limit,
      ``MarkedOracle.Cells.unique,
      ``MarkedOracle.Cells.compatible,
      ``MarkedOracle.Cells.truth_table,
      ``MarkedOracle.Cells.implication,
      ``MarkedOracle.Advice.Frame.diagonal,
      ``MarkedOracle.Advice.Frame.row,
      ``MarkedOracle.Advice.Frame.factor,
      ``MarkedOracle.Advice.energy,
      ``MarkedOracle.Advice.square,
      ``MarkedOracle.Advice.list,
      ``MarkedOracle.Advice.axes,
      ``MarkedOracle.Advice.normalize,
      ``MarkedOracle.Advice.costs,
      ``MarkedOracle.Advice.count,
      ``MarkedOracle.Look.paid,
      ``MarkedOracle.Look.cross,
      ``MarkedOracle.Look.probability,
      ``MarkedOracle.Advice.predicted,
      ``MarkedOracle.Look.Run.changes,
      ``MarkedOracle.Look.bound,
      ``AffineAdvice.beta_sq,
      ``AffineAdvice.cube_positive,
      ``AffineAdvice.orientation,
      ``AffineAdvice.moments,
      ``AffineAdvice.test,
      ``AffineAdvice.Readout.valid,
      ``AffineAdvice.parseval,
      ``AffineAdvice.average,
      ``AffineAdvice.small,
      ``AffineAdvice.select,
      ``AffineAdvice.hard,
      ``AffineAdvice.pure,
      ``AffineAdvice.density,
      ``AffineAdvice.answer,
      ``AffineAdvice.valid,
      ``AffineAdvice.exact_answer,
      ``AffineAdvice.minimax,
      ``AffineAdvice.Experiment.bound,
      ``AffineAdvice.Experiment.observed,
      ``AffineAdvice.basis_iso,
      ``AffineAdvice.circuit_observable,
      ``AffineAdvice.circuit_answer,
      ``AffineAdvice.marginal_success,
      ``AffineAdvice.mean_eq,
      ``AffineAdvice.defeats,
      ``AffineAdvice.diagonal,
      ``AffineAdvice.oriented,
      ``AffineAdvice.selected_bound,
      ``AffineAdvice.Three.geometry,
      ``AffineAdvice.Three.norm,
      ``AffineAdvice.Three.paired,
      ``AffineAdvice.Three.table,
      ``AffineAdvice.Three.scored,
      ``AffineAdvice.Three.hermitian,
      ``AffineAdvice.Three.projective,
      ``AffineAdvice.Three.density,
      ``AffineAdvice.Three.two_thirds,
      ``AffineAdvice.Three.six_bits,
      ``AffineAdvice.Three.injective,
      ``AffineAdvice.Three.count,
      ``AffineAdvice.Three.exact_probability,
      ``AffineAdvice.Three.minimax,
      ``AffineAdvice.Three.extra,
      ``AffineAdvice.Three.score_eq,
      ``AffineAdvice.Three.find,
      ``AffineAdvice.Three.limit,
      ``AffineAdvice.Three.diagonal,
      ``Matching.cover,
      ``Matching.all_pins,
      ``Matching.monotone_slice,
      ``Matching.book_cover,
      ``Split.tradeoff,
      ``Split.full_cover,
      ``Split.disjoint_cover,
      ``Split.exponential,
      ``Split.sharp,
      ``Split.few_light_inputs,
      ``Split.dnnf,
      ``Split.single_exact,
      ``Split.repeat_exact,
      ``Split.circuit_threshold,
      ``Split.from_hardness,
      ``Split.negative_width,
      ``BinaryProof.core,
      ``Horn.cost_iff,
      ``Prefix.no_shorter,
      ``Prefix.fallback,
      ``Prefix.one_line,
      ``Signs.no_third,
      ``Signs.cover,
      ``Signs.crossing,
      ``Signs.packing_bound,
      ``Mass.sharp,
      ``Mass.precise,
      ``Inversions.remove,
      ``Inversions.labels,
      ``Inversions.transcript,
      ``Inversions.many,
      ``Inversions.Routes.lower,
      ``Inversions.Layers.cuts,
      ``Inversions.Layers.single,
      ``Inversions.Votes.amplify,
      ``Inversions.Votes.separate,
      ``Inversions.average_gap,
      ``Inversions.lower,
      ``Inversions.outputCounter,
      ``Inversions.parity,
      ``Inversions.parity_size,
      ``Inversions.Dual.forward,
      ``Inversions.Dual.aggregate,
      ``Inversions.Dual.reverse,
      ``OneLess.no_path_iff,
      ``OneLess.candidates,
      ``OneLess.feasible,
      ``OneLess.read,
      ``OneLess.book,
      ``OneLess.necessity,
      ``Extension.extendible,
      ``Extension.searchP,
      ``OneLess.orientation_iff,
      ``Inversions.Layers.nodes,
      ``Activate.exact,
      ``Scores.profiles,
      ``Averages.exact,
      ``Order.forced,
      ``MonotoneValue.supplied,
      ``MonotoneValue.forced,
      ``Lift.positive,
      ``Lift.extract,
      ``Batch.columns,
      ``Batch.margin_pass,
      ``Batch.energy,
      ``Batch.compress,
      ``Batch.shortlist,
      ``Batch.census,
      ``Batch.membership,
      ``Batch.recover,
      ``Hash.bound,
      ``Hash.full,
      ``Hash.majority,
      ``Hash.shortlist,
      ``Hash.eliminate,
      ``Hash.Menu.image,
      ``Hash.covered,
      ``Shrink.genuine,
      ``Shrink.predicts,
      ``Shrink.System.retained,
      ``Shrink.System.search,
      ``Shrink.System.cost,
      ``Shrink.System.compare] do
    logInfo m!"{name} uses {← Lean.collectAxioms name}"

-- Include all transitive dependencies, even those in imported libraries.
run_cmd do
  let env ← getEnv
  let mut n : Nat := 0
  for (name, info) in env.constants do
    unless (`Knowing).isPrefixOf (privateToUserName? name |>.getD name) do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      n := n + 1
    | _ => pure ()
  unless n > 0 do throwError "No Knowing declarations checked"
  logInfo m!"Checked {n} Knowing declarations against the standard Lean axioms."
