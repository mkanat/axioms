import Knowing.Geometry

/-! # Strict decisions with common anchors are homogeneous inequalities -/

open ReasonSpace ReasonSpace.Paper
noncomputable section
namespace Knowing.Scores

variable {I : Type} [Fintype I]

def group : Term I → W (Label I)
  | .point i => subject i
  | .joint a b => pair (group a) (group b)

def value (x : I → ℝ) : Term I → ℝ
  | .point i => x i
  | .joint a b => (value x a + value x b)/2

theorem legal (u : Term I) : Ask (group u) (anchor true) (anchor false) := by
  classical
  have aux : Valid (group u) ∧ ∃ i, 0 < group u (.inr i) := by
    induction u with
    | point i => exact ⟨atom_valid _,i,by simp [group,subject]⟩
    | joint a b ha hb =>
      obtain ⟨i,hi⟩ := ha.2
      exact ⟨ha.1.pairing hb.1,i,by
        rw [group,pair_apply]
        exact half_pos (add_pos_of_pos_of_nonneg hi (hb.1.nn _))⟩
  obtain ⟨v,i,h⟩ := aux
  have diff (b : Bool) : group u ≠ anchor b := by
    intro eq
    simp [eq,anchor] at h
  exact ⟨v,atom_valid _,atom_valid _,diff _,diff _,atom_inj.ne (by simp),
    .inr i,.inl true,.inl false,h,by simp [anchor],by simp [anchor],by simp,by simp,by simp⟩

variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

def scalar (p : Label I → E) (i : I) :=
  dist (p (.inr i)) (p (.inl false))^2 - dist (p (.inr i)) (p (.inl true))^2

theorem measured (p : Label I → E) (u : Term I) :
    value (scalar p) u =
      dist (mark p (group u)) (mark p (anchor false))^2 -
      dist (mark p (group u)) (mark p (anchor true))^2 := by
  induction u with
  | point i => simp [group,subject,anchor,value,scalar]
  | joint a b ha hb =>
    rw [value,ha,hb,group,mark_pair,ReasonSpace.median,ReasonSpace.median]
    ring

def satisfies (s : Laws (Label I)) (b : Bool) (u : Term I) :=
  s.favors (group u) (anchor b) (anchor (!b))

def sign (b : Bool) (r : ℝ) := if b then 0 < r else r < 0

theorem read {p : Label I → E} {s : Laws (Label I)} (h : RepresentsAll p s)
    (b : Bool) (u : Term I) : satisfies s b u ↔ sign b (value (scalar p) u) := by
  rw [measured]
  cases b
  · simp only [satisfies,Bool.not_false, h.favors (legal u).rev,sign,Bool.false_eq_true,
      ite_false,sub_neg,dist_sq_lt]
  · simp only [satisfies,Bool.not_true,h.favors (legal u),sign,ite_true,sub_pos,dist_sq_lt]

/-- Equality of the two sets of simultaneous answer profiles, including ties
(where neither strict sign holds). This also transports forced reply queries. -/
theorem profiles (T : (Bool → Term I → Prop) → Prop) :
    (∃ s : Laws (Label I), T (satisfies s)) ↔
    ∃ x : I → ℝ, T (fun b u => sign b (value x u)) := by
  constructor
  · rintro ⟨s,ok⟩
    obtain ⟨V, grp, ip, _, _, p, h⟩ := s.representation
    have e : satisfies s = fun b u => sign b (value (scalar p) u) :=
      funext fun b => funext fun u => propext (read h b u)
    exact ⟨scalar p,by rw [← e]; exact ok⟩
  · rintro ⟨x,ok⟩
    obtain ⟨p,inj,h⟩ := arbitrary x
    have e : scalar p = x := funext h
    have r : satisfies (ofDrawing p inj) = fun b u => sign b (value (scalar p) u) :=
      funext fun b => funext fun u => propext (read (converse p inj) b u)
    exact ⟨ofDrawing p inj,by rw [r,e]; exact ok⟩

/-- All decisions, including subsequent activations, hold in one and the same space. -/
theorem exact (requests : Bool → Term I → Prop) :
    (∃ s : Laws (Label I), ∀ b u, requests b u → satisfies s b u) ↔
    ∃ x : I → ℝ, ∀ b u, requests b u → sign b (value x u) :=
  profiles (fun r => ∀ b u, requests b u → r b u)

end Knowing.Scores
