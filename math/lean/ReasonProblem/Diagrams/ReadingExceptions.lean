import ReasonProblem.Diagrams.MissingPattern

/-! Read the finite rules back from their texts. The affirmative answers,
equality of patterns and the canonical rule with one chosen affirmative answer
have formulas using only the existing stock grammar. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign
open Space hiding up read

namespace Rule

def fromText : Sign → Rule
  | tip => never
  | fork tip s => ⟨true,s⟩
  | fork (fork _ _) s => ⟨false,s⟩

theorem retrieve (r : Rule) : fromText r.text = r := by
  obtain ⟨b,u⟩ := r
  cases b <;> rfl

theorem sameText {r t : Rule} (e : r.text = t.text) : r = t :=
  (retrieve r).symm.trans ((congrArg fromText e).trans (retrieve t))

end Rule

namespace Formulas
open FiniteProof

variable {V : Type} (ρ : Env V)

def entry (s x : Expr V) : Claim V := .mark (Space.listed s x)

theorem atEntry (s x : Expr V) :
    Eval grammar ρ (entry s x) ↔ Listed (FiniteProof.read ρ s) (FiniteProof.read ρ x) :=
  listed_iff

def alternative (i u x : Expr V) : Claim V :=
  .alt (.both (.eq i blank) (no (entry u x))) (.both (no (.eq i blank)) (entry u x))

theorem atPair (i u x : Expr V) :
    Eval grammar ρ (alternative i u x) ↔
      (Rule.fromText (fork (FiniteProof.read ρ i) (FiniteProof.read ρ u))).Yes
        (FiniteProof.read ρ x) := by
  let s := FiniteProof.read ρ u
  let z := FiniteProof.read ρ x
  apply (or_congr (and_congr Iff.rfl (not_congr (atEntry ρ u x)))
    (and_congr Iff.rfl (atEntry ρ u x))).trans
  change (FiniteProof.read ρ i = tip ∧ ¬Listed s z ∨ FiniteProof.read ρ i ≠ tip ∧ Listed s z)
    ↔ (Rule.fromText (fork (FiniteProof.read ρ i) s)).Yes z
  cases FiniteProof.read ρ i with
  | tip =>
    exact ⟨fun h => ((h.resolve_right (fun k => k.1 rfl))).2,fun h => .inl ⟨rfl,h⟩⟩
  | fork a b =>
    have e := (Raw.apart a b).symm
    exact ⟨fun h => (h.resolve_left (fun k => e k.1)).2,fun h => .inr ⟨e,h⟩⟩

def answer (t x : Expr V) : Claim V :=
  .ex (.ex (.both (.eq (up (up t)) (.pair (up head) head))
    (alternative (up head) head (up (up x)))))

theorem atAnswer (t x : Expr V) :
    Eval grammar ρ (answer t x) ↔
      (Rule.fromText (FiniteProof.read ρ t)).Yes (FiniteProof.read ρ x) := by
  have m (i u : Sign) :
      Eval grammar (place (place ρ i) u)
        (.both (.eq (up (up t)) (.pair (up head) head))
          (alternative (up head) head (up (up x)))) ↔
      FiniteProof.read ρ t = fork i u ∧ (Rule.fromText (fork i u)).Yes (FiniteProof.read ρ x) := by
    apply (and_congr Iff.rfl (atPair _ _ _ _)).trans
    change FiniteProof.read _ (up (up t)) = fork i u ∧
      (Rule.fromText (fork i u)).Yes (FiniteProof.read _ (up (up x))) ↔ _
    rw [read_up,read_up,read_up,read_up]
  apply (exists_congr fun i => exists_congr fun u => m i u).trans
  refine ⟨?_,?_⟩
  · rintro ⟨i,u,e,k⟩
    rw [e]
    exact k
  cases FiniteProof.read ρ t with
  | tip => exact fun k => (Rule.absent _ k).elim
  | fork i u => exact fun k => ⟨i,u,rfl,k⟩

end Formulas

end Patterns

end ReasonProblem.Diagrams.Reflection
