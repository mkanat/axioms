import ReasonProblem.Foundations.Choice
import ReasonProblem.Formation.Inscription

/-! At an attained input the graph of an operation needs a description
in hand. Making simultaneous selections from arbitrarily many classes
of descriptions would be a different assertion. -/
namespace ReasonProblem.Answers
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {X Q Y Z U M : Type}

/-- Output on a record witnessed by one of its actual descriptions. -/
def Graph (k : X → M) (f : X → Z) (m : M) (z : Z) := ∃ x, k x = m ∧ f x = z

theorem graph (k : X → M) (f : X → Z) :
    (∀ m, (∃ x, k x = m) → ∃! v, Graph k f m v) ↔
      ∀ x y, k x = k y → f x = f y := by
  constructor
  · intro h x y e
    exact (h _ ⟨x,e⟩).unique ⟨x,e,rfl⟩ ⟨y,rfl,rfl⟩
  rintro h m ⟨x,rfl⟩
  refine ⟨f x,⟨x,rfl,rfl⟩,?_⟩
  rintro _ ⟨z,e,rfl⟩
  exact h z x e

theorem canonical (k : X → M) (f : X → Z) :
    ((∀ m, (∃ x, k x = m) → ∃! v, Graph k f m v) ∧
     (∀ v, (∃ x, f x = v) → ∃! m, Graph f k v m)) ↔
    ∀ x y, k x = k y ↔ f x = f y :=
  ⟨fun h x y => ⟨(graph _ _).mp h.1 x y,(graph _ _).mp h.2 x y⟩,
   fun h => ⟨(graph _ _).mpr fun x y => (h x y).mp,
     (graph _ _).mpr fun x y => (h x y).mpr⟩⟩

def Produces (ask : X → Q → Y) (f : (U → X) → Z) (r : U → Q → Y) (z : Z) :=
  ∃ x, (∀ i q, ask (x i) q = r i q) ∧ f x = z

theorem operation (roles : Roles U) (ask : X → Q → Y) (f : (U → X) → Z) :
    (∀ r, (∀ i, ∃ x, ∀ q, ask x q = r i q) → ∃! z, Produces ask f r z) ↔
      ∀ x y : U → X, (∀ i q, ask (x i) q = ask (y i) q) → f x = f y := by
  constructor
  · intro h x y e
    exact (h (fun i => ask (y i)) (fun i => ⟨x i,e i⟩)).unique ⟨x,e,rfl⟩
      ⟨y,fun _ _ => rfl,rfl⟩
  intro same r ok
  obtain ⟨x,h⟩ := finite roles (fun i z => ∀ q, ask z q = r i q) ok
  refine ⟨_,⟨x,h,rfl⟩,?_⟩
  rintro _ ⟨y,g,rfl⟩
  exact same y x fun i q => (g i q).trans (h i q).symm

/-- If the roles are unrestricted, even the constant operation with
no need to calculate the result can require a family of representatives. -/
def ArbitraryRoles :=
  ∀ {X Q Y U : Type} (ask : X → Q → Y) (r : U → Q → Y),
    (∀ i, ∃ x, ∀ q, ask x q = r i q) → Produces ask (fun _ => ()) r ()

theorem representatives : ArbitraryRoles ↔ Selects := by
  constructor
  · intro all I Y p h
    let X := {pair : I × Y // p pair.1 pair.2}
    have covers (i : I) : ∃ x : X, ∀ _ : Unit, x.val.1 = i := by
      obtain ⟨y,e⟩ := h i
      exact ⟨⟨(i,y),e⟩,fun _ => rfl⟩
    obtain ⟨x,g,_⟩ := all (fun u : X => fun _ : Unit => u.val.1) (fun i _ => i) covers
    exact ⟨fun i => (x i).val.2,fun i => Eq.mp (congrArg (fun z => p z (x i).val.2) (g i ())) (x i).property⟩
  intro select X Q Y U ask r h
  obtain ⟨f,t⟩ := select (fun i x => ∀ q, ask x q = r i q) h
  exact ⟨f,t,rfl⟩

open ReasonSpace ReasonSpace.Paper Current Script

/-- Two terminating calculations give interchangeable participants
whenever they started with interchangeable numeral descriptions. -/
theorem realized {I : Type} {a b : I} (ab : a ≠ b)
    {p : Code (.both .num .num) .num} {x y u v : Count}
    {i j : Data .num} (r : Run p (.both (.num x) (.num y)) i)
    (s : Run p (.both (.num u) (.num v)) j)
    (l : Regroup (useAt a b x) (useAt a b u))
    (h : Regroup (useAt a b y) (useAt a b v)) :
    Legal (useAt a b (content i)) ∧
    Regroup (useAt a b (content i)) (useAt a b (content j)) := by
  rw [← correct r,← correct s]
  exact Formation.operation ab (fun m n => eval p (m,n)) l h

/-- The pair on the two role labels cannot designate one of them by
a rule that respects regrouping and exchanging the two labels. -/
theorem anonymous :
    let p := Term.joint (.point false) (.point true)
    let q := Term.joint (.point true) (.point false)
    Legal p ∧ Legal q ∧ Regroup p q ∧
    ¬∃ pick : Term Bool → Bool,
      (∀ u v, Regroup u v → pick u = pick v) ∧ pick q = !(pick p) := by
  intro p q
  have swap : Regroup p q := .swap _ _
  refine ⟨Formation.written Bool.false_ne_true [],Formation.written (Ne.symm Bool.false_ne_true) [],
    swap,?_⟩
  rintro ⟨f,well,moved⟩
  have e := (well p q swap).trans moved
  cases value : f p
  · rw [value] at e
    exact Bool.false_ne_true e
  rw [value] at e
  exact Bool.false_ne_true e.symm

end ReasonProblem.Answers
