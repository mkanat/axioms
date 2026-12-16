import ReasonSpace.Representation.Measurement.Measure

noncomputable section
namespace ReasonSpace
open scoped NNReal
variable {P G R : Type*} [Fintype P] [AddCommGroup G] [PartialOrder R]

/-- An integer list for a rational vector after clearing denominators. -/
structure Code (x : P → ℝ) where
  n : ℕ
  pos : 0 < n
  z : P → ℤ
  spec : ∀ i, (z i:ℝ) = n * x i

namespace Code
variable {x y : P → ℝ}
def eval (a : Code x) (p : P → G) : G := ∑ i, a.z i • p i

def expand (a : Code x) (k : ℕ) (hk : 0 < k) : Code x where
  n := k*a.n
  pos := Nat.mul_pos hk a.pos
  z i := (k:ℤ)*a.z i
  spec i := by push_cast; rw [a.spec,mul_assoc]

theorem expand_eval (a : Code x) (k : ℕ) (hk : 0 < k) (p : P → G) :
    (a.expand k hk).eval p = k • a.eval p := by
  simp [eval,expand,Finset.smul_sum,mul_smul]

omit [Fintype P] in
theorem equal (a b : Code x) (h : a.n = b.n) : a.z = b.z := by
  funext i
  have e : (a.z i:ℝ) = b.z i := by rw [a.spec,b.spec,h]
  exact_mod_cast e

def add (a : Code x) (b : Code y) (h : a.n = b.n) : Code (x+y) where
  n := a.n
  pos := a.pos
  z i := a.z i+b.z i
  spec i := by simp [a.spec,b.spec,h,mul_add]

def neg (a : Code x) : Code (-x) where
  n := a.n
  pos := a.pos
  z i := -a.z i
  spec i := by simp [a.spec]

theorem add_eval (a : Code x) (b : Code y) (h : a.n = b.n) (p : P → G) :
    (a.add b h).eval p = a.eval p + b.eval p := by
  simp [eval,add,add_smul,Finset.sum_add_distrib]

theorem neg_eval (a : Code x) (p : P → G) : a.neg.eval p = -a.eval p := by
  simp [eval,neg,Finset.sum_neg_distrib]

def mult (a : Code x) (k : ℤ) : Code ((k:ℝ) • x) where
  n := a.n
  pos := a.pos
  z i := k*a.z i
  spec i := by simp [a.spec]; ring

theorem mult_eval (a : Code x) (k : ℤ) (p : P → G) :
    (a.mult k).eval p = k • a.eval p := by simp [eval,mult,Finset.smul_sum,mul_smul]

def pts (P : Type*) [Fintype P] := {x : P → ℝ | Nonempty (Code x)}

theorem dense : Dense (pts P) := by
  have h : DenseRange (fun x : P → ℚ => fun i => (x i:ℝ)) :=
    DenseRange.piMap (fun _ => Rat.denseRange_cast)
  apply h.mono
  rintro _ ⟨x,rfl⟩
  let n := ∏ i, (x i).den
  have hn : 0 < n := Finset.prod_pos (fun i _ => (x i).den_pos)
  have aux (i : P) : ∃ z : ℤ, (z:ℝ) = n*(x i:ℝ) := by
    obtain ⟨k,hk⟩ := (show (x i).den ∣ n from Finset.dvd_prod_of_mem
      (fun j => (x j).den) (Finset.mem_univ i))
    refine ⟨k*(x i).num,?_⟩
    rw [hk,Rat.cast_def]
    push_cast
    have := (x i).den_pos
    field_simp
  choose z hz using aux
  exact ⟨⟨n,hn,z,hz⟩⟩

theorem common {x y : P → ℝ} (hx : x ∈ pts P) (hy : y ∈ pts P) :
    ∃ (a : Code x) (b : Code y), a.n = b.n := by
  obtain ⟨a⟩ := hx
  obtain ⟨b⟩ := hy
  exact ⟨a.expand _ b.pos,b.expand _ a.pos,Nat.mul_comm _ _⟩

end Code

namespace OrderModel
variable (m : OrderModel G R) {e : G}

theorem integral (st : m.Stable) (he : e ≠ 0) (k : ℤ) (x : G) :
    m.N e (k • x) = |(k:ℝ)| * m.N e x := by
  cases k with
  | ofNat n => simpa using m.homogeneous st he n x
  | negSucc n =>
    rw [Int.negSucc_eq,neg_smul,m.norm_neg st he]
    rw [show (↑n+1:ℤ) = ((n+1:ℕ):ℤ) by simp, Nat.cast_smul_eq_nsmul, m.homogeneous st he, Int.cast_neg, abs_neg, Int.cast_natCast, abs_of_nonneg (by positivity)]

theorem sum_bound (st : m.Stable) (he : e ≠ 0) (p : P → G) (z : P → ℤ) :
    m.N e (∑ i, z i • p i) ≤ ∑ i, |(z i:ℝ)| * m.N e (p i) := by
  classical
  suffices ∀ s : Finset P, m.N e (∑ i ∈ s, z i • p i) ≤ ∑ i ∈ s, |(z i:ℝ)| * m.N e (p i)
    from this _
  intro s
  induction s using Finset.induction_on with
  | empty => simp [m.norm_zero st he]
  | @insert i t h ih =>
    rw [Finset.sum_insert h,Finset.sum_insert h]
    exact (m.triangle st he _ _).trans (add_le_add (m.integral st he _ _).le ih)

def raw (e : G) (p : P → G) (x : P → ℝ) : ℝ := by
  classical
  exact if h : Nonempty (Code x) then
    m.N e (h.some.eval p) / h.some.n else 0

theorem raw_eq (st : m.Stable) (he : e ≠ 0) (p : P → G) {x : P → ℝ} (a : Code x) :
    m.raw e p x = m.N e (a.eval p) / a.n := by
  unfold raw
  rw [dite_eq_left (show Nonempty (Code x) from ⟨a⟩)]
  let b := (show Nonempty (Code x) from ⟨a⟩).some
  change m.N e (b.eval p) / b.n = _
  have h : (a.expand _ b.pos).eval p = (b.expand _ a.pos).eval p := by
    unfold Code.eval
    rw [Code.equal _ (b.expand _ a.pos) (Nat.mul_comm b.n a.n)]
  rw [Code.expand_eval,Code.expand_eval] at h
  have k := congrArg (m.N e) h
  rw [m.homogeneous st he,m.homogeneous st he] at k
  rw [div_eq_div_iff (Nat.cast_pos.mpr b.pos).ne' (Nat.cast_pos.mpr a.pos).ne']
  linarith

end OrderModel
end ReasonSpace
