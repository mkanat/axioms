import Knowing.WalkBudget

/-! # Any positive-width choice preserves the invariant or finishes the distinct labels -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

variable {V I : Type} [Fintype V] [Fintype I]
variable {U : V → I → F} {x : V → F}

theorem Clean.positive (h : Clean U) (q future : ℕ)
    (a : 0 < 2^Fintype.card V - fee U x q future) :
    Clean (extend U x) := by
  apply h.next
  by_contra p
  have z := Nat.mul_le_mul_left (2^Fintype.card V) (Nat.one_le_iff_ne_zero.mpr p)
  unfold fee at a
  omega

theorem tie (a b : V) (ne : a ≠ b) (rows : U a = U b) : 0 < (tied U).card := by
  let e : Pair V := ⟨{a,b}, by simp [ne]⟩
  refine card_pos.mpr ⟨e, mem_filter.mpr ⟨mem_univ _,fun i => ?_⟩⟩
  simp only [dot,flip,mul_ite,mul_one,mul_zero,←sum_filter]
  have pe : univ.filter (fun v => v ∈ e.val) = {a,b} := by ext; simp [e]
  rw [pe,sum_pair ne,rows,twice]

theorem distinct (U : V → I → F) (scale : ℕ)
    (a : 0 < scale - scale * (tied U).card) : Function.Injective U := by
  intro v w h
  by_contra bad
  have z := Nat.mul_le_mul_left scale (tie v w bad h)
  rw [Nat.mul_one] at z
  omega

theorem start_clean (V : Type) [Fintype V] (n : 2 < Fintype.card V) :
    Clean (fun (_ : V) (_ : Unit) => 1) := by
  have f (e : Pair V) : ∃ v, v ∉ e.val := by
    by_contra! all
    have eq := eq_univ_of_forall all
    have a := e.property
    rw [eq,card_univ] at a
    omega
  constructor
  · intro c w
    have pos : 0 < Fintype.card V := by omega
    obtain ⟨v⟩ := Fintype.card_pos_iff.mp pos
    ext i
    cases i
    simpa [predict,dot] using congrFun w v
  intro c e h
  obtain ⟨v,neg⟩ := f e
  obtain ⟨w,pos⟩ := card_pos.mp (show 0 < e.val.card by rw [e.property]; decide)
  have z := congrFun h v
  have o := congrFun h w
  simp [predict,dot,flip,neg] at z
  simp [predict,dot,flip,pos,z] at o

theorem start_ties (V : Type) [Fintype V] :
    (tied (fun (_ : V) (_ : Unit) => 1)).card = (Fintype.card V).choose 2 := by
  have t : tied (fun (_ : V) (_ : Unit) => 1) = univ := by
    apply eq_univ_of_forall
    intro e
    refine mem_filter.mpr ⟨mem_univ _,fun _ => ?_⟩
    simp only [dot,flip,one_mul,←sum_filter]
    have pe : univ.filter (fun v => v ∈ e.val) = e.val := by ext; simp
    rw [pe,sum_const,e.property,two_smul,twice]
  rw [t,card_univ,Fintype.card_finset_len]

end Knowing.Unnamed
