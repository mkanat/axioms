import ReasonProblem.Recognition.Lists

/-! Useful closure facts for the FiniteRecord notion of a program. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord
noncomputable section
open Classical

variable {J X Y : Type} [Primcodable X] [Primcodable Y]

theorem on_fields {P : X → Prop} {f g : X → W J} (c : ComputablePred P)
    (a : Computed f) (b : Computed g) : Computed fun x => if P x then f x else g x :=
  fun i => (Calc.branch c (a i) (b i)).change fun x => by dsimp only; split <;> rfl

theorem zeroes : Computed fun _ : X => (0 : W J) := fun _ => Calc.zero

theorem pull_fields {f : Y → W J} {u : X → Y} (h : Computed f) (a : Computable u) :
    Computed fun x => f (u x) := fun i => (h i).comp a

theorem fields_equal {f g : X → W J} (h : Computed f) (e : ∀ x, f x = g x) :
    Computed g := (show f = g from funext e) ▸ h

variable [Fintype J]

theorem ListedQuestion.pullback {f : Y → Question J} {u : X → Y}
    (h : ListedQuestion f) (a : Computable u) : ListedQuestion fun x => f (u x) :=
  ⟨fun i => (h.1 i).comp a,fun i => (h.2.1 i).comp a,fun i => (h.2.2 i).comp a⟩

theorem conditional {P A B : X → Prop} (c : ComputablePred P)
    (a : ComputablePred A) (b : ComputablePred B) :
    ComputablePred fun x => if P x then A x else B x :=
  (either (both c a) (both c.not b)).of_eq fun x => by by_cases t : P x <;> simp [t]

theorem select {P : X → Prop} {a b : X → Question J}
    (c : ComputablePred P) (h : ListedQuestion a) (k : ListedQuestion b) :
    ListedQuestion fun x => if P x then a x else b x :=
  ⟨fields_equal (on_fields c h.1 k.1) (fun _ => by dsimp only; split <;> rfl),
    fields_equal (on_fields c h.2.1 k.2.1) (fun _ => by dsimp only; split <;> rfl),
    fields_equal (on_fields c h.2.2 k.2.2) (fun _ => by dsimp only; split <;> rfl)⟩

end
end ReasonProblem.Recognition
