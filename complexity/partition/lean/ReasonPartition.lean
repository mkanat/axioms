import ReasonBounds
import PartitionHandoff
import PartitionRatios
import PartitionListing

/-! Arithmetic and separation arguments for The Cost of Dividing a Line. -/
noncomputable section
namespace ReasonPartition

/-- Walk away from B, with the original endpoints drawn at zero and one.
The partial sum d cannot exceed the next left endpoint. -/
theorem right_step (d u v : ℝ) (hd : 0 ≤ d) (du : d ≤ u) (uv : u < v) (hv : v ≤ 1) :
    let h := (2+d+v)/2
    let y := 2*h-u
    1 < h ∧ h < 2 ∧ y = 2+(d+(v-u)) ∧ 2+d < y ∧ y ≤ 3 := by
  dsimp only
  refine ⟨by linarith, ?_⟩
  refine ⟨by linarith, by ring, by linarith, by linarith⟩

theorem left_step (d u v : ℝ) (hd : 0 ≤ d) (du : d ≤ u) (uv : u < v) (hv : v ≤ 1) :
    let h := (-2-d+u)/2
    let y := 2*h-v
    (-1) ≤ h ∧ h < -(1/2) ∧ y = -2-(d+(v-u)) ∧ y < -2-d ∧ -3 ≤ y := by
  dsimp only
  refine ⟨by linarith, by linarith, by ring, by linarith, by linarith⟩

theorem consecutive (d u v w z : ℝ) (uv : u < v) (gap : v < w) (wz : w < z) :
    (2+d+v)/2 < (2+(d+(v-u))+z)/2 ∧
    (-2-d+u)/2 < (-2-(d+(v-u))+w)/2 := by
  constructor <;> linarith

/-- Each run is represented by its two endpoints. -/
def walk : List (ℝ × ℝ) → ℝ → ℝ
  | [], s => s
  | (u,v) :: xs, s => walk xs (2*((s+v)/2)-u)

theorem walk_sum (xs : List (ℝ × ℝ)) (s : ℝ) :
    walk xs s = s + (xs.map fun p => p.2 - p.1).sum := by
  induction xs generalizing s with
  | nil => simp [walk]
  | cons p xs ih =>
    obtain ⟨u,v⟩ := p
    simp only [walk, ih, List.map_cons, List.sum_cons]
    ring

theorem verify (xs : List (ℝ × ℝ)) :
    walk xs 2 - 2 = 1/2 ↔
      (xs.map fun p => p.2 - p.1).sum = 1 - (xs.map fun p => p.2 - p.1).sum := by
  rw [walk_sum]
  constructor <;> intro h <;> linarith

/-- A displacement at a switch breaks an exact balance. -/
theorem switch (x y e : ℝ) (eq : x = y) (ne : e ≠ 0) : x+e ≠ y-e := by
  intro tie
  apply ne
  linarith

theorem cover {ι : Type} [DecidableEq ι] (cuts : Finset ι)
    (r f : ℕ) (labels : Fin (r+f) → Finset ι)
    (small : ∀ i, (labels i).card ≤ 3)
    (seen : cuts ⊆ Finset.univ.biUnion labels) :
    cuts.card ≤ 3 * (r+f) := by
  calc
    _ ≤ _ := Finset.card_le_card seen
    _ ≤ ∑ i, (labels i).card := Finset.card_biUnion_le
    _ ≤ ∑ _i : Fin (r+f), 3 := Finset.sum_le_sum fun i _ => small i
    _ = _ := by simp [mul_comm]

/-- Trace one read backwards through the earlier placement layers.
Here f counts the positions still required after each layer is traced. -/
theorem depth {c t d : ℕ} (f : ℕ → ℕ) (read : f 0 ≤ 3)
    (layer : ∀ i < d, f (i+1) ≤ f i + min c (f i)) (uses : t ≤ f d) :
    t ≤ 3 * 2^d ∧ t ≤ 3 + c*d := by
  have bound : ∀ i ≤ d, f i ≤ 3 * 2^i ∧ f i ≤ 3 + c*i := by
    intro i
    induction i with
    | zero => simpa using fun _ : 0 ≤ d => read
    | succ i ih =>
      intro hi
      obtain ⟨a,b⟩ := ih (by omega)
      have := layer i hi
      rw [pow_succ, ← mul_assoc, Nat.mul_succ c i]
      omega
  exact ⟨uses.trans (bound d le_rfl).1, uses.trans (bound d le_rfl).2⟩

/-- The red pieces have length b. All b blue pieces are congruent
to one modulo b, with the extra b*(a-1) on the last one.
i and j count selected pieces and e counts the selected last blue piece. -/
theorem unique_split {a b i j e : ℕ} (ha : 0 < a) (hb : 0 < b)
    (ej : e ≤ j) (other : j ≤ b-1+e) (eb : e ≤ 1)
    (eq : i*b+j+e*(b*(a-1)) = a*b) :
    (i = a ∧ j = 0) ∨ (i = 0 ∧ j = b) := by
  have div : b ∣ j := by
    have all : b ∣ j+(i*b+e*(b*(a-1))) := by
      rw [show j+(i*b+e*(b*(a-1))) = a*b from by omega]
      exact dvd_mul_left _ _
    exact (Nat.dvd_add_iff_left (dvd_add (dvd_mul_left b i)
      (dvd_mul_of_dvd_right (dvd_mul_right b (a-1)) e))).mpr all
  rcases Nat.eq_zero_or_pos j with hj | hj
  · have he : e = 0 := by omega
    simp only [he, hj, zero_mul, add_zero] at eq
    exact .inl ⟨Nat.eq_of_mul_eq_mul_right hb eq,hj⟩
  · have := Nat.le_of_dvd hj div
    have jb : j = b := by omega
    have he : e = 1 := by omega
    have tot : b + b*(a-1) = a*b := by
      rw [Nat.mul_sub_left_distrib, mul_one, Nat.add_sub_of_le (by nlinarith), mul_comm]
    rw [jb, he, one_mul, add_assoc, tot] at eq
    have iz : i*b = 0 := by omega
    exact .inr ⟨(mul_eq_zero.mp iz).resolve_right hb.ne',jb⟩

/-- Sums of subsets of the first k powers of two. -/
def attainable : ℕ → ℕ → Prop
  | 0, s => s = 0
  | k+1, s => attainable k s ∨ ∃ r, attainable k r ∧ s = 2^k + r

theorem binary (k s : ℕ) (h : s < 2^k) : attainable k s := by
  induction k generalizing s with
  | zero => simp [attainable] at *; exact h
  | succ k ih =>
    rw [pow_succ] at h
    rw [attainable]
    by_cases low : s < 2^k
    · exact .inl (ih s low)
    · exact .inr ⟨s-2^k, ih _ (by omega), by omega⟩

/-- g = 2^(k+1) and v is the sum of the variable lengths.
The binary pieces total g-2. -/
theorem compensate (g v : ℕ) (hg : 2 ≤ g) (evenG : Even g) (evenV : Even v) :
    (g-2)+g+v+(v+4) = 2*(g+v+1) ∧ Odd (g+v+1) := by
  refine ⟨by omega, ?_⟩
  obtain ⟨x,hx⟩ := evenG
  obtain ⟨y,hy⟩ := evenV
  exact ⟨x+y, by omega⟩

theorem no_half {a b : ℕ} (evenA : Even a) (oddB : Odd b) : a ≠ b := by
  obtain ⟨x,hx⟩ := evenA
  obtain ⟨y,hy⟩ := oddB
  omega

abbrev Grid (p l : ℕ) := Fin l → Fin (2^p)

/-- Deviation from half for the mask omitting the j-th variable piece. -/
def deviation {p l : ℕ} (x : Grid p l) (j : Fin l) (s : ℕ) : ℚ :=
  2*(s:ℚ) - 2*((x j).val+1) - 1

theorem crossing {a b : ℚ} (ha : 0 < a) (hb : b < 0) :
    ∃ t : ℚ, 0 < t ∧ t < 1 ∧ (1-t)*a+t*b = 0 := by
  have pos : 0 < a-b := by linarith
  refine ⟨a/(a-b), div_pos ha pos, (div_lt_one pos).mpr (by linarith), ?_⟩
  field_simp
  ring

theorem separate {p l : ℕ} (x y : Grid p l) (j : Fin l) (lt : x j < y j) :
    ∃ s, attainable (p+1) s ∧ ∃ t : ℚ, 0 < t ∧ t < 1 ∧
      (1-t)*deviation x j s + t*deviation y j s = 0 := by
  have h : (x j).val+1 ≤ (y j).val := lt
  refine ⟨(y j).val+1, binary _ _ ?_, crossing ?_ ?_⟩
  · rw [pow_succ]
    have := (y j).isLt
    omega
  · have hs : ((x j).val:ℚ)+1 ≤ (y j).val := by exact_mod_cast h
    simp only [deviation, Nat.cast_add, Nat.cast_one]
    linarith
  · simp only [deviation, Nat.cast_add, Nat.cast_one]
    linarith

/-- The geometric hypothesis says that an interpolation of two runs with
one record cannot balance any of these particular masks. -/
def Safe {p l : ℕ} {α : Type} (record : Grid p l → α) : Prop :=
  ∀ x y, record x = record y → ∀ j s, attainable (p+1) s →
    ∀ t : ℚ, 0 < t → t < 1 → (1-t)*deviation x j s + t*deviation y j s ≠ 0

theorem capacity {p l : ℕ} {α : Type} [Fintype α]
    {record : Grid p l → α} (ok : Safe record) : 2^(p*l) ≤ Fintype.card α := by
  have le : ∀ x y, record x = record y → ∀ j, ¬ x j < y j := by
    intro x y eq j lt
    obtain ⟨s,hs,t,ht,hu,h⟩ := separate x y j lt
    exact ok x y eq j s hs t ht hu h
  have inj : Function.Injective record := by
    intro x y eq
    funext j
    exact le_antisymm (not_lt.mp (le y x eq.symm j)) (not_lt.mp (le x y eq j))
  simpa [Grid, pow_mul] using Fintype.card_le_of_injective record inj

theorem forced {p l r : ℕ}
    {record : Grid p l → Fin r → Fin 3 × Fin 3} (ok : Safe record) :
    2^(p*l) ≤ 9^r := by
  simpa using capacity ok

theorem straight {p l r f m stock : ℕ}
    {record : Grid p l → (Fin (r+f) → Fin 3 × Fin 3) × (Fin m → Fin (2*stock+1))}
    (ok : Safe record) : 2^(p*l) ≤ 9^(r+f) * (2*stock+1)^m := by
  simpa using capacity ok

namespace OpenRuns

/-- The promise applies only at rational inputs. Openness lets us keep an
exactly balancing coordinate while making every other coordinate rational. -/
theorem rational_slice {l : ℕ} {s : Set (Fin l → ℝ)} (op : IsOpen s)
    {z : Fin l → ℝ} (hz : z ∈ s) {j : Fin l} {a : ℚ} (hit : z j = a) :
    ∃ y : Fin l → ℚ, (fun i => (y i : ℝ)) ∈ s ∧ y j = a := by
  obtain ⟨ε,hε,ball⟩ := Metric.isOpen_iff.mp op z hz
  have near (i : Fin l) : ∃ t : ℚ, dist (t:ℝ) (z i) < ε := by
    obtain ⟨t,ht,lt⟩ := exists_rat_btwn (show z i - ε < z i + ε by linarith)
    exact ⟨t, by rw [Real.dist_eq, abs_lt]; constructor <;> linarith⟩
  choose y hy using near
  refine ⟨fun i => if i = j then a else y i, ball ?_, by simp⟩
  rw [Metric.mem_ball, dist_pi_lt_iff hε]
  intro i
  by_cases h : i = j
  · subst i
    simpa [hit] using hε
  · simpa [h] using hy i

def Rejects {l : ℕ} (s : Set (Fin l → ℝ)) (bits : ℕ) : Prop :=
  ∀ y : Fin l → ℚ, (fun i => (y i : ℝ)) ∈ s →
    ∀ j a, attainable (bits+1) a → y j ≠ (a:ℚ) - 1/2

/-- Each box has side at most one half around the integral parameters. -/
def Near {p l : ℕ} (x : Grid p l) (z : Fin l → ℝ) : Prop :=
  ∀ j, |z j - ((x j).val + (1:ℝ))| < 1/4

theorem one_box {p l : ℕ} {s : Set (Fin l → ℝ)}
    (op : IsOpen s) (conn : IsPreconnected s) (valid : Rejects s p)
    {x y : Grid p l} {u v : Fin l → ℝ} (hu : u ∈ s) (hv : v ∈ s)
    (ux : Near x u) (vy : Near y v) (j : Fin l) : ¬ x j < y j := by
  intro lt
  let a := (y j).val + 1
  have can : attainable (p+1) a := by
    apply binary
    dsimp [a]
    rw [pow_succ]
    have := (y j).isLt
    omega
  have ord : ((x j).val:ℝ) + 1 ≤ (y j).val := by
    exact_mod_cast (show (x j).val + 1 ≤ (y j).val from lt)
  have bet : (((a:ℚ) - 1/2 : ℚ):ℝ) ∈ Set.Icc (u j) (v j) := by
    have h := abs_lt.mp (ux j)
    have k := abs_lt.mp (vy j)
    dsimp [a]
    push_cast
    constructor <;> linarith
  obtain ⟨z,hz,hit⟩ := conn.intermediate_value hu hv (continuous_apply j).continuousOn bet
  obtain ⟨w,hw,eq⟩ := rational_slice op hz (j := j) hit
  exact valid w hw j a can eq

theorem count {p l : ℕ} {α : Type} [Fintype α] (sets : α → Set (Fin l → ℝ))
    (op : ∀ i, IsOpen (sets i)) (conn : ∀ i, IsPreconnected (sets i))
    (valid : ∀ i, Rejects (sets i) p)
    (covering : ∀ x : Grid p l, ∃ i, ∃ z ∈ sets i, Near x z) :
    2^(p*l) ≤ Fintype.card α := by
  choose id z hz close using covering
  have le (x y : Grid p l) (eq : id x = id y) (j : Fin l) : ¬ x j < y j :=
    one_box (op _) (conn _) (valid _) (hz x) (eq.symm ▸ hz y : z y ∈ sets (id x))
      (close x) (close y) j
  have inj : Function.Injective id := by
    intro x y eq
    funext j
    exact le_antisymm (not_lt.mp (le y x eq.symm j)) (not_lt.mp (le x y eq j))
  simpa [Grid, pow_mul] using Fintype.card_le_of_injective id inj

/-- Growing from dimension d to d+1 needs at least floor(d/2)
imposed decisions. No ambient dimension enters the resulting cap. -/
theorem grow {d f m : ℕ} (prev : d^2 ≤ 4*f+3*d)
    (need : d < 2*m+2) : (d+1)^2 ≤ 4*(f+m)+3*(d+1) := by
  nlinarith [show d ≤ 2*m+1 by omega]

theorem budget {p l q f d h n : ℕ}
    (bound : 2^(p*l) ≤ 3^q * h^(10*f) * 8^(64*(n+q+f*d))) :
    p*l ≤ 2*q + (h.log2+1)*(10*f) + 192*(n+q+f*d) := by
  apply (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp
  refine bound.trans ?_
  rw [pow_add, pow_add, show 192*(n+q+f*d) = 3*(64*(n+q+f*d)) by ring,
      pow_mul 2 2 q, pow_mul 2 (h.log2+1) (10*f), pow_mul 2 3 (64*(n+q+f*d))]
  exact Nat.mul_le_mul (Nat.mul_le_mul (Nat.pow_le_pow_left (by decide) q)
    (Nat.pow_le_pow_left (Nat.le_of_lt Nat.lt_log2_self) _)) (by simp)

/-- The log term costs at most a cube of the log or f times its own
square root. Keep the cube explicit to avoid an asymptotic hypothesis. -/
theorem trade {p l q f d h n : ℕ}
    (rank : d^2 ≤ 4*f + 3*d)
    (bound : 2^(p*l) ≤ 3^q * h^(10*f) * 8^(64*(n+q+f*d))) :
    p*l ≤ 192*n + 194*q + 10*(h.log2+1)^3 + 1000*f*(f.sqrt+1) := by
  have dim : d ≤ 5*(f.sqrt+1) := by
    by_contra! bad
    nlinarith [Nat.lt_succ_sqrt' f]
  have logTerm : (h.log2+1)*f ≤ (h.log2+1)^3 + f*(f.sqrt+1) := by
    by_cases lo : h.log2+1 ≤ f.sqrt+1
    · rw [mul_comm (h.log2+1) f]
      exact (Nat.mul_le_mul_left f lo).trans (Nat.le_add_left _ _)
    · have hi : f < (h.log2+1)^2 := lt_of_lt_of_le (Nat.lt_succ_sqrt' f)
        (Nat.pow_le_pow_left (by omega) 2)
      nlinarith [Nat.mul_le_mul_left (h.log2+1) hi.le]
  nlinarith [budget bound, Nat.mul_le_mul_left f dim]

end OpenRuns

/-! One procedure on all sizes. Coordinates are for proofs of the instructions. -/

theorem cursor (x y : ℝ) (h : x ≤ 1) (hy : 0 < y) (h' : y < 1) :
    |y - 8| < |y - (2*x-8)| ↔ x < y := by
  rw [abs_of_neg (by linarith : y - 8 < 0), abs_of_pos (by linarith : 0 < y - (2*x-8))]
  constructor <;> intro <;> linarith

theorem adjust (d u v : ℝ) (hd : 0 ≤ d) (h : d < 1) (hu : 0 ≤ u)
    (uv : u < v) (hv : v < 1) :
    2 < (4+d+v)/2 ∧ (4+d+v)/2 < 3 ∧
    2*((4+d+v)/2)-u = 4+(d+(v-u)) ∧
    (v-u ≤ d → 2 < (4+d+u)/2 ∧ (4+d+u)/2 < 3 ∧
      2*((4+d+u)/2)-v = 4+(d-(v-u))) := by
  refine ⟨by linarith, by linarith, by ring, fun _ => ?_⟩
  exact ⟨by linarith, by linarith, by ring⟩

def position : List Bool → ℝ
  | [] => 1/2
  | b :: xs => (2-(if b then 1 else 0)-position xs)/2

theorem inside (xs : List Bool) : 0 < position xs ∧ position xs < 1 := by
  induction xs with
  | nil => norm_num [position]
  | cons b xs ih =>
    cases b <;> simp only [position, Bool.false_eq_true, ↓reduceIte] <;>
      constructor <;> linarith

theorem read_stack (xs : List Bool) :
    position (true :: xs) < 1/2 ∧ 1/2 < position (false :: xs) := by
  have := inside xs
  simp only [position, Bool.false_eq_true, ↓reduceIte]
  constructor <;> linarith

theorem stack_injective : Function.Injective position := by
  intro xs
  induction xs with
  | nil =>
    rintro (_ | ⟨b,ys⟩) eq
    · rfl
    · rw [position] at eq
      have := read_stack ys
      cases b <;> exfalso <;> linarith
  | cons b xs ih =>
    rintro (_ | ⟨c,ys⟩) eq
    · change position (b :: xs) = 1/2 at eq
      have := read_stack xs
      cases b <;> exfalso <;> linarith
    · have hx := read_stack xs
      have hy := read_stack ys
      have bc : b = c := by cases b <;> cases c <;> first | rfl | exfalso; linarith
      subst c
      simp only [position] at eq
      rw [ih (show position xs = position ys by linarith)]

theorem update_stack (b : Bool) (xs : List Bool) :
    position (b :: xs) = (-position xs + (2-(if b then 1 else 0)))/2 ∧
    2*(-position (b :: xs))-((if b then 1 else 0)-2) = position xs ∧
    position (b :: xs) ≠ position xs := by
  refine ⟨by rw [position]; ring, by rw [position]; ring, ?_⟩
  intro eq
  simpa using congrArg List.length (stack_injective eq)

/-- Include the implicit high zeros here. The number of flips includes
the final clearing of the stack on overflow. -/
def advance : List Bool → Option (List Bool)
  | [] => none
  | false :: xs => some (true :: xs)
  | true :: xs => (advance xs).map (false :: ·)

def flips : List Bool → ℕ
  | [] => 0
  | false :: _ => 1
  | true :: xs => flips xs + 1

def ones : List Bool → ℕ
  | [] => 0
  | b :: xs => ones xs + (if b then 1 else 0)

def value : List Bool → ℕ
  | [] => 0
  | b :: xs => 2 * value xs + (if b then 1 else 0)

theorem overflow (xs : List Bool) (h : advance xs = none) :
    value xs + 1 = 2^xs.length ∧ flips xs = ones xs := by
  induction xs with
  | nil => simp [flips, ones, value]
  | cons b xs ih =>
    cases b with
    | false => simp [advance] at h
    | true =>
      simp [advance] at h
      obtain ⟨v,o⟩ := ih h
      simp [flips, ones, value, o, pow_succ]
      omega

theorem increment (xs ys : List Bool) (h : advance xs = some ys) :
    ys.length = xs.length ∧ value ys = value xs + 1 ∧
    flips xs + ones ys = ones xs + 2 := by
  induction xs generalizing ys with
  | nil => simp [advance] at h
  | cons b xs ih =>
    cases b with
    | false =>
      simp [advance] at h
      subst ys
      simp [flips, ones, value]
      omega
    | true =>
      cases e : advance xs with
      | none => simp [advance, e] at h
      | some zs =>
        simp [advance, e] at h
        subst ys
        obtain ⟨len,v,o⟩ := ih zs e
        simp [flips, ones, value, len]
        omega

/-- Number of flips up through overflow when starting at any word.
The list in this theorem is a proof object, not additional storage. -/
def traceCost : ℕ → List Bool → ℕ
  | 0, _ => 0
  | k+1, xs => flips xs + (match advance xs with
    | none => 0
    | some ys => traceCost k ys)

theorem trace_exact (k : ℕ) (xs : List Bool) (h : value xs + k = 2^xs.length) :
    traceCost k xs + 2 = 2*k + ones xs := by
  have bound (ys : List Bool) : value ys < 2^ys.length := by
    induction ys with
    | nil => simp [value]
    | cons b ys ih => cases b <;> simp [value, pow_succ] <;> omega
  induction k generalizing xs with
  | zero => have := bound xs; omega
  | succ k ih =>
    rw [traceCost]
    cases e : advance xs with
    | none =>
      obtain ⟨v,o⟩ := overflow xs e
      simp only
      omega
    | some ys =>
      obtain ⟨l,v,o⟩ := increment xs ys e
      have := ih ys (by rw [l]; omega)
      simp only
      omega

/-- On failure the last carry leaves m zeros on the second stack.
The other removals each contribute one restored zero. We move subtractions
to the left so the identities hold as equalities of natural numbers. -/
theorem counter_costs {m a b r u f w z : ℕ}
    (restored : z + m = a)
    (reads : r = (2*a+1)*b + 2*a + z + 2*a)
    (changes : u + 2*m = 8*(2*a) + a + 4*z)
    (decisions : f = 46 + 2*u) (work : w = r + f + 23) :
    r + m = (2*a+1)*b + 5*a ∧
    u + 6*m = 21*a ∧
    f + 12*m = 46 + 42*a ∧
    w + 13*m = (2*a+1)*b + 47*a + 69 := by
  omega

/-- Eliminate the number of increments from the read and decision counts. -/
theorem read_decision_relation {m a b r f : ℕ}
    (reads : r + m = (2*a+1)*b + 5*a)
    (decisions : f + 12*m = 46 + 42*a) :
    42*(r + m - b) = (2*b+5)*(f + 12*m - 46) := by
  rw [reads, decisions, Nat.add_sub_cancel_left, add_mul, one_mul,
      add_right_comm (2*a*b), Nat.add_sub_cancel]
  ring

/-- One layer per scan plus one per remaining action. -/
theorem scan_layers {m a b w other : ℕ}
    (work : w + 13*m = (2*a+1)*b + 47*a + 69)
    (split : w = (2*a+1)*b + other) :
    (2*a+1) + other + 13*m = 49*a + 70 := by
  omega

/-- A cutoff-specific procedure can still be correct on the entire family.
The overhead includes establishing which continuation to run. -/
theorem extend {Input : Type} (small : Input → Prop) [DecidablePred small]
    (short fallback : Input → Bool × ℕ) (correct : Input → Bool)
    (cost : Input → ℕ) (limit overhead : ℕ)
    (localOk : ∀ x, small x → (short x).1 = correct x ∧ (short x).2 ≤ limit)
    (globalOk : ∀ x, (fallback x).1 = correct x)
    (cheap : ∀ x, small x → cost x ≤ overhead) :
    let run := fun x => if small x then short x else fallback x
    (∀ x, (run x).1 = correct x) ∧
    ∀ x, small x → cost x + (run x).2 ≤ overhead + limit := by
  dsimp only
  constructor
  · intro x
    by_cases h : small x
    · rw [ite_eq_left h]
      exact (localOk x h).1
    · rw [ite_eq_right h]
      exact globalOk x
  · intro x h
    rw [ite_eq_left h]
    exact Nat.add_le_add (cheap x h) (localOk x h).2

/-! Construction, solution and independent checking. -/

/-- A prescribed yes or no branch can be checked with exactly the same
cost as deciding. Conversely the yes branch of a checker decides. -/
theorem report_budgets {α β : Type} (answer : α → Bool) (fits : α → β → Prop)
    (solve : α → Bool × β)
    (ok : ∀ x, (solve x).1 = answer x ∧ fits x (solve x).2) :
    let check := fun x proposal => (decide ((solve x).1 = proposal), (solve x).2)
    (∀ x proposal, ((check x proposal).1 = true ↔ answer x = proposal) ∧
      fits x (check x proposal).2) ∧
    ∀ x, check x true = solve x := by
  dsimp only
  constructor
  · intro x proposal
    exact ⟨by simp [(ok x).1], (ok x).2⟩
  · intro x
    simp

/-- Starting with an arbitrary correct checker, its yes branch has
the correct decision and stays in the same budget. -/
theorem decide_from_checker {α β : Type} (answer : α → Bool) (fits : α → β → Prop)
    (check : α → Bool → Bool × β)
    (ok : ∀ x p, ((check x p).1 = true ↔ answer x = p) ∧ fits x (check x p).2) :
    ∀ x, (check x true).1 = answer x ∧ fits x (check x true).2 := by
  intro x
  obtain ⟨h, cost⟩ := ok x true
  exact ⟨Bool.eq_iff_iff.mpr h, cost⟩

/-- Adding a prescribed step from an existing ruler needs at most a
midpoint and one reflection. In the case of equal operands the midpoint
role is already present. -/
theorem ruler_step (x d : ℝ) : 2*((x+d)/2)-0 = x+d := by ring

theorem last_step (g v : ℝ) :
    2*(2*g-2+v)-(2*g-6) = (2*g-2+v)+(v+4) := by ring

theorem ruler_budget {l placements : ℕ} (hl : 2 ≤ l)
    (h : placements ≤ (8*l-3) + 2*l + 1) : 3*placements ≤ 30*l-6 := by
  omega

namespace ExactBudget

theorem paired_budget {m placements : ℕ} (pos : 2 ≤ m)
    (cost : placements ≤ 8*m-3+3*m+1) : 3*placements ≤ 33*m-6 := by
  omega

theorem pair_boundary (y g : ℝ) : 2*y-(y-g) = y+g := by ring

theorem intervening (g v a : ℚ) :
    g+v-2*(a+1/2)+2*(a+1) = g+v+1 := by ring

/-- Potential left after one more common instruction. A newly fixed cut
can lose all p levels, and a placement can lose one more to a collision. -/
inductive Run (p m : ℕ) : ℕ → ℕ → ℕ → ℕ → Prop where
  | start : Run p m 0 0 0 (p*m)
  | read {r f h e e'} : Run p m r f h e → e ≤ e'+4 → Run p m (r+1) f h e'
  | place {r f h e e' k t} : Run p m r f h e → t ≤ 2*k →
      e ≤ e'+k+p*t → Run p m r (f+k) (h+t) e'

theorem potential {p m r f h e : ℕ} (run : Run p m r f h e) :
    p*m ≤ e + 4*r + f + p*h ∧ h ≤ 2*f := by
  induction run with
  | start => simp
  | read _ loss ih => omega
  | place _ touches loss ih => rw [Nat.mul_add p]; omega

theorem lower {p m r f h : ℕ} (run : Run p m r f h 0) :
    p*(m-h) ≤ 4*r+f ∧ p*m ≤ 4*r+(2*p+1)*f := by
  obtain ⟨bound, cap⟩ := potential run
  rw [Nat.mul_sub]
  constructor
  · omega
  · nlinarith [Nat.mul_le_mul_left p cap]

theorem reflect_growth {x y a : ℝ} (hx : |x| ≤ a) (hy : |y| ≤ a) :
    |2*y-x| ≤ 3*a := by
  rw [abs_le] at *
  constructor <;> linarith

theorem digit {z : ℝ} (hz : z ∈ Set.Ico (0:ℝ) 1) :
    let e : ℝ := if z < 1/2 then 0 else 1
    2*(6+z)-e = 12+(2*z-e) ∧ 2*(12+z)-(18+e) = 6+(2*z-e) ∧
      2*z-e ∈ Set.Ico (0:ℝ) 1 := by
  obtain ⟨lo,hi⟩ := hz
  dsimp only
  refine ⟨by ring, by ring, ?_⟩
  split <;> constructor <;> linarith

theorem refine_interval {x y z t : ℝ} (eq : x = y+t*z) (e : ℝ) :
    x = (y+t/2*e) + (t/2)*(2*z-e) := by rw [eq]; ring

theorem enough {n b : ℕ} (small : n ≤ b+1) :
    4*n*3^b < 2^(4*b+5) := by
  have size : b+1 ≤ 2^b := by
    clear small
    induction b with
    | zero => decide
    | succ b ih => rw [pow_succ]; omega
  calc
    _ ≤ 4*2^b*3^b := Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (small.trans size))
    _ = 4*6^b := by rw [mul_assoc, ← mul_pow]; rfl
    _ < 32*16^b := by
      have le : 6^b ≤ 16^b := Nat.pow_le_pow_left (by decide) b
      have pos : 0 < 6^b := by positivity
      omega
    _ = _ := by rw [pow_add, pow_mul, mul_comm]; rfl

theorem select {gap est err unit : ℝ}
    (approximation : |est-gap| ≤ err)
    (separated : gap = 0 ∨ unit ≤ |gap|) (precise : 2*err < unit) :
    |est| ≤ err ↔ gap = 0 := by
  constructor
  · intro candidate
    rcases separated with h | h
    · exact h
    · rw [abs_le] at approximation candidate
      rcases le_abs.mp h with h | h <;> linarith
  · rintro rfl
    simpa using approximation

end ExactBudget

/-- Apply the separation argument to l = 2^p variable pieces. -/
theorem ruler_reads {p r : ℕ}
    {record : Grid p (2^p) → Fin r → Fin 3 × Fin 3} (ok : Safe record) :
    p*2^p ≤ 4*r := by
  have h : 2^(p*2^p) ≤ (2:ℕ)^(4*r) := by
    rw [pow_mul 2 4 r]
    exact (forced ok).trans (Nat.pow_le_pow_left (by decide) r)
  exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp h

/-- Each list on the grid admits the same upper bounds for construction
and for checking any specified split. Compare their sum with the reads
on a list attaining the largest record length. -/
theorem same_input_gap {p r i v t : ℕ} (hp : 1 ≤ p)
    {record : Grid p (2^p) → Fin r → Fin 3 × Fin 3} (ok : Safe record)
    (build : i ≤ 30*2^p) (switches : t ≤ 2^p+p+2)
    (verify : v ≤ 6+4*((t+1)/2)) :
    p*(i+v) ≤ 160*r := by
  have growth : p < 2^p := by
    clear * - p
    induction p with
    | zero => decide
    | succ p ih => rw [pow_succ]; omega
  have cap : i+v ≤ 40*2^p := by omega
  calc
    _ ≤ p*(40*2^p) := Nat.mul_le_mul_left p cap
    _ = 40*(p*2^p) := by ring
    _ ≤ 40*(4*r) := Nat.mul_le_mul_left 40 (ruler_reads ok)
    _ = _ := by ring

/-- Short solver and short verifier records cannot cover the grid if
twice the single-record capacity is too small. -/
theorem both_expensive {p l d : ℕ}
    (s v : Grid p l → ℕ)
    (few : ∀ f ∈ [s, v], (Finset.univ.filter fun x => f x ≤ d).card ≤ 9^d)
    (big : 2*9^d < 2^(p*l)) :
    ∃ x, d < s x ∧ d < v x := by
  classical
  have hs := few s (by simp)
  have hv := few v (by simp)
  by_contra! h
  have cover : (Finset.univ : Finset (Grid p l)) ⊆
      (Finset.univ.filter fun x => s x ≤ d) ∪
      (Finset.univ.filter fun x => v x ≤ d) := by
    intro x _
    simp only [Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]
    exact or_iff_not_imp_left.mpr fun hn => h x (lt_of_not_ge hn)
  have count := (Finset.card_le_card cover).trans (Finset.card_union_le _ _)
  have total : (Finset.univ : Finset (Grid p l)).card = 2^(p*l) := by
    simp [Grid, pow_mul]
  rw [total] at count
  omega

/-- Copy the proposed stack into the other working interval without
moving the original. -/
theorem stack_copy (x : ℝ) (lo : 0 < x) (hi : x < 1) :
    let j := 2*14-(12+x)
    15 < j ∧ j < 16 ∧ 2*17-j = 18+x := by
  dsimp only
  exact ⟨by linarith, by linarith, by ring⟩

theorem stack_bill (d h b : ℕ) :
    1 + d*b + (d+1) + 1 = d*(b+1)+3 ∧
    2 + d + 2*d + 3*h = 2 + 3*d + 3*h := by
  constructor <;> ring

/-- On success h choices remain set, all removed choices were restored
as zeros, and the number of newly exposed high positions is d. -/
theorem success_bill {a l p h d b r u : ℕ}
    (remain : l + h = a) (flips_eq : p = a + l)
    (reads : r = p*b + p + l + 2*a)
    (updates : u + 2*d = 8*p + a + 4*l) :
    r + 2*h = (2*a-h)*b + 5*a ∧
    u + 12*h + 2*d = 21*a ∧
    (r + (46 + 2*u) + 23) + 26*h + 4*d = (2*a-h)*b + 47*a + 69 ∧
    d*(b+1) + 3 + 2*(2 + 3*d + 3*h) = d*(b+7) + 6*h + 7 := by
  rw [show 2*a-h = p by omega]
  refine ⟨by omega, by omega, by omega, ?_⟩
  ring

/-- The second execution skips the 23 creations and 46 setup decisions.
k is the number of reset Changes made before the independent check. -/
theorem shared_bill (i r u k : ℕ) :
    i + (r + (46+2*u) + 23) + 2*k + (r + 2*u) + 69 =
    i + 2*(r + (46+2*u) + 23) + 2*k := by ring

/-- A fixed affine output cannot depend on which open half contains
a flag while being constant within the left half. -/
theorem affine_flag (a b : ℝ)
    (same : a*(1/4)+b = a*(1/3)+b) :
    a*(1/4)+b = a*(3/4)+b := by linarith

theorem flag_cases (m : ℕ) (hm : 2 ≤ m) :
    2*m-0 = m+m ∧ 2*m-1 = m+(m-1) ∧ Odd (2*m-1) ∧
    m-1 ≠ m := by
  have odd : Odd (2*m-1) := ⟨m-1, by omega⟩
  exact ⟨by omega, by omega, odd, by omega⟩

end ReasonPartition
