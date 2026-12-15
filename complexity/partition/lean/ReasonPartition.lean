import ReasonBounds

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

end ReasonPartition
