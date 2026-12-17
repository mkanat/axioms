import Knowing.HashLayer

/-! # A family of sparse rows with large distance at every support size -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast

def bins (g j : ℕ) := 16*g*g^j
def width (d : ℕ) := (d+1)*(12*d)
def toll (g d : ℕ) := 32*g^2*width d

abbrev Family (g d : ℕ) := ∀ j : Fin (d+1), Maps (g^d) (bins g j.val) d

abbrev Ticket (g d : ℕ) :=
  Σ j : Fin (d+1), Fin (12*d) × Fin (bins g j.val) × Fin (g^(d-j.val))

variable {g d : ℕ}

def key (j i a : ℕ) := put (j,i,a)
def draw (u : Ticket g d) := key u.1.val u.2.1.val u.2.2.1.val

def board (f : Family g d) : Board (g^d) :=
  fun a => univ.image fun p : Fin (d+1) × Fin (12*d) =>
    key p.1.val p.2.val (f p.1 p.2 a).val

theorem ticket_count (g d : ℕ) :
    Fintype.card (Ticket g d) = width d * bins g d := by
  have eq (j : Fin (d+1)) : bins g j.val * g^(d-j.val) = bins g d := by
    rw [bins,mul_assoc,← pow_add,Nat.add_sub_of_le (by omega)]
    rfl
  simp only [Ticket,Fintype.card_sigma,Fintype.card_prod,Fintype.card_fin,eq,
    sum_const,card_univ,smul_eq_mul,width,mul_assoc]

theorem width_bound (f : Family g d) (a) : (board f a).card ≤ width d :=
  card_image_le.trans (by simp [width])

theorem read_key (f : Family g d) (j : Fin (d+1)) (i : Fin (12*d))
    (u : Fin (bins g j.val)) :
    entry (board f) (key j.val i.val u.val) = fun a => decide (u = f j i a) := by
  funext a
  apply Bool.eq_iff_iff.mpr
  simp only [entry,board,decide_eq_true_eq,mem_image,mem_univ,true_and]
  constructor
  · rintro ⟨⟨l,r⟩,e⟩
    obtain ⟨hl,hr,hu⟩ := (show l = j ∧ r = i ∧ (f l r a).val = u.val by
      simpa [key,Code.inj.eq_iff,Fin.val_inj] using e)
    subst l r
    exact Fin.ext hu.symm
  rintro rfl
  exact ⟨(j,i),rfl⟩

theorem tickets_hit (f : Family g d) (s : Bits (g^d)) (j : Fin (d+1)) (i : Fin (12*d)) :
    (oddBins (f j i) s).card * g^(d-j.val) ≤
      Advice.count (fun x : Ticket g d => parity s (entry (board f) (draw x)) = true) := by
  let P := fun x : Ticket g d => parity s (entry (board f) (draw x)) = true
  let U := (oddBins (f j i) s) ×ˢ (univ : Finset (Fin (g^(d-j.val))))
  let pack := fun y : Fin (bins g j.val) × Fin (g^(d-j.val)) => (⟨j,i,y⟩ : Ticket g d)
  have inj : Function.Injective pack := by
    intro x y e
    simpa [pack] using e
  have sub : U.image pack ⊆ univ.filter P := by
    intro x hx
    obtain ⟨⟨a,v⟩,h,rfl⟩ := mem_image.mp hx
    refine mem_filter.mpr ⟨mem_univ _,?_⟩
    change parity s (entry (board f) (key _ _ a.val)) = true
    rw [read_key f j i a]
    exact (mem_filter.mp (mem_product.mp h).1).2
  rw [Advice.count_card]
  simpa only [U,card_image_of_injective _ inj,card_product,card_univ,Fintype.card_fin]
    using card_le_card sub

theorem at_scale {s : ℕ} (base : 2 ≤ g) (pos : 0 < s) (size : s ≤ g^d) :
    ∃ j : Fin (d+1), s ≤ g^j.val ∧ g^j.val ≤ g*s := by
  refine ⟨⟨Nat.clog g s,Nat.lt_succ_of_le (Nat.clog_le_of_le_pow size)⟩,
    Nat.le_pow_clog base s,?_⟩
  change g^Nat.clog g s ≤ g*s
  cases eq : Nat.clog g s with
  | zero => rw [pow_zero]; exact Nat.mul_pos (by omega) pos
  | succ j =>
    have prev := (Nat.lt_clog_iff_pow_lt base).mp (by rw [eq]; exact Nat.lt_succ_self j)
    rw [pow_succ']
    exact Nat.mul_le_mul_left _ prev.le


def Separated {m : ℕ} {J : Type} [Fintype J] (v : Board m) (a : J → Word) (K : ℕ) :=
  ∀ s : Bits m, s.Nonempty →
    Fintype.card J ≤ K * Advice.count (fun x => parity s (entry v (a x)) = true)

theorem layered_distance (base : 2 ≤ g) (pos : 0 < d) :
    ∃ v : Board (g^d), (∀ i, (v i).card ≤ width d) ∧
      Separated v (draw (g:=g) (d:=d)) (toll g d) := by
  have room : 2 ≤ g^d := base.trans (Nat.le_self_pow pos.ne' _)
  have each (j : Fin (d+1)) := layer (B:=bins g j.val) (by unfold bins; positivity)
    (g:=g) (by omega) (a:=g^j.val) le_rfl (d:=d) le_rfl room
  choose f ok using each
  refine ⟨board f,width_bound f,fun s ne => ?_⟩
  have size : s.card ≤ g^d := by simpa using card_le_univ s
  obtain ⟨j,lo,hi⟩ := at_scale base (card_pos.mpr ne) size
  obtain ⟨i,high⟩ := ok j s ne lo
  have enough : bins g j.val ≤ 32*g^2 * (oddBins (f j i) s).card := by
    calc
      _ ≤ 16*g*(g*(2*(oddBins (f j i) s).card)) :=
        Nat.mul_le_mul_left _ (hi.trans (Nat.mul_le_mul_left _ high))
      _ = _ := by ring
  rw [ticket_count,toll]
  have equiv : bins g d = bins g j.val * g^(d-j.val) := by
    unfold bins
    rw [mul_assoc (16*g),← pow_add,Nat.add_sub_of_le (by omega)]
  rw [equiv]
  refine (Nat.mul_le_mul_left (width d) (Nat.mul_le_mul_right _ enough)).trans ?_
  exact (le_of_eq (by ring :
    width d * (32*g^2*(oddBins (f j i) s).card*g^(d-j.val)) =
    32*g^2*width d * ((oddBins (f j i) s).card*g^(d-j.val)))).trans
      (Nat.mul_le_mul_left _ (tickets_hit f s j i))

end Knowing.SparseParity
