import ReasonProblem.Diagrams.DecidingAFormula

/-! A finite set of closed premises can be used at any finite stack of free
parameters. Binding the stack yields a closed instance of a scheme. All
manipulations below build deductions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V W : Type} {p q : Formula V} {F : Statement → Prop} {a b : Statement}

def Derives (F : Statement → Prop) (p : Formula V) :=
  ∃ h, Part F h ∧ Nonempty (Deduction (liftClosed h) p)

namespace Derives

theorem closed (h : proofFrom F a) : Derives F (liftClosed (V := V) a) := by
  obtain ⟨c,k,⟨d⟩⟩ := h
  exact ⟨c,k,replay d Empty.elim⟩

theorem paired (x : Derives F p) (y : Derives F q) : Derives F (.and p q) := by
  obtain ⟨a,h,⟨d⟩⟩ := x
  obtain ⟨b,k,⟨e⟩⟩ := y
  exact ⟨.and a b,.together h k,⟨.both (.pass (.left .given) d) (.pass (.right .given) e)⟩⟩

theorem pass (x : Derives F p) (d : Deduction p q) : Derives F q := by
  obtain ⟨a,h,⟨e⟩⟩ := x
  exact ⟨a,h,⟨.pass e d⟩⟩

theorem general {t : Formula (Option V)} (h : Derives F t) : Derives F (.all t) := by
  obtain ⟨a,k,⟨d⟩⟩ := h
  have g : liftClosed a = older (liftClosed (V := V) a) := (staysClosed a some).symm
  rw [g] at d
  exact ⟨a,k,⟨.general d⟩⟩

theorem finish (h : Derives F a) : proofFrom F a := by
  obtain ⟨c,k,⟨d⟩⟩ := h
  unfold liftClosed at d
  rw [straight c Empty.elim (fun i => i.elim)] at d
  exact ⟨c,k,⟨d⟩⟩

end Derives

theorem cited (t : F a) : proofFrom F a := ⟨_,.one t,⟨.given⟩⟩

theorem twoProofs (h : proofFrom F a) (k : proofFrom F b) : proofFrom F (.and a b) := by
  obtain ⟨c,t,⟨d⟩⟩ := h
  obtain ⟨f,g,⟨e⟩⟩ := k
  exact ⟨.and c f,.together t g,⟨.both (.pass (.left .given) d) (.pass (.right .given) e)⟩⟩

theorem fromScheme {S : {U : Type} → Formula U → Prop}
    (s : Slots V) (h : ∀ a, Closure (@S) a → proofFrom F a)
    (k : Closure (@S) p) (f : V → W) : Derives F (rename p f) := by
  induction s with
  | none =>
    have g := sequential p id f Empty.elim (fun i => i.elim)
    rw [straight p id (fun _ => rfl)] at g
    rw [g]
    exact .closed (h _ k)
  | add _ ih =>
    let g := fun i => f (some i)
    obtain ⟨a,t,⟨d⟩⟩ := ih (.bind k) g
    have e : supply (rename p (liftVar g)) (f none) = rename p f :=
      sequential p _ _ _ (by rintro (_|i) <;> rfl)
    exact ⟨a,t,⟨e ▸ Deduction.specialize (f none) d⟩⟩

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
