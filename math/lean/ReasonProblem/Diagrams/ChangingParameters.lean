import ReasonProblem.Diagrams.FreePositions

/-! Rename the free occurrences of a given formula with local witnesses. The
new names need only have the right values, so repeated occurrences could have
different names. No global selector occurs in the proof. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof
open Coding FiniteProof Target

variable {U : Universe} {V W X : Type} {p : Formula V}
  {ρ : X → V → Obj U} {σ : X → W → Obj U}

def Provide (ρ : X → V → Obj U) (σ : X → W → Obj U) (i : V) :=
  ∃ j, ∀ u, ρ u i ≈ᵛ σ u j

def under (ρ : X → V → Obj U) (u : X × Obj U) := place (ρ u.1) u.2

theorem provideUnder {q : Formula (Option V)}
    (h : ∀ i, Occurs q (some i) → Provide ρ σ i) :
    ∀ i, Occurs q i → Provide (under ρ) (under σ) i := by
  rintro (_|i) k
  · exact ⟨none,fun _ => .refl _⟩
  obtain ⟨j,f⟩ := h i k
  exact ⟨some j,fun u => f u.1⟩

theorem relabel (p : Formula V) (ρ : X → V → Obj U) (σ : X → W → Obj U)
    (h : ∀ i, Occurs p i → Provide ρ σ i) :
    ∃ q : Formula W, ∀ u, Holds Equal Mem p (ρ u) ↔ Holds Equal Mem q (σ u) := by
  induction p generalizing W X with
  | equal i j =>
    obtain ⟨a,k⟩ := h i (.inl rfl)
    obtain ⟨b,t⟩ := h j (.inr rfl)
    exact ⟨.equal a b,fun u => eqEq (k u) (t u)⟩
  | member i j =>
    obtain ⟨a,k⟩ := h i (.inl rfl)
    obtain ⟨b,t⟩ := h j (.inr rfl)
    exact ⟨.member a b,fun u => memEq (k u) (t u)⟩
  | bot => exact ⟨.bot,fun _ => Iff.rfl⟩
  | and _ _ l r =>
    obtain ⟨p,a⟩ := l ρ σ (fun i g => h i (.inl g))
    obtain ⟨q,b⟩ := r ρ σ (fun i g => h i (.inr g))
    exact ⟨.and p q,fun u => and_congr (a u) (b u)⟩
  | or _ _ l r =>
    obtain ⟨p,a⟩ := l ρ σ (fun i g => h i (.inl g))
    obtain ⟨q,b⟩ := r ρ σ (fun i g => h i (.inr g))
    exact ⟨.or p q,fun u => or_congr (a u) (b u)⟩
  | imp _ _ l r =>
    obtain ⟨p,a⟩ := l ρ σ (fun i g => h i (.inl g))
    obtain ⟨q,b⟩ := r ρ σ (fun i g => h i (.inr g))
    exact ⟨.imp p q,fun u => imp_congr (a u) (b u)⟩
  | all p ih =>
    obtain ⟨q,a⟩ := ih (under ρ) (under σ) (provideUnder (q := p) h)
    exact ⟨.all q,fun u => forall_congr' fun x => a (u,x)⟩
  | ex p ih =>
    obtain ⟨q,a⟩ := ih (under ρ) (under σ) (provideUnder (q := p) h)
    exact ⟨.ex q,fun u => exists_congr fun x => a (u,x)⟩

theorem finiteParameters (d : Obj U) (p : Formula (Option V)) (ρ : V → Obj U) :
    ∃ (W : Type) (_ : Slots W) (q : Formula (Option W)) (σ : W → Obj U),
      ∀ x, Holds Equal Mem p (place ρ x) ↔ Holds Equal Mem q (place σ x) := by
  obtain ⟨W,k,σ,f⟩ := positions d p (place ρ d)
  have u : ∀ i, Occurs p i → Provide (place ρ) (place σ) i := by
    rintro (_|i) h
    · exact ⟨none,fun _ => .refl _⟩
    obtain ⟨j,e⟩ := f (some i) h
    change ρ i = σ j at e
    exact ⟨some j,fun _ => (congrArg (fun t => ρ i ≈ᵛ t) e) ▸ Equal.refl _⟩
  obtain ⟨q,e⟩ := relabel p _ _ u
  exact ⟨W,k,q,σ,e⟩

theorem separationAt {D : Type} {E M : D → D → Prop}
    (q : Formula (Option V)) (ρ : V → D) :
    Holds E M (SetLanguage.separation q) ρ ↔
      ∀ a, ∃ b, ∀ t, M t b ↔ M t a ∧ Holds E M q (place ρ t) := by
  apply forall_congr'
  intro a
  apply exists_congr
  intro b
  apply forall_congr'
  intro t
  have k : Holds E M (SetLanguage.atOne q none (fun i => some (some (some i))))
      (place (place (place ρ a) b) t) ↔ Holds E M q (place ρ t) := by
    apply renamed
    rintro (_|i) <;> rfl
  exact ⟨fun h => ⟨fun u => ⟨(h.1 u).1,k.mp (h.1 u).2⟩,
    fun u => h.2 ⟨u.1,k.mpr u.2⟩⟩,fun h => ⟨fun u => ⟨(h.mp u).1,k.mpr (h.mp u).2⟩,
    fun u => h.mpr ⟨u.1,k.mp u.2⟩⟩⟩

end SetProof

end ReasonProblem.Diagrams.Reflection
