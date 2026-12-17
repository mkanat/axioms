import ReasonProblem.Diagrams.SetCandidates

/-! Free positions in a set formula. A requested list of values is carried by a
finite stack of optional variables. Combining two stacks needs no comparison of
the values. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof
open Coding FiniteProof Target

inductive Slots : Type → Prop where
  | none : Slots Empty
  | add {V} : Slots V → Slots (Option V)

def Occurs : {V : Type} → Formula V → V → Prop
  | _,.equal a b,i => i = a ∨ i = b
  | _,.member a b,i => i = a ∨ i = b
  | _,.bot,_ => False
  | _,.and p q,i => Occurs p i ∨ Occurs q i
  | _,.or p q,i => Occurs p i ∨ Occurs q i
  | _,.imp p q,i => Occurs p i ∨ Occurs q i
  | _,.all p,i => Occurs p (some i)
  | _,.ex p,i => Occurs p (some i)

variable {D V W : Type}

def Includes (ρ : V → D) (σ : W → D) := ∀ i, ∃ j, ρ i = σ j

theorem stack (a : Slots V) (b : Slots W) (ρ : V → D) (σ : W → D) :
    ∃ (X : Type) (_ : Slots X) (δ : X → D), Includes ρ δ ∧ Includes σ δ := by
  induction a with
  | none => exact ⟨W,b,σ,fun i => i.elim,fun i => ⟨i,rfl⟩⟩
  | add _ ih =>
    obtain ⟨X,k,δ,l,r⟩ := ih (fun i => ρ (some i))
    refine ⟨Option X,.add k,place δ (ρ none),?_,?_⟩
    · rintro (_|i)
      · exact ⟨none,rfl⟩
      obtain ⟨j,e⟩ := l i
      exact ⟨some j,e⟩
    intro i
    obtain ⟨j,e⟩ := r i
    exact ⟨some j,e⟩

def Packed (ρ : V → D) (p : V → Prop) :=
  ∃ (W : Type) (_ : Slots W) (τ : W → D), ∀ i, p i → ∃ j, ρ i = τ j

variable {ρ : V → D} {p q : V → Prop}

theorem Packed.both (h : Packed ρ p) (k : Packed ρ q) :
    Packed ρ (fun i => p i ∨ q i) := by
  obtain ⟨_,a,m,f⟩ := h
  obtain ⟨_,b,n,g⟩ := k
  obtain ⟨_,u,δ,l,r⟩ := stack a b m n
  refine ⟨_,u,δ,?_⟩
  rintro i (x|x)
  · obtain ⟨t,e⟩ := f i x
    obtain ⟨j,v⟩ := l t
    exact ⟨j,e.trans v⟩
  obtain ⟨t,e⟩ := g i x
  obtain ⟨j,v⟩ := r t
  exact ⟨j,e.trans v⟩

theorem packedVar (ρ : V → D) (v : V) : Packed ρ (fun i => i = v) :=
  ⟨Option Empty,.add .none,fun _ => ρ v,fun _ e => ⟨none,congrArg ρ e⟩⟩

theorem Packed.leave {d : D} {P : Option V → Prop} (h : Packed (place ρ d) P) :
    Packed ρ (fun i => P (some i)) :=
  let ⟨W,k,τ,f⟩ := h
  ⟨W,k,τ,fun i => f (some i)⟩

theorem positions (d : D) (p : Formula V) (ρ : V → D) : Packed ρ (Occurs p) := by
  induction p with
  | equal i j | member i j => exact (packedVar ρ i).both (packedVar ρ j)
  | bot => exact ⟨Empty,.none,Empty.elim,fun _ h => False.elim h⟩
  | and _ _ l r | or _ _ l r | imp _ _ l r => exact (l ρ).both (r ρ)
  | all _ h | ex _ h => exact (h (place ρ d)).leave

end SetProof

end ReasonProblem.Diagrams.Reflection
