import ReasonProblem.Freedom.Upper

/-! There is a pair of parameters between the two trimmed windows
that give different answers at every position, including the first.
Any question distinguishing the pair is constant on both subwindows. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Possibility Reader Completions
noncomputable section
variable {J : Type} [Fintype J] {C : Laws J → Prop} {p : Path C}
    {u : Span} {w : PairOf J} {d : Triple J} {s : Laws J}

theorem above (h : Represents d w u) (v : u.right < rel d s) (n : ℕ) :
    digits d w s n = true := by
  have b {w : PairOf J} {u : Span} (h : Represents d w u) (v : u.right < rel d s) :
      ask d s (middle w) = true :=
    ite_eq_right (mt (h.center.weak h.positive s).mp
      (not_le.mpr ((halves h.live).2.trans v)))
  induction n generalizing u w with
  | zero => exact b h v
  | succ n ih =>
    rw [after,b h v]
    exact ih (h.keep true) ((next h.live true).2.2.2.trans v)

theorem below (h : Represents d w u) (v : rel d s < u.left) (n : ℕ) :
    digits d w s n = false := by
  have b {w : PairOf J} {u : Span} (h : Represents d w u) (v : rel d s < u.left) :
      ask d s (middle w) = false :=
    ite_eq_left ((h.center.weak h.positive s).mpr (v.trans (halves h.live).1).le)
  induction n generalizing u w with
  | zero => exact b h v
  | succ n ih =>
    rw [after,b h v]
    exact ih (h.keep false) (v.trans (next h.live false).2.2.1)

theorem unlike (h : Represents p.d w u) (m : Within p u) :
    ∃ x y, In u x ∧ In u y ∧ (child u false).right < x ∧
      x < mid u ∧ mid u < y ∧ y < (child u true).left ∧
      ∀ n, digits p.d w (p.f x) n ≠ digits p.d w (p.f y) n := by
  have l := next h.live false
  have r := next h.live true
  obtain ⟨x,a,b⟩ := exists_between (show (child u false).right < mid u from l.2.1.2)
  obtain ⟨y,e,f⟩ := exists_between (show mid u < (child u true).left from r.2.1.1)
  have k := halves h.live
  have z : In u x := ⟨l.2.2.1.trans ((show _ < _ from l.1).trans a),b.trans k.2⟩
  have t : In u y := ⟨k.1.trans e,f.trans ((show _ < _ from r.1).trans r.2.2.2)⟩
  have fx := p.reads x (m.contains z)
  have fy := p.reads y (m.contains t)
  have firstX : ask p.d (p.f x) (middle w) = false :=
    ite_eq_left ((h.center.weak h.positive _).mpr (fx.trans_le b.le))
  have firstY : ask p.d (p.f y) (middle w) = true :=
    ite_eq_right (mt (h.center.weak h.positive _).mp (not_le.mpr (e.trans_eq fy.symm)))
  refine ⟨x,y,z,t,a,b,e,f,?_⟩
  rintro (_|n)
  · rw [first,first,firstX,firstY]
    decide
  rw [after,after,firstX,firstY,above (h.keep false) (a.trans_eq fx.symm),
    below (h.keep true) (fy.trans_lt f)]
  decide

def Constant (p : Path C) (u : Span) (q : Question J) :=
  ∀ x y, In u x → In u y → answer (p.f x) q = answer (p.f y) q

theorem outer (h : Live u) (m : Within p u) (q : Question J) {x y : ℝ}
    (a : In u x) (b : In u y) (k : answer (p.f x) q ≠ answer (p.f y) q)
    (c : Bool)
    (side : (child u c).right < min x y ∨ max x y < (child u c).left) :
    Constant p (child u c) q := by
  obtain ⟨A,B,g⟩ := p.affine q
  have hx := m.contains a
  have hy := m.contains b
  have contradictionAt (t : ℝ) (l : 0 < t) (v : Bool) (i : Side t v x) (j : Side t v y) :
      ∃ z, ∀ r ∈ Set.Ioo p.lo p.hi, Side t (!v) r → answer (p.f r) q = z := by
    obtain ⟨e,z,yz⟩ := same_sign A B t l
    have eq (r) (u : r ∈ Set.Ioo p.lo p.hi) (w : Side t e r) : answer (p.f r) q = z :=
      (g _ u).trans (yz r (p.pos.trans u.1) w)
    have diff : e ≠ v := by
      rintro rfl
      exact k ((eq x hx i).trans (eq y hy j).symm)
    have d : e = !v := by cases e <;> cases v <;> trivial
    exact ⟨z,d ▸ eq⟩
  have v := m.more h c
  have l := p.pos.trans v.1
  intro r s i j
  rcases side with left|right
  · obtain ⟨z,e⟩ := contradictionAt _ (l.trans (next h c).1) true
      (left.trans_le (min_le_left _ _)) (left.trans_le (min_le_right _ _))
    exact (e _ (v.contains i) i.2).trans (e _ (v.contains j) j.2).symm
  obtain ⟨z,e⟩ := contradictionAt _ l false
    ((le_max_left _ _).trans_lt right) ((le_max_right _ _).trans_lt right)
  exact (e _ (v.contains i) i.1).trans (e _ (v.contains j) j.1).symm

end
end ReasonProblem.Freedom
