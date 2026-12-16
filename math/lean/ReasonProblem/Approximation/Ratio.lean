import ReasonProblem.Approximation.Products

/-! Nonnegative ratios. The second entry describes one fewer step
than the denominator. Every pair of numerals is usable. -/
namespace ReasonProblem
open Current CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Ratio where
  num : Count
  tail : Count

namespace Ratio

def den (a : Ratio) := next a.tail
def whole (n : Count) : Ratio := ⟨n,zero⟩
def none := whole zero
def one := whole (next zero)
def eps (k : Count) : Ratio := ⟨next zero,k⟩

def Le (a b : Ratio) := a.num *ₙ b.den ≤ₙ b.num *ₙ a.den
def Lt (a b : Ratio) := a.num *ₙ b.den <ₙ b.num *ₙ a.den
def Same (a b : Ratio) := Le a b ∧ Le b a
def test (a b : Ratio) := Quantity.below (a.num *ₙ b.den) (b.num *ₙ a.den)

def productTail (x y : Count) := y +ₙ x *ₙ next y
def add (a b : Ratio) : Ratio :=
  ⟨a.num *ₙ b.den +ₙ b.num *ₙ a.den,productTail a.tail b.tail⟩
def mul (a b : Ratio) : Ratio := ⟨a.num *ₙ b.num,productTail a.tail b.tail⟩
def sub (a b : Ratio) : Ratio :=
  ⟨Quantity.cut (a.num *ₙ b.den) (b.num *ₙ a.den),productTail a.tail b.tail⟩
def max (a b : Ratio) := if test a b then b else a
def min (a b : Ratio) := if test a b then a else b

end Ratio
end ReasonProblem

namespace CollectionRatioSyntax
scoped infix:50 " ≤ᵣ " => ReasonProblem.Ratio.Le
scoped infix:50 " <ᵣ " => ReasonProblem.Ratio.Lt
scoped infix:50 " ≃ᵣ " => ReasonProblem.Ratio.Same
scoped infixl:65 " +ᵣ " => ReasonProblem.Ratio.add
scoped infixl:65 " -ᵣ " => ReasonProblem.Ratio.sub
scoped infixl:70 " *ᵣ " => ReasonProblem.Ratio.mul
end CollectionRatioSyntax

namespace ReasonProblem.Ratio
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
variable {a b c d : Ratio}

theorem n_add (a b : Ratio) : (a +ᵣ b).num = a.num *ₙ b.den +ₙ b.num *ₙ a.den := rfl
theorem d_add (a b : Ratio) : (a +ᵣ b).den = a.den *ₙ b.den := rfl
theorem n_mul (a b : Ratio) : (a *ᵣ b).num = a.num *ₙ b.num := rfl
theorem d_mul (a b : Ratio) : (a *ᵣ b).den = a.den *ₙ b.den := rfl
theorem n_sub (a b : Ratio) :
    (a -ᵣ b).num = cut (a.num *ₙ b.den) (b.num *ₙ a.den) := rfl
theorem d_sub (a b : Ratio) : (a -ᵣ b).den = a.den *ₙ b.den := rfl
theorem n_whole (n : Count) : (whole n).num = n := rfl
theorem d_whole (n : Count) : (whole n).den = next zero := rfl
theorem n_eps (n : Count) : (eps n).num = next zero := rfl
theorem d_eps (n : Count) : (eps n).den = next n := rfl

theorem refl (a : Ratio) : a ≤ᵣ a := le_self _
theorem bottom (a : Ratio) : none ≤ᵣ a := first _
theorem test_iff (a b : Ratio) : test a b = true ↔ a ≤ᵣ b := below_iff _ _

theorem Le.chain (h : a ≤ᵣ b) (k : b ≤ᵣ c) : a ≤ᵣ c := by
  have x := Quantity.Le.times_right h c.den
  rw [regroup_times,commute_times b.den c.den,← regroup_times,
    regroup_times b.num,commute_times a.den c.den,← regroup_times b.num] at x
  have t : b.num *ₙ c.den *ₙ a.den ≤ₙ c.num *ₙ b.den *ₙ a.den :=
    Quantity.Le.times_right k a.den
  have m := x.chain t
  rw [regroup_times c.num,commute_times b.den a.den,
    ← regroup_times c.num] at m
  exact m.cancel_right

theorem Lt.not_le (h : a <ᵣ b) (k : b ≤ᵣ a) : False := Quantity.Lt.not_le h k
theorem Le.not_lt (h : a ≤ᵣ b) (k : b <ᵣ a) : False := k.not_le h
theorem Lt.le (h : a <ᵣ b) : a ≤ᵣ b := Quantity.Lt.le h
theorem trichotomy (a b : Ratio) : a <ᵣ b ∨ b ≤ᵣ a := split_order _ _
theorem Le.of_not_lt (h : ¬a <ᵣ b) : b ≤ᵣ a := (trichotomy a b).resolve_left h
theorem Lt.of_not_le (h : ¬a ≤ᵣ b) : b <ᵣ a := (trichotomy b a).resolve_right h
theorem Lt.then_le (h : a <ᵣ b) (k : b ≤ᵣ c) : a <ᵣ c :=
  Lt.of_not_le fun l => h.not_le (k.chain l)
theorem Le.then_lt (h : a ≤ᵣ b) (k : b <ᵣ c) : a <ᵣ c :=
  Lt.of_not_le fun l => k.not_le (l.chain h)

theorem same (a : Ratio) : a ≃ᵣ a := ⟨refl _,refl _⟩
theorem Same.flip (h : a ≃ᵣ b) : b ≃ᵣ a := ⟨h.2,h.1⟩
theorem Same.link (h : a ≃ᵣ b) (k : b ≃ᵣ c) : a ≃ᵣ c :=
  ⟨h.1.chain k.1,k.2.chain h.2⟩
theorem same_of_cross (e : a.num *ₙ b.den = b.num *ₙ a.den) : a ≃ᵣ b :=
  ⟨⟨zero,(end_plus _).trans e⟩,⟨zero,(end_plus _).trans e.symm⟩⟩
theorem Same.cross (h : a ≃ᵣ b) : a.num *ₙ b.den = b.num *ₙ a.den :=
  Quantity.Le.same h.1 h.2

theorem whole_le (x y : Count) : whole x ≤ᵣ whole y ↔ x ≤ₙ y := by
  unfold Le
  rw [d_whole,d_whole,times_one,times_one,n_whole,n_whole]

theorem whole_lt (x y : Count) : whole x <ᵣ whole y ↔ x <ₙ y := by
  unfold Lt
  rw [d_whole,d_whole,times_one,times_one,n_whole,n_whole]

theorem upper (a : Ratio) : a ≤ᵣ whole a.num := by
  unfold Le
  rw [d_whole,times_one,n_whole]
  exact Quantity.Le.grow _ _

theorem one_pos : none <ᵣ one := (whole_lt _ _).mpr (before _)
theorem le_one (k : Count) : eps k ≤ᵣ one := upper _

end ReasonProblem.Ratio
