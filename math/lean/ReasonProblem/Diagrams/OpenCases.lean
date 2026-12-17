import ReasonProblem.Diagrams.ReplayingDeductions

/-! A closed premise with all parameters bound can be specialized to any finite
use of open letters. Pack just the occurrences in the formula, using their
actual names. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Henkin Check Coding FiniteProof

variable {V W X : Type} {F : Statement → Prop}

def liftClosed (p : Statement) : Formula V := rename p Empty.elim

theorem staysClosed (p : Statement) (f : V → W) :
    rename (liftClosed p) f = liftClosed p :=
  sequential p Empty.elim f _ (fun i => i.elim)

theorem expand (p : Formula (Option V)) (f : V → W) (x : W) :
    supply (rename p (liftVar f)) x = rename p (place f x) :=
  sequential p _ _ _ (by rintro (_|i) <;> rfl)

theorem alreadyNamed (p : Formula V) (f : W → V) (g : ∀ i, Occurs p i → ∃ j, f j = i) :
    ∃ q : Formula W, rename q f = p := by
  induction p generalizing W with
  | equal i j =>
    obtain ⟨x,e⟩ := g i (.inl rfl)
    obtain ⟨y,u⟩ := g j (.inr rfl)
    exact ⟨.equal x y,congrArg₂ Formula.equal e u⟩
  | member i j =>
    obtain ⟨x,e⟩ := g i (.inl rfl)
    obtain ⟨y,u⟩ := g j (.inr rfl)
    exact ⟨.member x y,congrArg₂ Formula.member e u⟩
  | bot => exact ⟨.bot,rfl⟩
  | and _ _ l r =>
    obtain ⟨x,e⟩ := l f (fun i h => g i (.inl h))
    obtain ⟨y,u⟩ := r f (fun i h => g i (.inr h))
    exact ⟨.and x y,congrArg₂ Formula.and e u⟩
  | or _ _ l r =>
    obtain ⟨x,e⟩ := l f (fun i h => g i (.inl h))
    obtain ⟨y,u⟩ := r f (fun i h => g i (.inr h))
    exact ⟨.or x y,congrArg₂ Formula.or e u⟩
  | imp _ _ l r =>
    obtain ⟨x,e⟩ := l f (fun i h => g i (.inl h))
    obtain ⟨y,u⟩ := r f (fun i h => g i (.inr h))
    exact ⟨.imp x y,congrArg₂ Formula.imp e u⟩
  | all p k | ex p k =>
    have h : ∀ i, Occurs p i → ∃ j, liftVar f j = i := by
      rintro (_|i) t
      · exact ⟨none,rfl⟩
      obtain ⟨j,e⟩ := g i t
      exact ⟨some j,congrArg some e⟩
    obtain ⟨x,e⟩ := k _ h
    first | exact ⟨.all x,congrArg Formula.all e⟩ | exact ⟨.ex x,congrArg Formula.ex e⟩

theorem shrink (p : Formula V) (v : V) :
    ∃ (W : Type) (_ : Slots W) (q : Formula W) (f : W → V), rename q f = p := by
  obtain ⟨W,s,f,g⟩ := positions v p id
  obtain ⟨q,k⟩ := alreadyNamed p f (fun i h => let ⟨j,t⟩ := g i h; ⟨j,t.symm⟩)
  exact ⟨W,s,q,f,k⟩

def splitOn (p : Formula V) := Formula.or p (SetLanguage.deny p)

theorem specializeAll (s : Slots V) (p : Formula V) (k : Closure (@Middle) p) (f : V → W) :
    ∃ a : Statement, Closure (@Middle) a ∧ Nonempty (Deduction (liftClosed a) (rename p f)) := by
  induction s with
  | none =>
    refine ⟨p,k,?_⟩
    have t : rename p f = liftClosed p :=
      by
        have e := sequential p id f Empty.elim (fun i => i.elim)
        rw [straight p id (fun _ => rfl)] at e
        exact e
    rw [t]
    exact ⟨.given⟩
  | add s ih =>
    let g := fun i => f (some i)
    obtain ⟨a,t,⟨d⟩⟩ := ih (.all p) (.bind k) g
    have e : supply (rename p (liftVar g)) (f none) = rename p f :=
      sequential p _ _ _ (by rintro (_|i) <;> rfl)
    exact ⟨a,t,⟨e ▸ Deduction.specialize (f none) d⟩⟩

theorem openCase (p : Formula V) (v : V) :
    ∃ a : Statement, Closure (@Middle) a ∧ Nonempty (Deduction (liftClosed a) (splitOn p)) := by
  obtain ⟨W,s,q,f,rfl⟩ := shrink p v
  exact specializeAll s (splitOn q) (.start ⟨q,rfl⟩) f

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
