import Knowing.OrbitEstimate

/-! # Exactly how many graphs are fixed by swapping two vertices? -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction

namespace SwapCode
variable {V : Type} {a b : V}

/-- Forget the edges meeting the first vertex but not the second. -/
def omitEdge (a b : V) (e : Pair V) := a ∈ e.val ∧ b ∉ e.val

def chooseEdge (a b : V) (e : Pair V) : Pair V :=
  if omitEdge a b e then sendPair (swap a b) e else e

theorem mem_swap (a b x : V) (e : Pair V) :
    x ∈ (sendPair (swap a b) e).val ↔ (swap a b) x ∈ e.val := by
  simp [sendPair,mem_map_equiv]

theorem kept (a b : V) (e : Pair V) : ¬ omitEdge a b (chooseEdge a b e) := by
  unfold chooseEdge
  split
  · rename_i h
    simp [omitEdge,mem_swap,h.2]
  · assumption

theorem agree (a b : V) (e : Pair V) :
    chooseEdge a b (sendPair (swap a b) e) = chooseEdge a b e := by
  have inv : sendPair (swap a b) (sendPair (swap a b) e) = e := by
    apply Subtype.ext
    ext x
    simp [mem_swap,swap_apply_def]
    split_ifs <;> simp_all
  have same (h : a ∈ e.val ↔ b ∈ e.val) : sendPair (swap a b) e = e := by
    apply Subtype.ext
    ext x
    rw [mem_swap]
    by_cases ha : x = a
    · simpa [ha] using h.symm
    by_cases hb : x = b
    · simpa [hb] using h
    rw [swap_apply_of_ne_of_ne ha hb]
  by_cases h : a ∈ e.val ↔ b ∈ e.val
  · rw [same h]
  unfold chooseEdge omitEdge
  rw [inv,mem_swap,mem_swap,swap_apply_left,swap_apply_right]
  by_cases ha : a ∈ e.val <;> by_cases hb : b ∈ e.val <;> simp_all

abbrev kernel (a b : V) := {e : Pair V // ¬ omitEdge a b e}

def codec (a b : V) : fixedBy (Graph V) (swap a b) ≃ (kernel a b → Bool) where
  toFun g e := g.val.edge e.val
  invFun f := ⟨⟨fun e => f ⟨chooseEdge a b e, kept a b e⟩⟩, by
    apply mem_fixedBy.mpr
    apply Graph.ext
    intro e
    change f ⟨chooseEdge a b (sendPair (swap a b) e),_⟩ = f ⟨chooseEdge a b e,_⟩
    exact congrArg f (Subtype.ext (agree a b e))⟩
  left_inv g := by
    apply Subtype.ext
    apply Graph.ext
    intro e
    change g.val.edge (chooseEdge a b e) = _
    unfold chooseEdge
    split
    · exact invariant (swap a b) g e
    · rfl
  right_inv f := by
    funext e
    exact congrArg f (Subtype.ext (show chooseEdge a b e.val = e.val by simp [chooseEdge,e.property]))

variable [Fintype V]

theorem omitted (ne : a ≠ b) :
    Fintype.card {e : Pair V // omitEdge a b e} = Fintype.card V - 2 := by
  let S := ((univ : Finset V).erase a).erase b
  have different (v : ↥S) : v.val ≠ b ∧ v.val ≠ a := by
    simpa only [S,mem_erase,mem_univ,and_true] using v.property
  let f : ↥S → {e : Pair V // omitEdge a b e} := fun v =>
    ⟨⟨{a,v.val},by simp [(different v).2.symm]⟩,
      by simp [omitEdge,ne.symm,(different v).1.symm]⟩
  have bij : Function.Bijective f := by
    constructor
    · intro v w h
      have h' : (f v).val.val = (f w).val.val :=
        congrArg (fun z => z.val.val) h
      have hv : v.val ∈ (f v).val.val := by simp [f]
      rw [h'] at hv
      exact Subtype.ext (by simpa [f,(different v).2] using hv)
    · rintro ⟨⟨s,two⟩,ha,hb⟩
      change a ∈ s at ha
      change b ∉ s at hb
      obtain ⟨x,y,hxy,rfl⟩ := card_eq_two.mp two
      simp only [mem_insert,mem_singleton] at ha hb
      rcases ha with rfl | rfl
      · exact ⟨⟨y, by simp [S,hxy.symm,show y ≠ b from fun e => hb (.inr e.symm)]⟩,rfl⟩
      · refine ⟨⟨x, by simp [S,hxy,show x ≠ b from fun e => hb (.inl e.symm)]⟩,?_⟩
        exact Subtype.ext (Subtype.ext (pair_comm _ _))
  rw [← Fintype.card_congr (Equiv.ofBijective f bij)]
  rw [Fintype.card_coe]
  simp [S,card_erase_of_mem,ne.symm,Nat.sub_sub]

theorem fixed_count (ne : a ≠ b) :
    Fintype.card (fixedBy (Graph V) (swap a b)) =
      2^((Fintype.card V).choose 2 - (Fintype.card V - 2)) := by
  rw [Fintype.card_congr (codec a b),Fintype.card_fun,Fintype.card_bool]
  unfold kernel
  rw [Fintype.card_subtype_compl,omitted ne,Fintype.card_finset_len]

end SwapCode

end Knowing.Unnamed
