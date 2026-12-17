import ReasonProblem.Diagrams.TripleTests

/-! A fixed numeral relation has an old diagram for its graph. In a larger
interpretation the very same triples answer its atomic questions by bounded
formulas. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Arity Selection
abbrev Ternary := Count → Count → Count → Prop

def fields {T : Type} (f : Count → Count → Count → T) (i : Count) :=
  f (firstPart (firstPart i)) (secondPart (firstPart i)) (secondPart i)

def item (i j k : Count) := BTest.triple (ordinal i) (ordinal j) (ordinal k)
def table (R : Ternary) := assemble (fields R) (fields item)

theorem read_table (R : Ternary) (i j k : Count) : item i j k ∈ᵈ table R ↔ R i j k := by
  apply (assembled _ _ _).trans
  constructor
  · rintro ⟨n,t,e⟩
    obtain ⟨x,y⟩ := ordered_iff.mp e
    obtain ⟨p,q⟩ := ordered_iff.mp x
    have a : i = firstPart (firstPart n) := ordinal_unique p
    have b : j = secondPart (firstPart n) := ordinal_unique q
    have c : k = secondPart n := ordinal_unique y
    rw [a,b,c]
    exact t
  intro h
  refine ⟨key (key i j) k,?_⟩
  unfold fields
  rw [firstPart_key,secondPart_key,firstPart_key,secondPart_key]
  exact ⟨h,.refl _⟩

def tripleTest : BTest (Triple Unit) :=
  BTest.tripleAt none (some none) (some (some none)) (some (some (some ())))

abbrev Slots (O V : Type) := Option (Option (Sum O V))

variable {D O V : Type} {E M : D → D → Prop} {r : Law O}

def relationSlot (o : O) : Slots O V := some (some (.inl o))
def predicateSlot (v : V) : Slots O V := some (some (.inr v))

def moveTable (o : O) : Triple Unit → Triple (Slots O V) :=
  put3 (fun _ => some (some (some (relationSlot o)))) none (some none) (some (some none))

def vocabulary (O V : Type) : Language (Slots O V) O where
  naturals := none
  predicates := some none
  text o := rename tripleTest.text (moveTable o)

theorem limited_atoms : BoundedLanguage (vocabulary O V) :=
  fun _ => tripleTest.limited.move _

def parameters (w p : D) (t : O → D) (s : V → D) : Slots O V → D :=
  place (place (Sum.elim t s) p) w

namespace OldPart
variable (B : OldPart E M) {x y z w p : D} {i j k : Count}

theorem arithmetic (w p : D) (t : O → D) (s : V → D)
    (copies : ∀ o, B.copy (table (r o)) (t o)) (o : O)
    (a : B.copy (ordinal i) x) (b : B.copy (ordinal j) y) (c : B.copy (ordinal k) z) :
    Holds E M ((vocabulary O V).text o) (put3 (parameters w p t s) x y z) ↔ r o i j k := by
  let ρ := put3 (fun _ : Unit => t o) x y z
  let δ := put3 (fun _ : Unit => table (r o)) (ordinal i) (ordinal j) (ordinal k)
  have moved : ∀ u, put3 (parameters w p t s) x y z (moveTable o u) = ρ u := by
    rintro (_|(_|(_|u))) <;> rfl
  have copy : ∀ u, B.copy (δ u) (ρ u) := by
    rintro (_|(_|(_|u)))
    · exact a
    · exact b
    · exact c
    exact copies _
  exact (renamed _ _ tripleTest.text (moveTable o) _ ρ moved).trans
    ((B.transfer tripleTest.limited ρ δ copy).trans
      ((tripleTest.reads δ).trans (read_table (r o) i j k)))

def frame (ex : Extensional M) (h : B.copy omega w) (k : HasPower M w p) (r : Law O)
    (t : O → D) (s : V → D) (copies : ∀ o, B.copy (table (r o)) (t o)) :
    Frame E M O (Slots O V) where
  lang := vocabulary O V
  env := parameters w p t s
  source := r
  num n := B.copy (ordinal n)
  numbers n := B.total _
  standard := B.standard h
  compatible := fun _ _ _ a b => ex _ _ (B.carries a b (.refl _))
  subsets := fun _ m => (k _).mp m
  full := fun u => by
    obtain ⟨a,g⟩ := B.total (segment u)
    exact ⟨a,B.available h k g⟩
  arithmetic := fun o _ _ _ _ _ _ => B.arithmetic w p t s copies o

theorem ordinals (ex : Extensional M) (h : B.copy omega w) (k : HasPower M w p) (r : Law O)
    (t : O → D) (s : V → D) (copies : ∀ o, B.copy (table (r o)) (t o)) :
    Ordinals (B.frame ex h k r t s copies) :=
  ⟨fun _ m => B.empty_at m,fun _ _ _ => B.successor ex⟩

end OldPart

end ReasonProblem.Diagrams.Coding
