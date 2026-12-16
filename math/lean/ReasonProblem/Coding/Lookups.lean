import ReasonProblem.Coding.Iteration

/-! Describe both projections of a numerical pair, and membership
and insertion for finite selections, entirely by arithmetic. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Selection Arity

theorem projections (z x y : Count) :
    (z = zero ∧ x = zero ∧ y = zero ∨ key x y = z) ↔
    (firstPart z = x ∧ secondPart z = y) := by
  constructor
  · rintro (⟨rfl,rfl,rfl⟩|rfl)
    · exact ⟨rfl,rfl⟩
    exact ⟨firstPart_key _ _,secondPart_key _ _⟩
  rintro ⟨rfl,rfl⟩
  rcases split z with rfl|⟨n,rfl⟩
  · exact .inl ⟨rfl,rfl,rfl⟩
  obtain ⟨a,b,e⟩ := nonzero_key (next n) (no_zero _)
  exact .inr (by rw [← e,firstPart_key,secondPart_key])

theorem halving (z x : Count) :
    (twice x = z ∨ next (twice x) = z) ↔ rest z = x := by
  constructor
  · rintro (rfl|rfl)
    · exact rest_front false _
    exact rest_front true _
  rintro rfl
  have e := rebuild z
  cases t : head z
  · exact .inl (by rw [t] at e; exact e)
  exact .inr (by rw [t] at e; exact e)

theorem odd (z : Count) : (∃ x, next (twice x) = z) ↔ head z = true := by
  constructor
  · rintro ⟨x,rfl⟩
    exact head_front true _
  intro e
  have t := rebuild z
  rw [e] at t
  exact ⟨_,t⟩

theorem joining (x a y : Count) :
    (∀ i, member i y = true ↔ i = x ∨ member i a = true) ↔ Selection.insert x a = y := by
  constructor
  · exact fun h => exact_answers fun i => same_answer ((inserted x a i).trans (h i).symm)
  rintro rfl
  exact inserted x a

namespace States
variable {V : Type} {P Q : Env V → Prop}

def iffText (a : States P) (b : States Q) : States (fun ρ => P ρ ↔ Q ρ) :=
  ((a.gives b).both (b.gives a)).byIff fun _ =>
    ⟨fun ⟨h,g⟩ => ⟨h,g⟩,fun h => ⟨h.mp,h.mpr⟩⟩
end States

namespace Names
variable {V : Type} {f g h : Env V → Count}

def parts (a : Names f) (b : Names g) (c : Names h) :
    States (fun ρ => firstPart (f ρ) = g ρ ∧ secondPart (f ρ) = h ρ) :=
  (((a.same base).both ((b.same base).both (c.same base))).either
    ((b.couple c).same a)).byIff fun _ => projections _ _ _

private def leftBody (a : Names f) : Names (fun ρ => firstPart (f ρ)) := by
  constructor
  apply States.byIff (P := fun ρ => ∃ y, firstPart (f (outer ρ)) = here ρ ∧
    secondPart (f (outer ρ)) = y) _ (fun _ => ⟨fun ⟨_,e,_⟩ => e,fun e => ⟨_,e,rfl⟩⟩)
  apply States.someValue
  exact parts a.up.up last.up last

private def rightBody (a : Names f) : Names (fun ρ => secondPart (f ρ)) := by
  constructor
  apply States.byIff (P := fun ρ => ∃ x, firstPart (f (outer ρ)) = x ∧
    secondPart (f (outer ρ)) = here ρ) _ (fun _ => ⟨fun ⟨_,_,e⟩ => e,fun e => ⟨_,rfl,e⟩⟩)
  apply States.someValue
  exact parts a.up.up last last.up

def left (a : Names f) : Names (fun ρ => firstPart (f ρ)) :=
  applyTo (F := firstPart) (fun t => t.leftBody) a

def right (a : Names f) : Names (fun ρ => secondPart (f ρ)) :=
  applyTo (F := secondPart) (fun t => t.rightBody) a

def half (a : Names f) : Names (fun ρ => rest (f ρ)) :=
  ⟨(((last.add last).same a.up).either ((last.add last).more.same a.up)).byIff
    fun _ => halving _ _⟩

private def presentBody (a : Names f) (d : Names g) :
    States (fun ρ => member (f ρ) (g ρ) = true) := by
  apply States.byIff (P := fun ρ => ∃ y, next (twice y) = skipTo (f ρ) (g ρ)) _
    (fun _ => odd _)
  apply States.someValue
  exact (last.add last).more.same (iterate (F := rest) (fun q => q.half) d a).up

def present (a : Names f) (d : Names g) :
    States (fun ρ => member (f ρ) (g ρ) = true) :=
  States.use (R := fun ρ i => member i (g ρ) = true) a <|
    States.use (R := fun ρ z => member (here ρ) z = true) d.up (last.up.presentBody last)

private def insertBody (a : Names f) (d : Names g) :
    Names (fun ρ => Selection.insert (f ρ) (g ρ)) := by
  constructor
  apply States.byIff (P := fun ρ => ∀ i, member i (here ρ) = true ↔
    i = f (outer ρ) ∨ member i (g (outer ρ)) = true) _ (fun _ => joining _ _ _)
  apply States.every
  · intro ρ
    apply Double.fixed
    intro i
    letI := decideEqual i (f (outer ρ))
    infer_instance
  exact (last.present last.up).iffText
    ((last.same a.up.up).either (last.present d.up.up))

def adjoin (a : Names f) (d : Names g) :
    Names (fun ρ => Selection.insert (f ρ) (g ρ)) :=
  letIn (F := fun ρ i => Selection.insert i (g ρ)) a <|
    letIn (F := fun ρ z => Selection.insert (here ρ) z) d.up (last.up.insertBody last)

def ifAnswer {p : Env V → Bool} (test : States (fun ρ => p ρ = true)) (a : Names f)
    (b : Names g) : Names (fun ρ => if p ρ then f ρ else g ρ) := by
  constructor
  apply ((test.up.both a.graph).either (test.no.up.both b.graph)).byIff
  intro ρ
  cases e : p (outer ρ)
  · exact ⟨fun h => (h.resolve_left (fun k => Bool.false_ne_true k.1)).2,
      fun h => .inr ⟨Bool.false_ne_true,h⟩⟩
  exact ⟨fun h => (h.resolve_right (fun k => k.1 rfl)).2,fun h => .inl ⟨rfl,h⟩⟩

end Names
end ReasonProblem.Describe
