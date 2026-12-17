import ReasonProblem.Diagrams.TupleContexts

/-! Quantification over a finite family expands into single quantifiers in all
larger scopes. Pointwise agreement suffices, without any use of function
extensionality. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

variable {C : Scope} {I J : Type}

theorem placeEq {Z : Type} {v w : I → Z} (k : ∀ i, v i = w i) (x : Z) :
    ∀ i, place v x i = place w x i := by
  rintro (_|i)
  · rfl
  exact k i

theorem restored {Z : Type} (v : Option I → Z) :
    ∀ i, v i = place (tail v) (v none) i := by rintro (_|i) <;> rfl

theorem existsN (em : Space.ClassicalCases) (s : Block I)
    (p : C.X → (I → Word) → Prop)
    (e : ∀ u x y, (∀ i, x i = y i) → (p u x ↔ p u y))
    (h : ∀ (D : Scope) (f : D.X → C.X), Extend C D f →
      ∀ v : D.X → I → Word, (∀ i, Named D (fun u => v u i)) →
        Definable D (fun u => p (f u) (v u))) :
    Definable C (fun u => ∃ v, p u v) := by
  induction s generalizing C with
  | nil =>
    have g := h C id (.same _) (fun _ => Empty.elim) (fun i => i.elim)
    exact g.change (fun u => ⟨fun t => ⟨_,t⟩,
      fun ⟨v,t⟩ => (e u v _ (fun i => i.elim)).mp t⟩)
  | @more I s ih =>
    have m : Definable C (fun u => ∃ x v, p u (place v x)) := by
      apply Definable.someN em
      apply ih (C := C.moreN) (fun u v => p u.1 (place v u.2))
      · exact fun _ _ _ k => e _ _ _ (placeEq k _)
      intro D f g v k
      apply h D (fun u => (f u).1) ((Extend.plusN C).thenUse g)
        (fun u => place (v u) (f u).2)
      rintro (_|i)
      · exact g.terms (.latest _)
      exact k i
    exact m.change (fun u => ⟨fun ⟨_,_,t⟩ => ⟨_,t⟩,
      fun ⟨v,t⟩ => ⟨_,_,(e u v _ (restored v)).mp t⟩⟩)

theorem existsP (em : Space.ClassicalCases) (s : Block I)
    (p : C.X → (I → Sign) → Prop)
    (e : ∀ u x y, (∀ i, x i = y i) → (p u x ↔ p u y))
    (h : ∀ (D : Scope) (f : D.X → C.X), Extend C D f →
      ∀ v : D.X → I → Sign, (∀ i, Letter D (fun u => v u i)) →
        Definable D (fun u => p (f u) (v u))) :
    Definable C (fun u => ∃ v, p u v) := by
  induction s generalizing C with
  | nil =>
    have g := h C id (.same _) (fun _ => Empty.elim) (fun i => i.elim)
    exact g.change (fun u => ⟨fun t => ⟨_,t⟩,
      fun ⟨v,t⟩ => (e u v _ (fun i => i.elim)).mp t⟩)
  | @more I s ih =>
    have m : Definable C (fun u => ∃ x v, p u (place v x)) := by
      apply Definable.someP em
      apply ih (C := C.moreP) (fun u v => p u.1 (place v u.2))
      · exact fun _ _ _ k => e _ _ _ (placeEq k _)
      intro D f g v k
      apply h D (fun u => (f u).1) ((Extend.plusP C).thenUse g)
        (fun u => place (v u) (f u).2)
      rintro (_|i)
      · exact g.rows (.latest _)
      exact k i
    exact m.change (fun u => ⟨fun ⟨_,_,t⟩ => ⟨_,t⟩,
      fun ⟨v,t⟩ => ⟨_,_,(e u v _ (restored v)).mp t⟩⟩)

def Components (C : Scope) (a : C.X → Values I J) :=
  (∀ i, Named C (fun u => (a u).n i)) ∧ ∀ j, Letter C (fun u => (a u).p j)

def Fits (x y : Values I J) :=
  (∀ i, Eqv (x.n i) (y.n i)) ∧ ∀ j, Agree (x.p j) (y.p j)

theorem Fits.self (x : Values I J) : Fits x x :=
  ⟨fun _ => .self _,fun _ => .self _⟩

theorem Components.along {D : Scope} {f : D.X → C.X} {x : C.X → Values I J}
    (k : Components C x) (e : Extend C D f) : Components D (fun u => x (f u)) :=
  ⟨fun i => e.terms (k.1 i),fun i => e.rows (k.2 i)⟩

theorem existsTuple (em : Space.ClassicalCases) (s : Block I) (t : Block J)
    (p : C.X → Values I J → Prop)
    (e : ∀ u x y, Fits x y → (p u x ↔ p u y))
    (h : ∀ (D : Scope) (f : D.X → C.X), Extend C D f →
      ∀ v : D.X → Values I J, Components D v → Definable D (fun u => p (f u) (v u))) :
    Definable C (fun u => ∃ v, p u v) := by
  have m : Definable C (fun u => ∃ x y, p u ⟨x,y⟩) := by
    apply existsN em s (fun u x => ∃ y, p u ⟨x,y⟩)
    · intro u x y k
      apply exists_congr
      intro z
      exact e u _ _ ⟨fun i => Eq.ndrec (motive := Eqv (x i)) (.self _) (k i),fun _ => .self _⟩
    intro D f a x g
    apply existsP em t (fun u y => p (f u) ⟨x u,y⟩)
    · intro u y z k
      exact e (f u) _ _ ⟨fun _ => .self _,fun j => Eq.ndrec (motive := Agree (y j)) (.self _) (k j)⟩
    intro H d b y k
    exact h H _ (a.thenUse b) (fun u => ⟨x (d u),y u⟩) ⟨fun i => b.terms (g i),k⟩
  exact m.change (fun _ => ⟨fun ⟨x,y,k⟩ => ⟨⟨x,y⟩,k⟩,fun ⟨v,k⟩ => ⟨v.n,v.p,k⟩⟩)

end Henkin

end ReasonProblem.Diagrams.Reflection
