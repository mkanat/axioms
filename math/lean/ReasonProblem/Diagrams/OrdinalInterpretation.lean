import ReasonProblem.Diagrams.OrderReading

/-! Every guarded sentence reads as the usual pure membership sentence on the
stated domain. Each denial also excludes every certificate for the positive
translation, including certificates with induction enabled. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

abbrev Element := {x : Sign // Here x}
def Belongs (x y : Element) := Contains y.val x.val

theorem readsAs {V : Type} (p : Formula V) (ρ : V → Sign) (δ : V → Element)
    (e : ∀ i, ρ i = (δ i).val) :
    Eval order ρ (translate p) ↔ Holds Eq Belongs p δ := by
  have plusOne {W : Type} {r : W → Sign} {d : W → Element}
      (t : ∀ i, r i = (d i).val) (x : Element) :
      ∀ i, place r x.val i = (place d x i).val := by
    rintro (_|i)
    · exact rfl
    exact t i
  induction p with
  | equal i j =>
    change ρ i = ρ j ↔ δ i = δ j
    rw [e,e]
    exact ⟨Subtype.ext,congrArg Subtype.val⟩
  | member i j =>
    change Contains (ρ j) (ρ i) ↔ Belongs (δ i) (δ j)
    rw [e,e]
    exact Iff.rfl
  | bot => exact Iff.rfl
  | and _ _ h k => exact and_congr (h _ _ e) (k _ _ e)
  | or _ _ h k => exact or_congr (h _ _ e) (k _ _ e)
  | imp _ _ h k => exact imp_congr (h _ _ e) (k _ _ e)
  | all _ h =>
    exact ⟨fun g x => (h _ _ (plusOne e x)).mp (g x.val x.property),
      fun g x k => (h _ _ (plusOne e ⟨x,k⟩)).mpr (g ⟨x,k⟩)⟩
  | ex _ h =>
    exact ⟨fun ⟨x,k,u⟩ => ⟨⟨x,k⟩,(h _ _ (plusOne e ⟨x,k⟩)).mp u⟩,
      fun ⟨x,u⟩ => ⟨x.val,x.property,(h _ _ (plusOne e x)).mpr u⟩⟩

variable {mode : Bool} {p : Formula Empty}

theorem holds (d : Proves mode p) : Holds Eq Belongs p Empty.elim :=
  (readsAs p Empty.elim Empty.elim (fun i => i.elim)).mp (certified d)

theorem denial (d : Proves mode (SetLanguage.deny p)) (k : Bool) :
    ¬Nonempty (Proves k p) := fun ⟨c⟩ => certified d (certified c)

theorem limits (k : Bool) :
    ¬Nonempty (Proves k SetLanguage.pairing) ∧ ¬Nonempty (Proves k SetLanguage.powerSet) ∧
    ¬Nonempty (Proves k SetLanguage.nonemptyPart) ∧ ¬Nonempty (Proves k SetLanguage.constantImage) :=
  ⟨denial refute_pair k,denial refute_power k,
    denial refute_separation k,denial refute_replacement k⟩

theorem fragment :
    Nonempty (Proves true SetLanguage.extensionality) ∧
    Nonempty (Proves false SetLanguage.emptySet) ∧
    Nonempty (Proves true SetLanguage.union) ∧ Nonempty (Proves false SetLanguage.infinity) ∧
    Nonempty (Proves false SetLanguage.foundation) ∧ Nonempty (Proves false SetLanguage.choice) :=
  ⟨⟨proves_extensionality⟩,⟨proves_empty⟩,⟨proves_union⟩,⟨proves_infinity⟩,
    ⟨proves_foundation⟩,⟨proves_choice⟩⟩

end FiniteProof

end ReasonProblem.Diagrams.Reflection
