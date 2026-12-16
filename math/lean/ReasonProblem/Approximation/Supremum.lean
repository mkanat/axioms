import ReasonProblem.Approximation.Locate

/-! A family occurs in the specification. Its index type is not a
data input to the procedure, which receives a bound and a written test. -/
namespace ReasonProblem.Measure
open Current CollectionRatioSyntax MeasureNotation
universe u
variable {I : Sort u} {F : I → Name} {x y : Name}

def Upper (F : I → Name) (x : Name) := ∀ a, F a ≤ₘ x
def Bounds (F : I → Name) (q : Ratio) := Upper F (Name.exactRatio q)
def Least (F : I → Name) (x : Name) := Upper F x ∧ ∀ y, Upper F y → x ≤ₘ y

theorem Least.unique (h : Least F x) (k : Least F y) : x ≃ₘ y :=
  ⟨h.2 _ k.1,k.2 _ h.1⟩

theorem characterize (F : I → Name) (x : Name) :
    Least F x ↔ ∀ a, Bounds F a ↔ Above x a := by
  constructor
  · exact fun h _ => ⟨h.2 _,fun k i => (h.1 i).chain k⟩
  intro h
  exact ⟨fun a i j => (h (x.hi j)).mpr (x.high_bound j) a i zero,
    fun z k i j => (h (z.hi j)).mp (fun a => (k a).chain (z.high_bound j)) i zero⟩

theorem bounds_up (F : I → Name) : Upward (Bounds F) :=
  fun _ _ e h i => (h i).chain ((Name.exact_le _ _).mpr e)

theorem bounds_closed (F : I → Name) : Closed (Bounds F) :=
  fun _ h i => above_closed (F i) _ (fun n => h n i)

def description (F : I → Name) (b : Ratio) (bound : Bounds F b)
    (l : Locator (Bounds F)) : Description (Bounds F) :=
  ⟨bounds_up F,bounds_closed F,b.num,bounds_up F _ _ (Ratio.upper b) bound,l⟩

theorem constructed (b : Ratio) (h : Bounds F b) (l : Locator (Bounds F)) :
    Least F (description F b h l).name :=
  (characterize _ _).mpr (description F b h l).exact

def Least.locator (h : Least F x) : Locator (Bounds F) :=
  (locate x).change (fun q => ((characterize F x).mp h q).symm)

theorem least_iff (F : I → Name) :
    (∃ x, Least F x) ↔ (∃ q, Bounds F q) ∧ Nonempty (Locator (Bounds F)) := by
  constructor
  · rintro ⟨x,h⟩
    exact ⟨⟨x.hi zero,fun i => (h.1 i).chain (x.high_bound _)⟩,⟨h.locator⟩⟩
  rintro ⟨⟨q,k⟩,⟨l⟩⟩
  exact ⟨_,constructed q k l⟩

theorem bounded_iff {b : Name} (k : Upper F b) :
    (∃ x, Least F x) ↔ Nonempty (Locator (Bounds F)) :=
  (least_iff F).trans ⟨And.right,fun h =>
    ⟨⟨b.hi zero,fun i => (k i).chain (b.high_bound _)⟩,h⟩⟩

end ReasonProblem.Measure

namespace ReasonProblem.Measure

theorem empty_least (f : Empty → Name) : Least f Name.zeroName :=
  ⟨fun i => i.elim,fun _ _ => Name.bottom _⟩

end ReasonProblem.Measure
