import ReasonSpace.Foundations.Regrouping
import ReasonSpace.Foundations.Questions

/-! A role is a place in an expression. Filling it splices in a supplied
description. Compare names in the spelling, never anonymous individuals
by an extra identity question. Every proposed pairing and question is
checked after the substitutions. -/
namespace ReasonProblem.Roles
open ReasonSpace ReasonSpace.Paper
variable {I J K : Type}

def fill (σ : I → Term J) (t : Term I) := t.eval Term.joint σ

theorem identity (t : Term I) : fill Term.point t = t := by
  induction t with
  | point => rfl
  | joint _ _ l r => exact congrArg₂ Term.joint l r

theorem compose (σ : I → Term J) (τ : J → Term K) (t : Term I) :
    fill τ (fill σ t) = fill (fun i => fill τ (σ i)) t := by
  induction t with
  | point => rfl
  | joint _ _ l r => exact congrArg₂ Term.joint l r

/-- Equal total contributions can be substituted anywhere. -/
theorem respects {σ τ : I → Term J} (same : ∀ i, weights (σ i) = weights (τ i)) (t : Term I) :
    weights (fill σ t) = weights (fill τ t) := by
  induction t with
  | point i => exact same i
  | joint _ _ l r => exact congrArg₂ pair l r

/-- Spell x once for each slot of ys. These are repeated written references.
A repeated reference is never an instruction to pair an individual with itself. -/
def copies (xs ys : List I) := xs.flatMap (fun x => ys.map (fun _ => x))

def row : Term I → List I
  | .point i => [i]
  | .joint l r => copies (row l) (row r) ++ copies (row r) (row l)

theorem slots (xs ys : List I) : (copies xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => simp [copies]
  | cons x xs ih =>
    change ((ys.map fun _ => x) ++ copies xs ys).length = _
    rw [List.length_append,ih,List.length_map,List.length_cons,Nat.succ_mul,Nat.add_comm]

theorem nonempty (t : Term I) : 0 < (row t).length := by
  induction t with
  | point => exact Nat.zero_lt_succ _
  | joint _ _ l r =>
    rw [row,List.length_append,slots,slots]
    exact Nat.add_pos_left (Nat.mul_pos l r) _

variable [DecidableEq I]

theorem copy_count (xs ys : List I) (i : I) :
    (copies xs ys).count i = xs.count i * ys.length := by
  induction xs with
  | nil => simp [copies]
  | cons x xs ih =>
    change ((ys.map fun _ => x) ++ copies xs ys).count i = _
    have expand : ys.map (fun _ => x) = List.replicate ys.length x := by
      clear ih
      induction ys with
      | nil => rfl
      | cons _ _ g => exact congrArg (List.cons x) g
    rw [List.count_append,expand,List.count_replicate,ih,List.count_cons]
    split <;> simp [Nat.add_mul,Nat.add_comm]

theorem tally (t : Term I) (i : I) :
    ((row t).count i : ℝ) = (row t).length * weights t i := by
  induction t with
  | point j =>
    change (([j] : List I).count i : ℝ) = (↑([j] : List I).length : ℝ) * atom j i
    by_cases h : j = i <;> simp [atom_apply,h]
  | joint l r hl hr =>
    change _ = _ * pair (weights l) (weights r) i
    simp only [row,List.count_append,List.length_append,copy_count,slots,pair_apply]
    push_cast
    rw [hl,hr]
    ring

theorem appears (t : Term I) (i : I) : i ∈ row t ↔ 0 < weights t i := by
  have pos : 0 < ((row t).length : ℝ) := by exact_mod_cast nonempty t
  rw [← List.count_pos_iff,← Nat.cast_pos (α := ℝ),tally,mul_pos_iff_of_pos_left pos]

def same (x y : Term I) :=
  (copies (row x) (row y)).isPerm (copies (row y) (row x))

theorem same_iff (x y : Term I) : same x y = true ↔ weights x = weights y := by
  rw [same,List.isPerm_iff,List.perm_iff_count,funext_iff]
  have a : 0 < ((row x).length : ℝ) := by exact_mod_cast nonempty x
  have b : 0 < ((row y).length : ℝ) := by exact_mod_cast nonempty y
  apply forall_congr'
  intro i
  rw [copy_count,copy_count,← Nat.cast_inj (R := ℝ),Nat.cast_mul,Nat.cast_mul,tally,tally]
  constructor
  · intro h
    apply mul_left_cancel₀ (mul_pos a b).ne'
    linarith
  intro e
  rw [e]; ring

def legal : Term I → Bool
  | .point _ => true
  | .joint x y => legal x && legal y && !same x y

theorem legal_iff (t : Term I) : legal t = true ↔ Legal t := by
  induction t with
  | point i => exact ⟨fun _ => .single i,fun _ => rfl⟩
  | joint x y l r =>
    simp only [legal,Bool.and_eq_true,Bool.not_eq_true',← Bool.not_eq_true,
      same_iff,l,r,← Regroup.iff_weights]
    constructor
    · exact fun ⟨⟨a,b⟩,c⟩ => .group a b c
    intro g
    cases g with | group a b c => exact ⟨⟨a,b⟩,c⟩

def chooseThree (p x y : Term I) :=
  (row p).any fun i => (row x).any fun j => (row y).any fun k =>
    decide (i ≠ j ∧ i ≠ k ∧ j ≠ k)

def allowed (p x y : Term I) :=
  legal p && legal x && legal y && !same p x && !same p y && !same x y && chooseThree p x y

theorem allowed_iff [Fintype I] (p x y : Term I) :
    allowed p x y = true ↔ Legal p ∧ Legal x ∧ Legal y ∧
      Ask (weights p) (weights x) (weights y) := by
  simp only [allowed,chooseThree,Bool.and_eq_true,Bool.not_eq_true',← Bool.not_eq_true,
    legal_iff,same_iff,List.any_eq_true,appears,decide_eq_true_eq]
  constructor
  · rintro ⟨⟨⟨⟨⟨⟨a,b⟩,c⟩,d⟩,e⟩,f⟩,i,r,j,s,k,t,u⟩
    exact ⟨a,b,c,valid_weights _,valid_weights _,valid_weights _,d,e,f,i,j,k,r,s,t,u⟩
  rintro ⟨a,b,c,h⟩
  obtain ⟨i,j,k,r,s,t,u⟩ := h.reps
  exact ⟨⟨⟨⟨⟨⟨a,b⟩,c⟩,h.px⟩,h.py⟩,h.xy⟩,i,r,j,s,k,t,u⟩

omit [DecidableEq I] in
/-- Replacing a role by a legal spelling of the same participant preserves
the legality of the full instructions, even if it changes the tree. -/
theorem substitute [DecidableEq J] {σ τ : I → Term J}
    (l : ∀ i, Legal (σ i) ↔ Legal (τ i))
    (e : ∀ i, weights (σ i) = weights (τ i)) (t : Term I) :
    legal (fill σ t) = legal (fill τ t) := by
  induction t with
  | point i => exact Bool.eq_iff_iff.mpr (by rw [legal_iff,legal_iff]; exact l i)
  | joint x y u v =>
    change legal (.joint (fill σ x) (fill σ y)) = legal (.joint (fill τ x) (fill τ y))
    have h : same (fill σ x) (fill σ y) = same (fill τ x) (fill τ y) :=
      Bool.eq_iff_iff.mpr (by rw [same_iff,same_iff,respects e x,respects e y])
    rw [legal,legal,u,v,h]

omit [DecidableEq I] in
theorem question [Fintype J] [DecidableEq J] {σ τ : I → Term J}
    (l : ∀ i, Legal (σ i) ↔ Legal (τ i))
    (e : ∀ i, weights (σ i) = weights (τ i)) (p x y : Term I) :
    allowed (fill σ p) (fill σ x) (fill σ y) = allowed (fill τ p) (fill τ x) (fill τ y) := by
  apply Bool.eq_iff_iff.mpr
  rw [allowed_iff,allowed_iff,respects e p,respects e x,respects e y]
  simp only [← legal_iff,substitute l e]

section Examples
open Term
private def a : Term (Fin 3) := .point 0
private def b : Term (Fin 3) := .point 1
private def c : Term (Fin 3) := .point 2

/-- A role can disappear by regrouping. A valid Collection is still not
a third individual. A shared member need not prevent Participation. -/
theorem examples :
    legal (fill (fun i => if i then joint a b else joint b a)
      (joint (point true) (point false))) = false ∧
    legal (joint a b) = true ∧ allowed a b (joint a b) = false ∧
    allowed a b (joint a c) = true ∧
    same (joint (joint a b) (joint a c)) (joint a (joint b c)) = true := by
  decide
end Examples

end ReasonProblem.Roles
