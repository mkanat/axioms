import ReasonProblem.Interpret.Names
import ReasonProblem.Signed.Points

/-! Embed balances into the real line for comparison, and compare
their order with the cuts in the infinity paper. -/
namespace ReasonProblem.Interpret
noncomputable section
open Current CollectionOrderSyntax CollectionRatioSyntax MeasureNotation BalanceNotation
  Measure Measure.Balance

def value (x : Balance) := real x.credit - real x.debit

theorem le_balance (x y : Balance) : x ≤ₛ y ↔ value x ≤ value y := by
  rw [Balance.Le,le_name,real_add,real_add,value,value]
  constructor <;> intro h <;> linarith

theorem lt_balance (x y : Balance) : x <ₛ y ↔ value x < value y := by
  rw [Balance.Apart,lt_name,real_add,real_add,value,value]
  constructor <;> intro h <;> linarith

theorem eq_balance (x y : Balance) : x ≃ₛ y ↔ value x = value y :=
  (and_congr (le_balance _ _) (le_balance _ _)).trans le_antisymm_iff.symm

theorem embed_real (x : Name) : value (embed x) = real x := by
  change real x - real Name.zeroName = _
  rw [real_zero,sub_zero]

theorem value_add (x y : Balance) : value (x +ₛ y) = value x + value y := by
  unfold value Balance.sum
  dsimp
  rw [real_add,real_add]
  ring

theorem value_neg (x : Balance) : value x.neg = -value x := (neg_sub _ _).symm

theorem value_mul (x y : Balance) : value (x *ₛ y) = value x * value y := by
  unfold value Balance.product
  dsimp
  rw [real_add,real_add,real_mul,real_mul,real_mul,real_mul]
  ring

theorem value_inverse {x : Balance} (h : Balance.Nonzero x) :
    value h.reciprocal = (value x)⁻¹ := by
  have e := (eq_balance _ _).mp h.identity
  rw [value_mul,Balance.unit,embed_real,real_one] at e
  exact eq_inv_of_mul_eq_one_right e

def cut (x : Balance) := Numbers.lowerCut (value x)

theorem le_cut (x y : Balance) : x ≤ₛ y ↔ (cut x).below ⊆ (cut y).below :=
  (le_balance _ _).trans (Numbers.recognizes_order _ _).symm

theorem eq_cut (x y : Balance) : x ≃ₛ y ↔ cut x = cut y :=
  (eq_balance _ _).trans Numbers.real_line.injective.eq_iff.symm

theorem point_eq (a b : Ratio) : value (point a b) = number a - number b := by
  change real (Name.exactRatio a) - real (Name.exactRatio b) = _
  rw [constant,constant]

theorem rational (q : ℚ) : ∃ a b, value (point a b) = q := by
  rcases le_total 0 q with h|h
  · obtain ⟨a,e⟩ := all_ratios q h
    exact ⟨a,Ratio.none,by rw [point_eq,e,none,sub_zero]⟩
  obtain ⟨b,e⟩ := all_ratios (-q) (neg_nonneg.mpr h)
  exact ⟨Ratio.none,b,by rw [point_eq,e,none,Rat.cast_neg,zero_sub,neg_neg]⟩

theorem dense {a b : ℝ} (e : a < b) : ∃ x, a < value x ∧ value x < b := by
  obtain ⟨q,k,h⟩ := exists_rat_btwn e
  obtain ⟨_,_,m⟩ := rational q
  exact ⟨_,k.trans_eq m.symm,m.trans_lt h⟩

theorem within (x y : Balance) (r : Ratio) : x.Within y r ↔ value x ≤ value y + number r := by
  rw [Balance.Within,le_balance,value_add,embed_real,constant]

theorem close (x y : Balance) (n : Count) :
    x.Close y n ↔ |value x - value y| ≤ number (Ratio.eps n) := by
  rw [Close,within,within,abs_le]
  constructor <;> rintro ⟨h,k⟩ <;> constructor <;> linarith

theorem least {I : Type} (F : I → Balance) (x : Balance) :
    LeastOf F x ↔ IsLUB (Set.range (fun i => value (F i))) (value x) := by
  have above (u : Balance) :
      AboveAll F u ↔ value u ∈ upperBounds (Set.range (fun i => value (F i))) :=
    ⟨by rintro h _ ⟨i,rfl⟩; exact (le_balance _ _).mp (h i),
     fun h i => (le_balance _ _).mpr (h ⟨i,rfl⟩)⟩
  constructor
  · intro h
    refine ⟨(above x).mp h.1,?_⟩
    intro b k
    by_contra! lt
    obtain ⟨u,a,e⟩ := dense lt
    exact e.not_ge ((le_balance _ _).mp (h.2 u ((above u).mpr fun _ t => (k t).trans a.le)))
  intro h
  exact ⟨(above x).mpr h.1,fun y k => (le_balance _ _).mpr (h.2 ((above y).mp k))⟩

end
end ReasonProblem.Interpret
