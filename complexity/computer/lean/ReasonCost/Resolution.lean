import ReasonCost.History

/-! Scale by 2^h in the proof. A carried point doubles its numerator,
a midpoint adds two numerators and a reflection takes four times the
pivot numerator minus twice the first numerator. -/
noncomputable section
namespace ReasonCost

inductive Level : ℕ → (ℝ → ℝ) → Prop where
  | constant (a : ℤ) : Level 0 (fun _ => a)
  | input : Level 0 id
  | carry {h f} : Level h f → Level (h+1) (fun x => 2 * f x)
  | mid {h f g} : Level h f → Level h g → Level (h+1) (fun x => f x + g x)
  | reflect {h f g} : Level h f → Level h g → Level (h+1) (fun x => 4*g x - 2*f x)

def AffineBound (f : ℝ → ℝ) (k : ℝ) :=
  ∃ (a : ℝ) (b : ℤ), -k ≤ a ∧ a ≤ k ∧ ∀ x, f x = a*x + b

theorem coefficients {h f} (p : Level h f) : AffineBound f (6^h) := by
  induction p with
  | constant c => exact ⟨0,c,by norm_num,by norm_num,by simp⟩
  | input => exact ⟨1,0,by norm_num,by norm_num,by simp⟩
  | carry _ ih =>
    obtain ⟨a,b,l,u,e⟩ := ih
    exact ⟨2*a,2*b,by rw [pow_succ]; linarith,by rw [pow_succ]; linarith,
      fun x => by simp only [e]; push_cast; ring⟩
  | mid _ _ ih jh =>
    obtain ⟨a,b,l,u,e⟩ := ih
    obtain ⟨c,d,m,v,g⟩ := jh
    exact ⟨a+c,b+d,by rw [pow_succ]; linarith,by rw [pow_succ]; linarith,
      fun x => by simp only [e,g]; push_cast; ring⟩
  | reflect _ _ ih jh =>
    obtain ⟨a,b,l,u,e⟩ := ih
    obtain ⟨c,d,m,v,g⟩ := jh
    exact ⟨4*c-2*a,4*d-2*b,by rw [pow_succ]; linarith,by rw [pow_succ]; linarith,
      fun x => by simp only [e,g]; push_cast; ring⟩

theorem stable {f k} (e : AffineBound f k) {x y : ℝ}
    (hx : 0 < x) (hy : 0 < y) (ux : k*x < 1) (uy : k*y < 1) :
    (f x ≤ 0 ↔ f y ≤ 0) ∧ (0 ≤ f x ↔ 0 ≤ f y) := by
  obtain ⟨a,b,l,u,g⟩ := e
  have lo (z : ℝ) (p : 0 < z) (m : k*z < 1) : -1 < a*z := by
    linarith [mul_le_mul_of_nonneg_right l p.le]
  have hi (z : ℝ) (p : 0 < z) (m : k*z < 1) : a*z < 1 :=
    lt_of_le_of_lt (mul_le_mul_of_nonneg_right u p.le) m
  rw [g,g]
  rcases lt_trichotomy b 0 with h | rfl | h
  · have t : (b : ℝ) ≤ -1 := by exact_mod_cast (show b ≤ -1 by omega)
    constructor <;> constructor <;> intro <;> linarith [hi x hx ux,hi y hy uy]
  · have eq (z : ℝ) (p : 0 < z) : a*z ≤ 0 ↔ a ≤ 0 := by
      simpa only [zero_mul] using (mul_le_mul_iff_left₀ p : a*z ≤ 0*z ↔ a ≤ 0)
    simp [eq _ hx,eq _ hy,mul_nonneg_iff_of_pos_right hx,mul_nonneg_iff_of_pos_right hy]
  · have t : (1 : ℝ) ≤ b := by exact_mod_cast (show 1 ≤ b by omega)
    constructor <;> constructor <;> intro <;> linarith [lo x hx ux,lo y hy uy]

/-- Covers both signs of the second difference, for either primitive.
Equality uses a repeated role in this polynomial certificate only. -/
theorem factor {h f g j} (a : Level h f) (b : Level h g) (c : Level h j)
    (m n : ℤ) (hm : m = 1 ∨ m = 2) (hn : n = 1 ∨ n = -1) :
    AffineBound (fun x => m*(f x-g x) + n*(f x-j x)) (6*6^h) := by
  obtain ⟨p,q,l,u,e⟩ := coefficients a
  obtain ⟨r,s,l',u',e'⟩ := coefficients b
  obtain ⟨t,v,l'',u'',e''⟩ := coefficients c
  refine ⟨m*(p-r)+n*(p-t),m*(q-s)+n*(q-v),?_,?_,?_⟩
  · rcases hm with rfl|rfl <;> rcases hn with rfl|rfl <;> push_cast <;> linarith
  · rcases hm with rfl|rfl <;> rcases hn with rfl|rfl <;> push_cast <;> linarith
  · intro x; simp only [e,e',e'']; push_cast; ring

def reply (a b : ℝ) : Ordering :=
  if a^2 ≤ b^2 then (if b^2 ≤ a^2 then .eq else .lt) else .gt

theorem signs_reply (a b : ℝ) :
    reply a b =
      (if (a+b)*(a-b) ≤ 0 then
        (if 0 ≤ (a+b)*(a-b) then .eq else .lt) else .gt) := by
  simp only [reply,show (a+b)*(a-b) = a^2-b^2 by ring,sub_nonpos,sub_nonneg]

/-- The operands are scaled by a common positive factor. The ordinary
question has m = 1 and the half-distance test has m = 2. With j = f
and m = 1, equality of the reply tests identity of f and g. -/
structure Probe (h : ℕ) where
  f : ℝ → ℝ
  g : ℝ → ℝ
  j : ℝ → ℝ
  a : Level h f
  b : Level h g
  c : Level h j
  m : ℤ
  hm : m = 1 ∨ m = 2

def Probe.ask {h} (p : Probe h) (x : ℝ) :=
  reply (p.m*(p.f x-p.g x)) (p.f x-p.j x)

variable {h : ℕ} {x y : ℝ}
theorem Probe.same (p : Probe h) (hx : 0 < x) (hy : 0 < y)
    (ux : 6*6^h*x < 1) (uy : 6*6^h*y < 1) : p.ask x = p.ask y := by
  have pos := stable (factor p.a p.b p.c p.m 1 p.hm (.inl rfl)) hx hy ux uy
  have neg := stable (factor p.a p.b p.c p.m (-1) p.hm (.inr rfl)) hx hy ux uy
  simp only [Int.cast_one,one_mul,Int.cast_neg,neg_one_mul,← sub_eq_add_neg] at pos neg
  simp only [ask,signs_reply,mul_nonpos_iff,mul_nonneg_iff,pos.1,pos.2,neg.1,neg.2]

/-- Allow every probe constructible to a given placement depth at every
branch, dispensing even with the cost of building its operands. -/
inductive Decision (h : ℕ) where
  | done (b : Bool)
  | branch (p : Probe h) (next : Ordering → Decision h)

def Decision.run : Decision h → ℝ → Bool
  | .done b, _ => b
  | .branch p next, z => (next (p.ask z)).run z

theorem resolution (d : Decision h) (hx : 0 < x) (xy : x ≤ y)
    (distinguish : d.run x ≠ d.run y) : 1 ≤ 6*6^h*y := by
  by_contra! uy
  have ux : 6*6^h*x < 1 := lt_of_le_of_lt (by gcongr) uy
  apply distinguish
  clear distinguish
  induction d with
  | done => rfl
  | branch p _ ih => rw [Decision.run,Decision.run,p.same hx (hx.trans_le xy) ux uy,ih]

end ReasonCost
