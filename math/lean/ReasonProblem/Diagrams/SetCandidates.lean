import ReasonProblem.Diagrams.PartialNames

/-! An interpretation may choose any equivalence as equality. Substitution and
the translated sentence of Extensionality identify that equivalence with having
the same members. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Target FiniteProof

structure Candidate where
  D : Type
  eq : D → D → Prop
  mem : D → D → Prop

namespace Candidate

def Tests (B : Candidate) (p : Formula Empty) := Holds B.eq B.mem p Empty.elim

def Substitution (B : Candidate) :=
  ∀ a b, B.eq a b → ∀ c, (B.mem a c ↔ B.mem b c) ∧ (B.mem c a ↔ B.mem c b)

def Sound (B : Candidate) := B.Substitution ∧ B.Tests SetLanguage.extensionality

variable {B : Candidate}

theorem extensional (h : B.Sound) (a b : B.D) :
    B.eq a b ↔ ∀ i, B.mem i a ↔ B.mem i b :=
  ⟨fun e i => (h.1 a b e i).2,fun e => h.2 a b fun i => ⟨(e i).mp,(e i).mpr⟩⟩

def universeOf (B : Candidate) (h : B.Sound) : Universe where
  Name := B.D
  mem := B.mem
  respects := fun {a b} e i => (h.1 a b ((extensional h _ _).mpr e) i).1

def read (h : B.Sound) (a : B.D) : Obj (B.universeOf h) := name a

theorem equalAt (h : B.Sound) (a b : B.D) : B.eq a b ↔ read h a ≈ᵛ read h b :=
  extensional h a b

theorem memberAt (h : B.Sound) (a b : B.D) : B.mem a b ↔ read h a ∈ᵛ read h b :=
  (memNames (U := B.universeOf h) a b).symm

theorem represents (h : B.Sound) (x : Obj (B.universeOf h)) : ∃ a, read h a ≈ᵛ x :=
  let ⟨a,e⟩ := represented x
  ⟨a,e.symm⟩

theorem transfer (h : B.Sound) {V : Type} (p : Formula V) (ρ : V → B.D)
    (σ : V → Obj (B.universeOf h)) (e : ∀ i, read h (ρ i) ≈ᵛ σ i) :
    Holds B.eq B.mem p ρ ↔ Holds Equal Mem p σ := by
  have extend {W : Type} {s : W → B.D} {t : W → Obj (B.universeOf h)}
      (u : ∀ i, read h (s i) ≈ᵛ t i) {a x} (v : read h a ≈ᵛ x) :
      ∀ j, read h (place s a j) ≈ᵛ place t x j := by
    rintro (_|i)
    · exact v
    exact u i
  induction p with
  | equal i j => exact (equalAt h _ _).trans (eqEq (e i) (e j))
  | member i j => exact (memberAt h _ _).trans (memEq (e i) (e j))
  | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l _ _ e) (r _ _ e)
  | or _ _ l r => exact or_congr (l _ _ e) (r _ _ e)
  | imp _ _ l r => exact imp_congr (l _ _ e) (r _ _ e)
  | all _ ih =>
    constructor
    · intro k x
      obtain ⟨a,u⟩ := represents h x
      exact (ih _ _ (extend e u)).mp (k a)
    exact fun k a => (ih _ _ (extend e (.refl (read h a)))).mpr (k _)
  | ex _ ih =>
    constructor
    · rintro ⟨a,k⟩
      exact ⟨_,(ih _ _ (extend e (.refl (read h a)))).mp k⟩
    rintro ⟨x,k⟩
    obtain ⟨a,u⟩ := represents h x
    exact ⟨a,(ih _ _ (extend e u)).mpr k⟩

theorem tested (h : B.Sound) (p : Formula Empty) :
    B.Tests p ↔ TrueIn (B.universeOf h) p :=
  transfer h p Empty.elim Empty.elim (fun i => i.elim)

end Candidate

end Henkin

end ReasonProblem.Diagrams.Reflection
