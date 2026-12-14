import ReasonSpace.Geometry
import ReasonSpace.Continuation

noncomputable section
namespace ReasonSpace
variable {V P : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

abbrev value (p : P → V) (t : Term P) := t.eval (midpoint ℝ) p

/-- Two *different* unordered pairs, each with distinct endpoints. -/
structure Question (P : Type*) where
  a : Term P
  b : Term P
  c : Term P
  d : Term P

def Legal (a b c d : V) : Prop :=
  a ≠ b ∧ c ≠ d ∧ ¬(a = c ∧ b = d) ∧ ¬(a = d ∧ b = c)

def Question.holds (q : Question P) (p : P → V) :=
  Legal (value p q.a) (value p q.b) (value p q.c) (value p q.d) ∧
  dist (value p q.a) (value p q.b) = dist (value p q.c) (value p q.d)

/-- A change of contribution can be encoded at every sufficiently small scale. -/
def Encodes (w : (P → V) → V) :=
  ∃ k : ℕ, ∀ n ≥ k, ∃ a b : Term P, ∀ p, (2:ℝ)^n • (value p a - value p b) = w p

namespace Encodes

theorem base (x y : P) : Encodes (fun p : P → V => p x - p y) := by
  refine ⟨0,fun n _ => ?_⟩
  induction n with
  | zero => exact ⟨.point x,.point y, fun p => by simp [value,Term.eval]⟩
  | succ n ih =>
    obtain ⟨a,b,h⟩ := ih (Nat.zero_le n)
    refine ⟨.joint a a,.joint b a,fun p => ?_⟩
    change (2:ℝ)^n.succ • (midpoint ℝ (value p a) (value p a) -
      midpoint ℝ (value p b) (value p a)) = _
    rw [← h p, pow_succ, midpoint_eq_smul_add, midpoint_eq_smul_add, invOf_eq_inv]
    module

variable {w u : (P → V) → V}

theorem neg (h : Encodes w) : Encodes (fun p => -w p) := by
  obtain ⟨k,h⟩ := h
  refine ⟨k,fun n hn => ?_⟩
  obtain ⟨a,b,e⟩ := h n hn
  exact ⟨b,a,fun p => by dsimp only; rw [← e p, ← smul_neg, neg_sub]⟩

theorem add (h : Encodes w) (g : Encodes u) : Encodes (fun p => w p + u p) := by
  obtain ⟨k,h⟩ := h
  obtain ⟨l,g⟩ := g
  refine ⟨max k l + 1,fun n hn => ?_⟩
  cases n with
  | zero => omega
  | succ n =>
    obtain ⟨a,b,e⟩ := h n (by omega)
    obtain ⟨c,d,f⟩ := g n (by omega)
    refine ⟨.joint a c,.joint b d,fun p => ?_⟩
    change (2:ℝ)^n.succ • (midpoint ℝ (value p a) (value p c) -
      midpoint ℝ (value p b) (value p d)) = _
    dsimp only
    rw [← e p, ← f p, pow_succ, midpoint_eq_smul_add, midpoint_eq_smul_add, invOf_eq_inv]
    module

theorem nat (h : Encodes w) (n : ℕ) : Encodes (fun p => (n:ℝ) • w p) := by
  induction n with
  | zero => simpa using h.add h.neg
  | succ n ih => simpa [add_smul] using ih.add h

theorem int (h : Encodes w) (n : ℤ) : Encodes (fun p => (n:ℝ) • w p) := by
  cases n with
  | ofNat n => simpa using h.nat n
  | negSucc n => simpa [add_smul, add_comm] using (h.nat (n+1)).neg

theorem sum {I : Type*} (S : Finset I) (f : I → (P → V) → V)
    (h : ∀ i, Encodes (f i)) (z : P) : Encodes (fun p => ∑ i ∈ S, f i p) := by
  classical
  induction S using Finset.induction_on with
  | empty => simpa using (base (V := V) z z)
  | @insert i t hi ih => simpa [hi] using (h i).add ih

end Encodes

private theorem shift_legal (x y a b : V) (xy : x ≠ y) (ab : a ≠ b) :
    Legal (midpoint ℝ x a) (midpoint ℝ y a) (midpoint ℝ x b) (midpoint ℝ y b) := by
  have inj (t : V) : Function.Injective (fun z => midpoint ℝ z t) := (euclidean V).cancel t
  refine ⟨(inj a).ne xy,(inj b).ne xy,?_,?_⟩
  · rintro ⟨h,_⟩
    rw [midpoint_comm x a, midpoint_comm x b] at h
    exact ab (inj x h)
  · rintro ⟨h,k⟩
    apply ab
    have g := (euclidean V).swap_available ab x y
    exact (g.elim (fun n => n k) (fun n => n h.symm)).elim

def probe (i j a b : Term P) (x y : P) : Question P :=
  ⟨.joint (.joint i (.point x)) a, .joint (.joint j (.point y)) a,
   .joint (.joint i (.point x)) b, .joint (.joint i (.point y)) b⟩

theorem probe_iff (i j a b c d : Term P) (x y : P) (p : P → V)
    (xy : p x ≠ p y) (ab : value p a ≠ value p b) (cd : value p c ≠ value p d) :
    (probe i j a b x y).holds p ∧ (probe i j c d y x).holds p ↔ value p i = value p j := by
  let r := value p i
  let s := value p j
  have eq (u v : P) :
      dist (midpoint ℝ r (p u)) (midpoint ℝ s (p v)) =
      ‖r-s+(p u-p v)‖ / 2 := by
    rw [dist_eq_norm, midpoint_eq_smul_add, midpoint_eq_smul_add, invOf_eq_inv,
      ← smul_sub, show r+p u-(s+p v) = r-s+(p u-p v) by abel, norm_smul, Real.norm_eq_abs]
    norm_num
    ring
  have arm (u v : P) :
      dist (midpoint ℝ r (p u)) (midpoint ℝ r (p v)) = ‖p u-p v‖ / 2 := by
    rw [midpoint_comm r,midpoint_comm r,mid_dist,dist_eq_norm]
  constructor
  · rintro ⟨⟨_,h⟩,⟨_,k⟩⟩
    simp only [probe, value, Term.eval, mid_dist] at h k
    unfold r s value at eq
    unfold r value at arm
    rw [eq,arm] at h k
    rw [show p y-p x = -(p x-p y) by abel, norm_neg, ← sub_eq_add_neg] at k
    exact (two_ties _ _ (p x-p y)).mp ⟨by linarith,by linarith⟩
  · intro e
    have aux (a b : Term P) (ab : value p a ≠ value p b) (u v : P) (ne : p u ≠ p v) : (probe i j a b u v).holds p := by
      have h : midpoint ℝ r (p u) ≠ midpoint ℝ r (p v) := by
        rw [midpoint_comm r,midpoint_comm r]
        exact ((euclidean V).cancel r).ne ne
      simp only [Question.holds, probe, value, Term.eval, mid_dist]
      unfold value at e
      rw [← e]
      exact ⟨shift_legal _ _ _ _ h ab,rfl⟩
    exact ⟨aux a b ab x y xy,aux c d cd y x xy.symm⟩

/-- Rational affine target expressed relative to an old label o, with a
common positive denominator. Both requests are finite trees on old labels
and the one new label. The same trees work for all placements. -/
theorem rational_request (S : Finset P) (c : P → ℤ) (n : ℕ) (hn : 0 < n) (o y : P) :
    ∃ q r : Question (Option P), ∀ (p : P → V) (x : V), p o ≠ p y →
      (q.holds (System.insert p x) ∧ r.holds (System.insert p x) ↔
        x = p o + (n:ℝ)⁻¹ • ∑ i ∈ S, (c i:ℝ) • (p i - p o)) := by
  have h := (Encodes.base (V := V) none (some o)).nat n
  have k := Encodes.sum S _ (fun i => (Encodes.base (V := V) (some i) (some o)).int (c i)) none
  obtain ⟨m,g⟩ := h.add k.neg
  obtain ⟨a,b,e⟩ := g m le_rfl
  refine ⟨probe a b (.point (some o)) (.point (some y)) (some o) (some y),
    probe a b (.point (some o)) (.point (some y)) (some y) (some o), fun p x xy => ?_⟩
  rw [probe_iff a b (.point (some o)) (.point (some y))
    (.point (some o)) (.point (some y)) (some o) (some y) (System.insert p x) xy xy xy]
  have hf := e (System.insert p x)
  simp only [System.insert] at hf
  rw [← sub_eq_zero, ← smul_eq_zero_iff_right (by positivity : (2:ℝ)^m ≠ 0), hf,
    ← sub_eq_add_neg, sub_eq_zero, ← eq_inv_smul_iff₀ (by positivity : (n:ℝ) ≠ 0)]
  rw [sub_eq_iff_eq_add,add_comm]

end ReasonSpace
