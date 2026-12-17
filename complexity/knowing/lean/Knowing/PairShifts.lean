import Knowing.FreeEdges

/-! # Only unresolved pairs can contribute a weight-two violation in a walk step -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

variable {V I : Type} [Fintype V] [Fintype I]

def col (U : V → I → F) (i : I) : V → F := fun v => U v i

/-- The sole exception to orthogonality is the constant column. -/
def WalkGram (U : V → I → F) :=
  ∀ i, (col U i = fun _ => 1) ∨ ∀ t, dot (col U i) (col U t) = 0

theorem gram_walk {A : Matrix V V F} (h : Simple A) (j : ℕ) :
    WalkGram (fun v (i : Fin j) => walk A i.val v) := by
  intro i
  by_cases z : i.val=0
  · left
    ext v
    simp [col,z,walk]
  right
  intro t
  change dot (walk A i.val) (walk A t.val) = 0
  rcases le_total t.val i.val with p|p
  · rw [dot_swap]
    obtain ⟨a,eq⟩ : ∃ a, i.val=a+1 := ⟨i.val-1,by omega⟩
    rw [eq]
    exact walk_constraints h a _ (by omega)
  obtain ⟨a,eq⟩ : ∃ a, t.val=a+1 := ⟨t.val-1,by omega⟩
  rw [eq]
  exact walk_constraints h a _ (by omega)

theorem flip_even (e : Pair V) : dot (flip e) (fun _ => 1) = 0 := by
  simp only [dot,flip,one_mul,←sum_filter]
  have pe : univ.filter (fun v => v ∈ e.val) = e.val := by ext; simp
  rw [pe,sum_const,e.property,two_smul,twice]

variable {U : V → I → F}

theorem WalkGram.only_ties (h : WalkGram U) (c : I → F) (e : Pair V)
    (feasible : guess U (c,some e) ∈ fiber U 0) : e ∈ tied U := by
  refine mem_filter.mpr ⟨mem_univ _,fun i => ?_⟩
  change dot (flip e) (col U i) = 0
  rcases h i with constant|orthogonal
  · rw [constant,flip_even]
  have eq : dot (col U i) (predict U c + flip e) = 0 :=
    congrFun (mem_filter.mp feasible).2 i
  have z : evaluate U (col U i) = 0 := funext fun t => by
    change dot (col U t) (col U i) = 0
    rw [dot_swap,orthogonal]
  rw [dot_swap,dot_add,←transpose_dot,z] at eq
  simpa [dot] using eq

theorem hits_card (b : I → F) (U : V → I → F) :
    ∑ x ∈ fiber U b, hits U x =
      (univ.filter fun p => guess U p ∈ fiber U b).card := by
  simp only [hits,card_filter]
  rw [sum_comm]
  simp

def restricted (U : V → I → F) : Finset (Guess V I) :=
  univ ×ˢ insert none ((tied U).image some)

theorem WalkGram.hits_bound (h : WalkGram U) :
    ∑ x ∈ fiber U 0, hits U x ≤ 2^Fintype.card I * ((tied U).card + 1) := by
  rw [hits_card]
  have sub : (univ.filter fun p => guess U p ∈ fiber U 0) ⊆ restricted U := by
    rintro ⟨c,_|e⟩ hp
    · simp [restricted]
    have mem := h.only_ties c e (mem_filter.mp hp).2
    simp [restricted,mem]
  apply (card_le_card sub).trans_eq
  unfold restricted
  rw [card_product,card_insert_of_notMem (by simp),card_image_of_injective _ (Option.some_injective _)]
  simp [F,ZMod.card]

end Knowing.Unnamed
