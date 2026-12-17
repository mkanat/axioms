import Knowing.WalkEquations

/-! # Completing any prescribed graph on the nonpivot vertices -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity Matrix

variable {V I : Type} [Fintype V] [Fintype I] [DecidableEq I] [DecidableEq V]
variable {R T : Matrix V I F} {L : Matrix I V F} {B : Matrix V V F}

theorem projected (h : L*R=1) : (1 + R*L)*R = 0 := by
  rw [Matrix.add_mul,Matrix.one_mul,Matrix.mul_assoc,h,Matrix.mul_one]
  exact Matrix.ext fun _ _ => twice _

theorem complete_free (h : L*R=1) (zero : Rᵀ*T=0) (b : Simple B) :
    ∃ A : Matrix V V F, Simple A ∧ A*R=T ∧
      ∀ v w, (∀ i, L i v=0) → (∀ i, L i w=0) → A v w=B v w := by
  let Q : Matrix V V F := 1 + R*L
  refine ⟨T*L + (T*L)ᵀ + Qᵀ*B*Q, (symm_sum _).plus (b.congr Q), ?_, ?_⟩
  · have eq : Tᵀ*R=0 := by
      simpa only [transpose_mul,transpose_transpose,transpose_zero] using congrArg transpose zero
    have qr : Q*R=0 := projected h
    simp only [Matrix.add_mul,transpose_mul,Matrix.mul_assoc,qr,h,eq,Matrix.mul_zero,
      Matrix.mul_one,add_zero]
  intro v w hv hw
  have column (a : V) (ha : ∀ i, L i a=0) (i : V) : Q i a = (1 : Matrix V V F) i a := by
    simp [Q,Matrix.mul_apply,ha]
  simp [Matrix.mul_apply,Matrix.one_apply,hv,hw,column v hv,column w hw]

omit [DecidableEq V] in
theorem walk_zero (h : Simple B) (k : ℕ) :
    let R : Matrix V (Fin k) F := Matrix.of fun v i => walk B i.val v
    let T : Matrix V (Fin k) F := Matrix.of fun v i => walk B (i.val+1) v
    Rᵀ*T=0 := by
  intro R T
  ext i j
  change ∑ v, walk B i.val v * walk B (j.val+1) v = 0
  by_cases p : i.val ≤ j.val+1
  · exact (dot_swap _ _).trans (walk_constraints h j.val i.val p)
  obtain ⟨t,eq⟩ : ∃ t, i.val = t+1 := ⟨i.val-1,by omega⟩
  rw [eq]
  exact walk_constraints h t (j.val+1) (by omega)

omit [DecidableEq V] in
theorem Clean.left_inverse (ok : Clean R) : ∃ J : Matrix I V F, J*R=1 := by
  have rows (i : I) : ∃ x : V → F, evaluate R x = (1 : Matrix I I F) i := by
    have pos : 0 < 2^Fintype.card I * (fiber R ((1 : Matrix I I F) i)).card := by
      rw [ok.count]
      positivity
    obtain ⟨x,hx⟩ := card_pos.mp (Nat.pos_of_mul_pos_left pos)
    exact ⟨x,(mem_filter.mp hx).2⟩
  choose s hs using rows
  exact ⟨Matrix.of s, Matrix.ext fun i j => congrFun (hs i) j⟩

omit [DecidableEq V] in
theorem realized (u : ℕ → V → F) (k : ℕ) (a : u 0 = fun _ => 1)
    (next : B * (Matrix.of fun v (i : Fin k) => u i.val v) =
      Matrix.of fun v (i : Fin k) => u (i.val+1) v) :
    ∀ i, i ≤ k → walk B i = u i := by
  intro i
  induction i with
  | zero => exact fun _ => a.symm
  | succ i ih =>
    intro le
    rw [walk,ih (by omega)]
    exact funext fun v => congrArg (fun M => M v ⟨i,le⟩) next

end Knowing.Unnamed
