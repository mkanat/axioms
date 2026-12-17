import ReasonProblem.Diagrams.ImagesOfRules

/-! A finite list of comparison formulas can be combined by tagging the names.
One written extensional family defeats the entire list, even when we can choose
the method and name separately for each family. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

namespace Comparison

variable {V : Type} (ρ : Env V)

def tagged (a : Sign) (q : Binary V) : Binary V :=
  .ex (.both (.eq (up (up head)) (.pair (.lit a) head))
    (sub (place (place (fun i => up (up (shift i))) head) (up head)) q))

def bothMethods (q r : Binary V) : Binary V :=
  .alt (tagged tip q) (tagged (fork tip tip) r)

variable (b : Book)

theorem atTag (a c x : Sign) (q : Binary V) :
    run b ρ (tagged a q) c x ↔ ∃ d, c = fork a d ∧ run b ρ q d x := by
  apply exists_congr
  intro d
  refine and_congr ?_ ?_
  · change c = fork (signs.read a) d ↔ _
    rw [self_read]
  apply eval_sub
  rintro (_|_|_) <;> rfl

theorem correctTag (a c x : Sign) (q : Binary V) :
    run b ρ (tagged a q) (fork a c) x ↔ run b ρ q c x := by
  apply (atTag ρ b _ _ _ _).trans
  refine ⟨?_,fun k => ⟨c,rfl,k⟩⟩
  rintro ⟨d,e,k⟩
  cases (Raw.parts e).2
  exact k

theorem wrongTag {a d : Sign} (h : a ≠ d) (c x : Sign) (q : Binary V) :
    ¬run b ρ (tagged a q) (fork d c) x := by
  intro g
  obtain ⟨_,e,_⟩ := (atTag ρ b _ _ _ _).mp g
  exact h (Raw.parts e).1.symm

theorem firstMethod (q r : Binary V) : Includes b ρ q (bothMethods q r) :=
  fun c => ⟨fork tip c,fun _ =>
    ⟨fun h => .inl ((correctTag _ _ _ _ _ _).mpr h),fun k =>
      (correctTag _ _ _ _ _ _).mp (k.resolve_right
        (wrongTag ρ b (Raw.apart _ _).symm _ _ _))⟩⟩

theorem secondMethod (q r : Binary V) : Includes b ρ r (bothMethods q r) :=
  fun c => ⟨fork (fork tip tip) c,fun _ =>
    ⟨fun h => .inr ((correctTag _ _ _ _ _ _).mpr h),fun k =>
      (correctTag _ _ _ _ _ _).mp (k.resolve_left
        (wrongTag ρ b (Raw.apart _ _) _ _ _))⟩⟩

theorem into {p q r : Binary V} (u : Includes b ρ p q) (v : Includes b ρ q r) :
    Includes b ρ p r := by
  intro c
  obtain ⟨i,k⟩ := u c
  obtain ⟨j,h⟩ := v i
  exact ⟨j,fun x => (k x).trans (h x)⟩

def merge : Menu (Option V) → Binary V
  | .empty => .ff
  | .add p m => bothMethods p (merge m)

theorem part {m : Menu (Option V)} {q : Binary V} (h : Menu.Has q m) :
    Includes b ρ q (merge m) := by
  induction m with
  | empty => exact False.elim h
  | add p m k =>
    rcases h with rfl|h
    · exact firstMethod _ _ _ _
    exact into ρ b (k h) (secondMethod _ _ _ _)

open Patterns
theorem missedByAll (m : Menu (Option V)) :
    ∃ p : Unary V, Formulas.Extensional ρ p ∧
      ∀ q, Menu.Has q m → ∀ c, ∃ x,
        ¬(run Space.grammar ρ q c x ↔
          Meets (Formulas.For ρ p) (Formulas.For ρ (Formulas.singleton x))) := by
  obtain ⟨p,t,k⟩ := Formulas.missingFamily ρ (merge m)
  refine ⟨p,t,?_⟩
  intro q h c
  obtain ⟨x,g⟩ := part ρ Space.grammar h c
  exact ⟨x,fun e => k x ((g x).symm.trans e)⟩

end Comparison

end FiniteProof

end ReasonProblem.Diagrams.Reflection
