import ReasonProblem.Diagrams.SpaceAxioms

/-! Read the explicit formulas. Each occurrence of an atomic grammatical test
agrees exactly with the finite derivation relation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

variable {N V : Type}
abbrev Assign (V : Type) := V → Sign → Prop
abbrev givenAt (ρ : N → Sign) (p : Term N) := p.value signs ρ

abbrev sat (ρ : N → Sign) (δ : Assign V) (p : Saying N V) :=
  p.eval signs (fun _ => True) ρ δ

variable (ρ : N → Sign) (δ : Assign V)

theorem grammarTest (t : Term N) :
    sat ρ δ (permitted t) ↔ Written grammar (givenAt ρ t) := by
  have h (U : Sign → Prop) : sat ρ (place δ U) ((grammar.change Empty.elim).say none) ↔
      Closed signs grammar U := by
    apply (Rules.says _ _ _ _ _ _).trans
    exact grammar.changed signs U (fun i => i.elim)
  apply Iff.trans _ (actual _).symm
  exact ⟨fun g U _ c => g U trivial ((h U).mpr c),
    fun g U _ c => g U trivial ((h U).mp c)⟩

theorem nowAt (s i : Term N) :
    sat ρ δ (now s i) ↔ Listed (givenAt ρ s) (givenAt ρ i) :=
  (grammarTest ρ δ (listed s i)).trans listed_iff

theorem namesAt (s p : Term N) :
    sat ρ δ (names s p) ↔ Form (givenAt ρ s) (givenAt ρ p) :=
  (grammarTest ρ δ (form s p)).trans form_iff

theorem contributesAt (p i : Term N) :
    sat ρ δ (contributes p i) ↔ Uses (givenAt ρ p) (givenAt ρ i) :=
  (grammarTest ρ δ (uses p i)).trans uses_iff

theorem identifiesAt (s x y : Term N) :
    sat ρ δ (identifies s x y) ↔ Same (givenAt ρ s) (givenAt ρ x) (givenAt ρ y) :=
  (grammarTest ρ δ (same s x y)).trans same_iff

theorem iteratesAt (p y t : Term N) :
    sat ρ δ (iterates p y t) ↔ Later (givenAt ρ p) (givenAt ρ y) (givenAt ρ t) :=
  (grammarTest ρ δ (later p y t)).trans later_iff

theorem formsAt (s x y : Term N) :
    sat ρ δ (forms s x y) ↔ Collection (givenAt ρ s) (givenAt ρ x) (givenAt ρ y) :=
  and_congr (namesAt ρ δ s x)
    (and_congr (namesAt ρ δ s y) (not_congr (identifiesAt ρ δ s x y)))

theorem shifted (p : Term N) (x : Sign) : givenAt (place ρ x) (up p) = givenAt ρ p :=
  p.changed signs (fun _ => rfl)

def ClassicalCases := ∀ p : Prop, p ∨ ¬p

theorem someAt (em : ClassicalCases) (p : Saying (Option N) V) :
    sat ρ δ (someN p) ↔ ∃ x, sat (place ρ x) δ p := by
  refine ⟨fun h => ?_,fun ⟨x,k⟩ n => n x k⟩
  exact (em _).elim id fun u => (h fun x g => u ⟨x,g⟩).elim

theorem predicateAt (em : ClassicalCases) (p : Saying N (Option V)) :
    sat ρ δ (someP p) ↔ ∃ U, sat ρ (place δ U) p := by
  refine ⟨fun h => ?_,fun ⟨U,k⟩ n => n U trivial k⟩
  exact (em _).elim id fun u => (h fun U _ g => u ⟨U,g⟩).elim

theorem eitherAt (em : ClassicalCases) (p q : Saying N V) :
    sat ρ δ (either p q) ↔ sat ρ δ p ∨ sat ρ δ q :=
  ⟨fun h => (em _).elim Or.inl (fun k => .inr (h k)),
   fun h e => h.elim (fun k => (e k).elim) id⟩

theorem agreeAt (p q : Saying N V) : sat ρ δ (agree p q) ↔ (sat ρ δ p ↔ sat ρ δ q) :=
  ⟨fun h => ⟨h.1,h.2⟩,fun h => ⟨h.mp,h.mpr⟩⟩

end Space

end ReasonProblem.Diagrams.Reflection
