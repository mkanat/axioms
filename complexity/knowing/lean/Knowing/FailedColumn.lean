import Knowing.TieCount

/-! # Paying for deficient or pair-constrained columns, including repeated predictions -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

variable {V I : Type} [Fintype V] [Fintype I]

abbrev Guess (V I : Type) := (I → F) × Option (Pair V)

def guess (U : V → I → F) (p : Guess V I) : V → F :=
  predict U p.1 + p.2.elim 0 flip

def hits (U : V → I → F) (x : V → F) :=
  (univ.filter fun p => guess U p = x).card

variable {U : V → I → F} {x : V → F}

omit [Fintype V] in
theorem predict_next (f : Option I → F) (v : V) :
    predict (extend U x) f v =
      f none * x v + predict U (fun i => f (some i)) v := by
  simp only [predict,dot,Fintype.sum_option,extend,Option.elim_none,Option.elim_some]

theorem hits_zero (p : hits U x = 0) (f : Option I → F)
    (e : Option (Pair V)) (w : predict (extend U x) f = e.elim 0 flip) :
    f none = 0 := by
  by_contra bad
  have bit : f none = 1 :=
    (show ∀ a : F, a ≠ 0 → a = 1 by decide) _ bad
  let q : Guess V I := (fun i => f (some i),e)
  have eq : guess U q = x := by
    ext v
    have a := congrFun w v
    rw [predict_next,bit,one_mul] at a
    change predict U (fun i => f (some i)) v + (e.elim (0 : V → F) flip) v = x v
    rw [← a,add_left_comm,twice,add_zero]
  have pos : 0 < hits U x := card_pos.mpr ⟨q,mem_filter.mpr ⟨mem_univ _,eq⟩⟩
  exact pos.ne' p

theorem Clean.next (h : Clean U) (p : hits U x = 0) :
    Clean (extend U x) := by
  constructor
  · intro f w
    have z := hits_zero p f none w
    have d : (fun i => f (some i)) = 0 := h.full _ (by
      ext v
      simpa only [predict_next,z,zero_mul,zero_add] using congrFun w v)
    ext i
    cases i
    · exact z
    exact congrFun d _
  intro f e w
  have z := hits_zero p f (some e) w
  apply h.apart (fun i => f (some i)) e
  ext v
  simpa only [predict_next,z,zero_mul,zero_add] using congrFun w v

theorem all_hits (U : V → I → F) :
    ∑ x, hits U x = 2^Fintype.card I * ((Fintype.card V).choose 2 + 1) := by
  simp only [hits,card_filter]
  rw [sum_comm]
  simp [Guess,Fintype.card_prod,Fintype.card_option,Pair,Fintype.card_finset_len,F,ZMod.card]

end Knowing.Unnamed
