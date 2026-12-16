import ReasonSpace.Representation.Comparison.Ranking
import ReasonSpace.Representation.Measurement.Measure

noncomputable section
namespace ReasonSpace.Paper.Base
variable {I : Type*} [Fintype I] {s : Laws I} (c : Base s) {x y z u : G I}

def L (x : G I) := {y | c.le y x}
theorem L_le (x y : G I) : c.L x ≤ c.L y ↔ c.le x y :=
  ⟨fun h => h (show x ∈ c.L x from c.refl _),fun h _ g => c.trans g h⟩

abbrev Q := G I ⧸ c.kernel
abbrev proj : G I →+ c.Q := QuotientAddGroup.mk' c.kernel
def rank : c.Q → Set (G I) := Quotient.lift c.L (by
  intro a b h
  have t := (QuotientAddGroup.eq (s := c.kernel)).mp (Quotient.sound h)
  rw [add_comm,← sub_eq_add_neg] at t
  exact Set.ext (fun i => (c.congr t i).2.symm))

theorem vanishes (x : G I) : c.proj x = 0 ↔ x ∈ c.kernel := QuotientAddGroup.eq_zero_iff _

theorem rank_le (x y : G I) : c.rank (c.proj x) ≤ c.rank (c.proj y) ↔ c.le x y := c.L_le x y

theorem decomp (x y : G I) : c.le (x-y) (x+y) ↔ c.B x y := by
  unfold le
  rw [show x-y+(x+y) = x+x by abel,show x+y-(x-y) = y+y by abel,c.double,c.sym,c.double,c.sym]

theorem twice (x y : G I) : c.le (x+x) (y+y) ↔ c.le x y := by
  have a := c.scale (x+x) (y+y) 1
  change c.le (half _) (half _) ↔ _ at a
  rw [half_double,half_double] at a
  exact a.symm

theorem grow (h : c.proj x ≠ 0) : ¬c.le (x+x) x := by
  intro a
  unfold le at a
  rw [show x-(x+x) = -x by abel,← c.flip] at a
  have k := c.add a (c.diag x)
  rw [show -(x+x+x)+x = -x + -x by abel,c.double] at k
  exact h ((c.vanishes _).mpr (s.B_null c.N c.hp _ k))

theorem strict_add (a : ¬c.B (-x) u) (b : c.B y u) : ¬c.B (-(x+y)) u := by
  intro h
  have g := c.add h b
  rw [show -(x+y)+y = -x by abel] at g
  contradiction

theorem ag (x y u : G I) (a : c.le (x-u) (x+u)) (b : c.le (y-u) (y+u)) :
    c.le (x+y-(u+u)) (x+y+(u+u)) ∧
    (¬c.le (x+u) (x-u) → ¬c.le (x+y+(u+u)) (x+y-(u+u))) := by
  have rev (z v : G I) : c.le (z+v) (z-v) ↔ c.B (-z) v := by
    rw [c.flip,← c.decomp,sub_neg_eq_add,← sub_eq_add_neg]
  rw [c.decomp] at a b
  rw [c.decomp,rev,rev,c.sym _ (u+u),c.double,c.sym u (x+y),c.sym _ (u+u),c.double,c.sym u (-(x+y))]
  exact ⟨c.add a b, fun h => c.strict_add h b⟩

theorem agQ (x y u : c.Q)
    (a : c.rank (x-u) ≤ c.rank (x+u)) (b : c.rank (y-u) ≤ c.rank (y+u)) :
    c.rank (x+y-(u+u)) ≤ c.rank (x+y+(u+u)) ∧
    (c.rank (x-u) < c.rank (x+u) → c.rank (x+y-(u+u)) < c.rank (x+y+(u+u))) := by
  rw [lt_iff_le_not_ge,lt_iff_le_not_ge]
  revert a b
  induction x using QuotientAddGroup.induction_on with
  | _ i =>
  induction y using QuotientAddGroup.induction_on with
  | _ j =>
  induction u using QuotientAddGroup.induction_on with
  | _ v =>
    change c.rank (c.proj i - c.proj v) ≤ c.rank (c.proj i + c.proj v) →
      c.rank (c.proj j - c.proj v) ≤ c.rank (c.proj j + c.proj v) →
      c.rank (c.proj i+c.proj j-(c.proj v+c.proj v)) ≤ c.rank (c.proj i+c.proj j+(c.proj v+c.proj v)) ∧
      (_ ∧ ¬c.rank (c.proj i + c.proj v) ≤ c.rank (c.proj i - c.proj v) →
        c.rank (c.proj i+c.proj j-(c.proj v+c.proj v)) ≤ c.rank (c.proj i+c.proj j+(c.proj v+c.proj v)) ∧ ¬c.rank (c.proj i+c.proj j+(c.proj v+c.proj v)) ≤ c.rank (c.proj i+c.proj j-(c.proj v+c.proj v)))
    simp only [← map_add,← map_sub,c.rank_le]
    intro l r
    have d := c.ag i j v l r
    exact ⟨d.1,fun h => ⟨d.1,d.2 h.2⟩⟩

def model : OrderModel c.Q (Set (G I)) where
  L := c.rank
  total x y := QuotientAddGroup.induction_on x fun i => QuotientAddGroup.induction_on y fun j =>
    (c.total i j).imp (c.rank_le ..).mpr (c.rank_le ..).mpr
  least x := QuotientAddGroup.induction_on x fun i => (c.rank_le 0 i).mpr (c.least i)
  even := by
    intro x
    induction x using QuotientAddGroup.induction_on with
    | _ i =>
      change c.rank (-c.proj i) = _
      rw [← map_neg]
      exact le_antisymm ((c.rank_le (-i) i).mpr ((c.even ..).mpr (c.refl _)))
        ((c.rank_le i (-i)).mpr ((c.even ..).mp (c.refl _)))
  grow := by
    intro x
    induction x using QuotientAddGroup.induction_on with
    | _ i =>
      change c.proj i ≠ 0 → c.rank (c.proj i) < c.rank (c.proj i+c.proj i)
      rw [← map_add,lt_iff_le_not_ge,c.rank_le,c.rank_le]
      intro h
      exact ⟨(c.total ..).resolve_right (c.grow h),c.grow h⟩
  twice := by
    intro x y
    induction x using QuotientAddGroup.induction_on with
    | _ i =>
    induction y using QuotientAddGroup.induction_on with
    | _ j =>
      change c.rank (c.proj i+c.proj i) ≤ c.rank (c.proj j+c.proj j) ↔
        c.rank (c.proj i) ≤ c.rank (c.proj j)
      rw [← map_add,← map_add,c.rank_le,c.rank_le,c.twice]
  agree := fun _ _ _ _ _ _ _ => c.agQ _ _ _

end ReasonSpace.Paper.Base
