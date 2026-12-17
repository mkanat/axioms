import ReasonProblem.Continuum.Order
import ReasonProblem.Possibility.Predicates

/-! Interpret cuts on actual lawful systems. Encoding is a function
of the surrounding proof. Inspection of one answer is finite. -/
namespace ReasonProblem.Continuum
open Current Possibility StabilitySearch Continuum.Order
noncomputable section

def inspect (s : World) (q : Request) := look s q.address = true

def post (b : Request → Prop) (n : Count) := ∃ q, q.address = n ∧ b q

theorem at_address (b : Request → Prop) (q : Request) : post b q.address ↔ b q :=
  ⟨fun ⟨p,e,h⟩ => Request.unique p q e ▸ h,fun h => ⟨_,rfl,h⟩⟩

def supply (b : Request → Prop) := system (pattern (post b))

theorem supplied (b : Request → Prop) (q : Request) :
    inspect (supply b) q ↔ b q :=
  (answers _ _).trans (at_address b q)

def Line := {s : World // premise s ∧ Valid (inspect s)}

def number (s : Line) : Number := ⟨inspect s.val,s.property.2⟩

def give (x : Number) : Line :=
  ⟨supply x.yes,initial_preference _,by
    rw [show inspect (supply x.yes) = x.yes from funext fun q => propext (supplied _ q)]
    exact x.ok⟩

theorem same {x y : Number} (h : ∀ q, x.yes q ↔ y.yes q) : x = y := by
  obtain ⟨x,_⟩ := x
  obtain ⟨y,_⟩ := y
  have e : x = y := funext fun q => propext (h q)
  cases e
  rfl

theorem recovers (x : Number) : number (give x) = x := same (supplied x.yes)

theorem represented : Function.Surjective number := fun x => ⟨give x,recovers x⟩

def before (s t : Line) := incl (number s) (number t)

theorem complete {J : Type*} (f : J → Line) (j : J) (u : Line) (h : ∀ i, before (f i) u) :
    ∃ l : Line, coded l.val ∧ (∀ q, inspect l.val q ↔ ∃ i, inspect (f i).val q) ∧
      (∀ i, before (f i) l) ∧ ∀ t, (∀ i, before (f i) t) → before l t := by
  obtain ⟨x,r,a,b⟩ := least (fun i => number (f i)) j (u := number u) h
  refine ⟨give x,⟨_,rfl⟩,fun q => (supplied x.yes q).trans (r q),?_⟩
  unfold before
  rw [recovers]
  exact ⟨a,fun t e => b (number t) e⟩

end
end ReasonProblem.Continuum
