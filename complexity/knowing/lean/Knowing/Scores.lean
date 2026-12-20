import Knowing.Geometry

/-! # Strict decisions with common anchors are homogeneous inequalities -/

open ReasonSpace ReasonSpace.Paper
noncomputable section
namespace Knowing.Scores

variable {I : Type} [Fintype I]

def group : Term I → Term (Label I)
  | .point i => subject i
  | .joint a b => .joint (group a) (group b)

def value (x : I → ℝ) : Term I → ℝ
  | .point i => x i
  | .joint a b => (value x a + value x b)/2

theorem legal (u : Term I) (b : Bool) : Permitted (group u) (anchor b) (anchor (!b)) := by
  induction u with
  | point i => exact permitted i b
  | joint a c ha hc =>
    have f := (permitted_iff ..).mp ha
    have g := (permitted_iff ..).mp hc
    obtain ⟨i,j,k,x,y,z,h⟩ := f.reps
    apply (permitted_iff ..).mpr
    rw [group,weights_joint]
    have pos := pair_pos_left x (g.subject.nn _)
    change 0 < atom (.inl b : Label I) j at y
    change 0 < atom (.inl (!b) : Label I) k at z
    classical
    simp only [atom_apply] at y z
    split at y <;> simp at y
    split at z <;> simp at z
    subst j
    subst k
    exact ⟨f.subject.pairing g.subject,f.first,f.second,(apart _ h.1.symm pos).symm,
      (apart _ h.2.1.symm pos).symm,f.xy,_,_,_,pos,pos_atom _,pos_atom _,h⟩

variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

def scalar (p : Label I → E) (i : I) :=
  dist (p (.inr i)) (p (.inl false))^2 - dist (p (.inr i)) (p (.inl true))^2

omit [Fintype I] in
theorem measured (p : Label I → E) (u : Term I) :
    value (scalar p) u =
      dist ((group u).eval (midpoint ℝ) p) (p (.inl false))^2 -
      dist ((group u).eval (midpoint ℝ) p) (p (.inl true))^2 := by
  induction u with
  | point i => rfl
  | joint a b ha hb =>
    rw [value,ha,hb,group,Term.eval,ReasonSpace.median,ReasonSpace.median]
    ring

def satisfies (s : Completion I) (b : Bool) (u : Term I) :=
  s.val (group u) (anchor b) (anchor (!b)) ∧ ¬s.val (group u) (anchor (!b)) (anchor b)

def sign (b : Bool) (r : ℝ) := if b then 0 < r else r < 0

theorem read {p : Label I → E} {s : Completion I} (h : s.val = drawingAnswers p)
    (b : Bool) (u : Term I) : satisfies s b u ↔ sign b (value (scalar p) u) := by
  have yes := legal u true
  have no := legal u false
  simp only [Bool.not_true,Bool.not_false] at yes no
  rw [measured]
  cases b <;>
    simp only [satisfies,Bool.not_false,Bool.not_true,h,drawingAnswers,yes,no,true_and] <;>
    simp only [
      anchor,Term.eval,sign,Bool.false_eq_true,ite_false,ite_true,sub_neg,sub_pos,
      dist_sq_lt] <;> rw [lt_iff_le_not_ge]

/-- Equality of the two sets of simultaneous answer profiles, including ties
(where neither strict sign holds). This also transports forced reply queries. -/
theorem profiles (T : (Bool → Term I → Prop) → Prop) :
    (∃ s : Completion I, T (satisfies s)) ↔
    ∃ x : I → ℝ, T (fun b u => sign b (value x u)) := by
  constructor
  · rintro ⟨s,ok⟩
    obtain ⟨V, grp, ip, _, _, p, _, h⟩ := s.property.representation
    have e : satisfies s = fun b u => sign b (value (scalar p) u) :=
      funext fun b => funext fun u => propext (read h b u)
    exact ⟨scalar p,by rw [← e]; exact ok⟩
  · rintro ⟨x,ok⟩
    obtain ⟨p,inj,h⟩ := arbitrary x
    have e : scalar p = x := funext h
    let s : Completion I := ⟨drawingAnswers p, rules_of_drawing p inj⟩
    have r : satisfies s = fun b u => sign b (value (scalar p) u) :=
      funext fun b => funext fun u => propext (read (s := s) (p := p) rfl b u)
    exact ⟨s,by rw [r,e]; exact ok⟩

/-- All decisions, including subsequent activations, hold in one and the same space. -/
theorem exact (requests : Bool → Term I → Prop) :
    (∃ s : Completion I, ∀ b u, requests b u → satisfies s b u) ↔
    ∃ x : I → ℝ, ∀ b u, requests b u → sign b (value x u) :=
  profiles (fun r => ∀ b u, requests b u → r b u)

end Knowing.Scores
