import ReasonProblem.Diagrams.LawfulLine

/-! Any stock admits an injective assignment of finite ratios. We can reserve
finitely many specified locations by initially placing all labels below one
positive ratio. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Line
open CollectionRatioSyntax Formation

open Quantity CollectionOrderSyntax

def Supplies (f : Sign → Ratio) :=
  (∀ i, f i ≤ᵣ Ratio.one) ∧ ∀ i j, f i ≃ᵣ f j → i = j

def Free (f : Sign → Ratio) (v : Ratio) := ∀ i, ¬(f i ≃ᵣ v)

def assign (f : Sign → Ratio) (i : Sign) (v : Ratio) (j : Sign) : Ratio :=
  match Henkin.equalSigns j i with
  | .isTrue _ => v
  | .isFalse _ => f j

variable {f : Sign → Ratio} {i j : Sign} {u v : Ratio}

theorem atAssigned (f : Sign → Ratio) (i : Sign) (v : Ratio) : assign f i v i = v := by
  unfold assign
  cases Henkin.equalSigns i i with
  | isTrue => rfl
  | isFalse h => exact (h rfl).elim

theorem atOther (f : Sign → Ratio) (v : Ratio) (h : j ≠ i) : assign f i v j = f j := by
  unfold assign
  cases Henkin.equalSigns j i with
  | isTrue k => exact (h k).elim
  | isFalse => rfl

theorem Free.after (k : Free f v) (e : ¬(u ≃ᵣ v)) (i : Sign) : Free (assign f i u) v := by
  intro j
  rcases signs_generated.decide j i with rfl|h
  · rw [atAssigned]
    exact e
  rw [atOther _ _ h]
  exact k _

theorem Supplies.after (g : Supplies f) (k : Free f v) (m : v ≤ᵣ Ratio.one) (i : Sign) :
    Supplies (assign f i v) := by
  constructor
  · intro j
    rcases signs_generated.decide j i with rfl|h
    · rw [atAssigned]
      exact m
    rw [atOther _ _ h]
    exact g.1 _
  intro a b e
  rcases signs_generated.decide a i with rfl|h
  · rcases signs_generated.decide b a with rfl|w
    · rfl
    rw [atAssigned,atOther _ _ w] at e
    exact (k b e.flip).elim
  rw [atOther _ _ h] at e
  rcases signs_generated.decide b i with rfl|w
  · rw [atAssigned] at e
    exact (k a e).elim
  rw [atOther _ _ w] at e
  exact g.2 _ _ e

theorem Supplies.placed (g : Supplies f) (s : Sign) : Placement s f :=
  ⟨fun i _ => g.1 i,fun i j _ _ d e => d (g.2 i j e)⟩

def below (q : Ratio) (i : Sign) := Ratio.eps (next (plus q.tail i.label))

theorem identical {n m : Count} (h : Ratio.eps n ≃ᵣ Ratio.eps m) : n = m := by
  rcases split_order n m with g|g
  · exact ((Ratio.finer g).not_le h.1).elim
  exact g.cases.elim Eq.symm fun k => ((Ratio.finer k).not_le h.2).elim

theorem belowSupplies (q : Ratio) : Supplies (below q) := by
  refine ⟨fun _ => Ratio.le_one _,?_⟩
  intro i j e
  have k := Arithmetic.cancel (identical e)
  apply Sign.exact_label
  exact Quantity.Le.same (Quantity.Le.drop_left ⟨zero,(Arithmetic.end_plus _).trans k⟩)
    (Quantity.Le.drop_left ⟨zero,(Arithmetic.end_plus _).trans k.symm⟩)

theorem zeroFree (q : Ratio) : Free (below q) Ratio.none :=
  fun _ h => (Ratio.eps_pos _).not_le h.1

theorem aboveFree (p : Ratio.none <ᵣ u) (e : u ≤ᵣ v) : Free (below u) v := by
  intro i h
  have k : u.tail <ₙ next (plus u.tail i.label) := (le_sum _ _).then_lt (before _)
  exact (Ratio.finer k).not_le ((Ratio.eps_below p).chain (e.chain h.2))

theorem anyStock (s : Sign) : ∃ r, Lawful s r :=
  ⟨_,lawful ((belowSupplies Ratio.one).placed s)⟩

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
