import ReasonProblem.Diagrams.SeparateProofs

/-! One distinguished Observer and the individuals already present. The empty
stock still has the Observer. A membership test is specified separately from
Difference. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Observer
open FiniteProof SetLanguage

variable {D : Type}

def EmptyAt (R : D → D → Prop) (o : D) := ∀ z, ¬R z o
def Single (R : D → D → Prop) (o x : D) := ∀ z, R z x ↔ z = o
def Ext (R : D → D → Prop) := ∀ x y, (∀ z, R z x ↔ R z y) → x = y
def Seed (o x y : D) := x = o ∧ y ≠ o

variable {o a b : D} {R : D → D → Prop}

theorem empty (o : D) : EmptyAt (Seed o) o := fun _ h => h.2 rfl

theorem other (k : a ≠ o) : Single (Seed o) o a :=
  fun _ => ⟨And.left,fun h => ⟨h,k⟩⟩

theorem uniqueEmpty (o x : D) (d : x = o ∨ x ≠ o) : EmptyAt (Seed o) x ↔ x = o :=
  ⟨fun k => d.resolve_right fun n => k o ⟨rfl,n⟩,fun h => h ▸ empty o⟩

theorem seedExt (d : ∀ x, x = o ∨ x ≠ o) :
    Ext (Seed o) ↔ ∀ a b, a ≠ o → b ≠ o → a = b := by
  constructor
  · intro h x y l r
    exact h x y fun z => (other l z).trans (other r z).symm
  intro k x y h
  rcases d x with rfl|u
  · exact ((uniqueEmpty _ _ (d y)).mp fun z t => empty _ _ ((h z).mpr t)).symm
  rcases d y with rfl|v
  · exact (uniqueEmpty _ _ (d x)).mp fun z t => empty _ _ ((h z).mp t)
  exact k _ _ u v

theorem noInference (k : a ≠ o) :
    (∃ r : D → D → Prop, EmptyAt r o ∧ r o a) ∧
    (∃ r : D → D → Prop, EmptyAt r o ∧ ¬r o a) :=
  ⟨⟨Seed o,empty o,rfl,k⟩,⟨fun _ _ => False,fun _ => id,id⟩⟩

theorem detectable (e : Ext R) (h : EmptyAt R o) (a : D) :
    a ≠ o ↔ ¬EmptyAt R a :=
  ⟨fun n m => n (e _ _ fun z => ⟨fun u => (m z u).elim,fun u => (h z u).elim⟩),
    fun n u => n (u.symm ▸ h)⟩

theorem firstOnly (e : Ext R) (h : EmptyAt R o) (k : a ≠ o)
    (two : ∀ x, x = o ∨ x = a) (loop : ¬R a a) :
    (∀ z, R z a → z = o) ∧ ¬¬R o a := by
  have t : ∀ z, R z a → z = o := fun z m =>
    (two z).resolve_right fun p => loop (p ▸ m)
  exact ⟨t,fun n => (detectable e h a).mp k fun z m => n (t z m ▸ m)⟩

theorem firstDetermined (e : Ext R) (h : EmptyAt R o) (k : a ≠ o)
    (two : ∀ x, x = o ∨ x = a) (loop : ¬R a a) (d : R o a ∨ ¬R o a) :
    Single R o a :=
  let g := firstOnly e h k two loop
  fun z => ⟨g.1 z,fun p => p.symm ▸ d.resolve_right g.2⟩

end Observer

end ReasonProblem.Diagrams.Reflection
