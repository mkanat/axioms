import ReasonProblem.Diagrams.Reader

/-! The language of pure sets. Bound variables get a new slot. The
quantifier transfer uses a witness locally and never chooses an assignment
of representatives for all names at once. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Formula : Type → Type 1 where
  | equal {V : Type} (i j : V) : Formula V
  | member {V : Type} (i j : V) : Formula V
  | bot {V : Type} : Formula V
  | and {V : Type} (p q : Formula V) : Formula V
  | or {V : Type} (p q : Formula V) : Formula V
  | imp {V : Type} (p q : Formula V) : Formula V
  | all {V : Type} (p : Formula (Option V)) : Formula V
  | ex {V : Type} (p : Formula (Option V)) : Formula V

def place {V D : Type} (ρ : V → D) (x : D) : Option V → D
  | none => x
  | some v => ρ v

def Holds {D : Type} (E M : D → D → Prop) : {V : Type} → Formula V → (V → D) → Prop
  | _,.equal i j,ρ => E (ρ i) (ρ j)
  | _,.member i j,ρ => M (ρ i) (ρ j)
  | _,.bot,_ => False
  | _,.and p q,ρ => Holds E M p ρ ∧ Holds E M q ρ
  | _,.or p q,ρ => Holds E M p ρ ∨ Holds E M q ρ
  | _,.imp p q,ρ => Holds E M p ρ → Holds E M q ρ
  | _,.all p,ρ => ∀ x, Holds E M p (place ρ x)
  | _,.ex p,ρ => ∃ x, Holds E M p (place ρ x)

variable {V D : Type}

theorem transfer (E M : D → D → Prop) (f : D → Name)
    (eq : ∀ x y, E x y ↔ f x ≈ᵈ f y) (mem : ∀ x y, M x y ↔ f x ∈ᵈ f y)
    (surj : ∀ a, ∃ x, f x ≈ᵈ a) (p : Formula V) (ρ : V → D) (σ : V → Name)
    (e : ∀ i, f (ρ i) ≈ᵈ σ i) : Holds E M p ρ ↔ Holds Same Member p σ := by
  have extend {W : Type} {s : W → D} {t : W → Name} (k : ∀ i, f (s i) ≈ᵈ t i)
      {x y} (u : f x ≈ᵈ y) : ∀ i, f (place s x i) ≈ᵈ place t y i := by
    rintro (_|i)
    · exact u
    exact k i
  induction p with
  | equal i j => exact (eq _ _).trans ⟨fun h => (e i).symm.trans (h.trans (e j)),
      fun h => (e i).trans (h.trans (e j).symm)⟩
  | member i j => exact (mem _ _).trans (member_congr (e i) (e j))
  | bot => exact Iff.rfl
  | and _ _ h k => exact and_congr (h _ _ e) (k _ _ e)
  | or _ _ h k => exact or_congr (h _ _ e) (k _ _ e)
  | imp _ _ h k => exact imp_congr (h _ _ e) (k _ _ e)
  | all _ h =>
    constructor
    · intro m y
      obtain ⟨x,u⟩ := surj y
      exact (h _ _ (extend e u)).mp (m x)
    exact fun m x => (h _ _ (extend e (Same.refl (f x)))).mpr (m (f x))
  | ex _ h =>
    constructor
    · rintro ⟨x,m⟩
      exact ⟨f x,(h _ _ (extend e (Same.refl (f x)))).mp m⟩
    rintro ⟨y,m⟩
    obtain ⟨x,u⟩ := surj y
    exact ⟨x,(h _ _ (extend e u)).mpr m⟩

theorem agrees (p : Formula V) {ρ σ : V → Name} (e : ∀ i, ρ i ≈ᵈ σ i) :
    Holds Same Member p ρ ↔ Holds Same Member p σ :=
  transfer Same Member id (fun _ _ => Iff.rfl) (fun _ _ => Iff.rfl)
    (fun a => ⟨a,.refl _⟩) p ρ σ e

theorem separation_scheme (p : Formula (Option V)) (ρ : V → Name) (a : Name) :
    ∃ b, ∀ x, x ∈ᵈ b ↔ x ∈ᵈ a ∧ Holds Same Member p (place ρ x) := by
  refine ⟨_,separation a (Q := fun x => Holds Same Member p (place ρ x)) ?_⟩
  intro x y e
  apply (agrees p _).mp
  rintro (_|i)
  · exact e
  exact Same.refl _

def relation (p : Formula (Option (Option V))) (ρ : V → Name) (x y : Name) :=
  Holds Same Member p (place (place ρ x) y)

theorem stable (p : Formula (Option (Option V))) (ρ : V → Name) :
    Stable (relation p ρ) := by
  intro x y u v e k
  unfold relation
  apply (agrees p _).mp
  rintro (_|(_|i))
  · exact k
  · exact e
  exact Same.refl _

theorem replacement_scheme (p : Formula (Option (Option V))) (ρ : V → Name) (a : Name)
    (r : Functional a (relation p ρ)) :
    (∃ b, Image a (relation p ρ) b) ↔ Presented a (relation p ρ) :=
  replacement_iff (stable p ρ) r

namespace Reader
variable {S : Type} (r : Reader S)

def models (p : Formula V) :=
  Holds (D := {s // r.domain s}) (fun x y => r.equal x.val y.val)
    (fun x y => r.member x.val y.val) p

theorem truth (h : r.Full) (p : Formula V)
    (ρ : V → {s // r.domain s}) (σ : V → Name) (e : ∀ i, value h (ρ i) ≈ᵈ σ i) :
    r.models p ρ ↔ Holds Same Member p σ :=
  transfer _ _ _ (equal_iff h) (member_iff h) (covers h) p ρ σ e

end Reader
end ReasonProblem.Diagrams
