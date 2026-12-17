import Knowing.DropCapacity

/-! # Selecting every slot while omitting any specified copy -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

variable {I D P R X : Type} [Fintype I] [Zero P] {k : ℕ}

def instructions (g : I → D → P) (t : Index D) : Option I → D × P
  | none => (t.2,0)
  | some i => (t.1,g i t.2)

def survives (f : I → D → P → P) (g : I → D → P) (mark : Index D → X → I)
    (t : Index D) (z : Index D × X) :=
  let i := mark z.1 z.2
  part f g i z.1 ≠ part f g i t

def plenty (kept : Choice I D P R k → Prop) :=
  ∀ s l, ∃ r, kept (s,l,r)

theorem pick_all (t : Index D) (f : I → D → P → P) (g : I → D → P)
    (mark : Index D → X → I) {kept : Choice I D P R k → Prop} (enough : plenty kept) :
    ∃ W, compatible (rule g) W ∧ W.card = (Fintype.card I+1)*k ∧
      (∀ y ∈ W, kept y) ∧
      ∀ z, survives f g mark t z → ∀ y ∈ W, fits f g mark z y := by
  choose r hr using enough
  let pick : Slot I k → Choice I D P R k :=
    fun s => (s,instructions g t s.1,r s (instructions g t s.1))
  have inj : Function.Injective pick := fun _ _ eq => congrArg Prod.fst eq
  refine ⟨univ.image pick,compatible.image ?_,?_,?_,?_⟩
  · rintro ⟨a,i⟩ _ ⟨b,j⟩ _ ne
    refine ⟨ne,?_⟩
    cases a <;> cases b <;> rfl
  · rw [card_image_of_injective _ inj,card_univ]
    simp [Slot]
  · intro y hy
    obtain ⟨s,_,rfl⟩ := mem_image.mp hy
    exact hr _ _
  intro z safe y hy
  obtain ⟨⟨i,j⟩,_,rfl⟩ := mem_image.mp hy
  intro eq
  change i = some (mark z.1 z.2) at eq
  subst i
  exact safe

end Knowing.RetainedClique
