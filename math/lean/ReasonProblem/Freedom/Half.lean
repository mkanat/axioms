import ReasonProblem.Freedom.Patterns

/-! Along the constructed interval an arbitrary permitted question
can change sign only once. At least one open half, including its entire
trimmed subinterval, has constant answers. -/
namespace ReasonProblem.Freedom
open Completions Possibility
noncomputable section

def Side (m : ℝ) (b : Bool) (r : ℝ) := if b then m < r else r < m

theorem side_of {u : Span} {b : Bool} {r : ℝ} (h : Live u) (k : In (child u b) r) :
    Side (mid u) b r := by
  have v := (next h b).2.1.encloses k
  cases b
  · exact v.2
  exact v.1

theorem same_sign (a b m : ℝ) (p : 0 < m) :
    ∃ c y, ∀ r, 0 < r → Side m c r → sign (a+b*r^2) = y := by
  have down (x y) (l : 0 < x) (h : x < y) (k : b < 0) :
      a+b*y^2 < a+b*x^2 :=
    add_lt_add_right (mul_lt_mul_of_neg_left
      (pow_lt_pow_left₀ h l.le (by decide : 2 ≠ 0)) k) _
  have up (x y) (l : 0 < x) (h : x < y) (k : 0 < b) :
      a+b*x^2 < a+b*y^2 :=
    add_lt_add_right (mul_lt_mul_of_pos_left
      (pow_lt_pow_left₀ h l.le (by decide : 2 ≠ 0)) k) _
  have neg {r : ℝ} (e : r < 0) : sign r = (False,True) := by simp [sign,e.le,not_le.mpr e]
  have pos {r : ℝ} (e : 0 < r) : sign r = (True,False) := by simp [sign,e.le,not_le.mpr e]
  rcases lt_trichotomy b 0 with k|rfl|k
  · rcases le_total 0 (a+b*m^2) with e|e
    · exact ⟨false,_,fun r l h => pos (e.trans_lt (down r m l h k))⟩
    exact ⟨true,_,fun r _ h => neg ((down m r p h k).trans_le e)⟩
  · exact ⟨false,sign a,fun r _ _ => by simp⟩
  rcases le_total 0 (a+b*m^2) with e|e
  · exact ⟨true,_,fun r _ h => pos (e.trans_lt (up m r p h k))⟩
  exact ⟨false,_,fun r l h => neg ((up r m l h k).trans_le e)⟩

variable {J : Type} [Fintype J] {C : ReasonSpace.Paper.Laws J → Prop}
  {p : Path C} {u : Span}

theorem constant_side (g : Within p u) (h : Live u) (q : Question J) :
    ∃ b y, ∀ r, In (child u b) r → answer (p.f r) q = y := by
  obtain ⟨a,b,z⟩ := p.affine q
  obtain ⟨c,y,e⟩ := same_sign a b (mid u) (p.pos.trans (g.1.trans (halves h).1))
  refine ⟨c,y,fun r k => ?_⟩
  have v := (g.more h c).contains k
  exact (z r v).trans (e r (p.pos.trans v.1) (side_of h k))

end
end ReasonProblem.Freedom
