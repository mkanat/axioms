import Knowing.IndependentTests

/-! # Training and testing by swapping paired observations -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

variable {I J U : Type} [Fintype J] {q d : ℕ}

abbrev Twin (J I : Type) := (J → I) × (J → I)

def exchange (m : J → Bool) (y : Twin J I) : Twin J I :=
  (fun j => if m j then y.2 j else y.1 j,
   fun j => if m j then y.1 j else y.2 j)

private def flip (m : J → Bool) (I : Type) : Equiv.Perm (Twin J I) :=
  let h : Function.Involutive (exchange (I:=I) m) := by
    intro y
    ext j <;> simp only [exchange] <;> split <;> rfl
  ⟨exchange m,exchange m,h,h⟩

def Separated (q : ℕ) (fit : I → Prop) (y : Twin J I) :=
  (∀ j, fit (y.1 j)) ∧ q ≤ count (fun j => ¬fit (y.2 j))

/-- A single consistent coloring surviving a swap fixes at least
one mask bit for every disagreement on the second sample. -/
theorem one_word [DecidableEq J] (fit : I → Prop) (y : Twin J I) :
    2^q * count (fun m : J → Bool => Separated q fit (exchange m y)) ≤
      Fintype.card (J → Bool) := by
  by_cases existsGood : ∃ m, Separated q fit (exchange m y)
  · obtain ⟨m,_,size⟩ := existsGood
    let D := univ.filter fun j => ¬fit ((exchange m y).2 j)
    have large : q ≤ D.card := by rwa [count_card] at size
    have sub : count (fun b : J → Bool => Separated q fit (exchange b y)) ≤
        count (fun b : J → Bool => ∀ j, j ∈ D → b j = m j) := by
      refine count_mono fun b hb j hj => ?_
      have fail := (mem_filter.mp hj).2
      have ok := hb.1 j
      by_contra ne
      cases ab : b j <;> cases am : m j <;>
        simp [exchange,ab,am] at ne fail ok <;> contradiction
    have each (j : J) : count (fun v : Bool => j ∈ D → v = m j) =
        if j ∈ D then 1 else 2 := by
      by_cases hj : j ∈ D <;> cases h : m j <;> simp [count,hj]
    refine (Nat.mul_le_mul (Nat.pow_le_pow_right (by decide : 0 < 2) large) sub).trans ?_
    rw [count_pi (fun j v => j ∈ D → v = m j),Fintype.card_fun,Fintype.card_bool]
    simp_rw [each]
    have eq : (univ.filter fun j => j ∉ D) = Dᶜ := by ext; simp
    simp [prod_ite,eq,← pow_add]
  have zero : count (fun m => Separated q fit (exchange m y)) = 0 := by
    simp [count,not_exists.mp existsGood]
  simp [zero]

variable [Fintype I] [DecidableEq J]

/-- Certificates explaining the split may use extra positions chosen
after both samples. Only their restrictions to the union are counted. -/
theorem two_samples (event : Twin J I → Prop) (fit : U → I → Prop)
    (book : Twin J I → Finset U) (size : ∀ y, (book y).card ≤ d)
    (explain : ∀ y m, event (exchange m y) →
      ∃ u ∈ book y, Separated q (fit u) (exchange m y)) :
    2^q * count event ≤ d * Fintype.card (Twin J I) := by
  let M := J → Bool
  have each (y : Twin J I) : 2^q * count (fun m => event (exchange m y)) ≤
      d * Fintype.card M := by
    refine (Nat.mul_le_mul_left _ ((count_mono (explain y)).trans
      (count_sum _ (fun u m => Separated q (fit u) (exchange m y))))).trans ?_
    rw [mul_sum]
    refine (sum_le_sum (fun u _ => one_word (q:=q) (fit u) y)).trans ?_
    rw [sum_const,smul_eq_mul]
    exact Nat.mul_le_mul_right _ (size y)
  have same (m : M) : count (fun y => event (exchange m y)) = count event :=
    Fintype.sum_equiv (flip m I) _ _ (fun _ => rfl)
  have total := sum_le_sum (s:=univ) fun y _ => each y
  rw [← mul_sum,count_swap,sum_const,card_univ,smul_eq_mul] at total
  simp_rw [same] at total
  rw [sum_const,card_univ,smul_eq_mul] at total
  apply Nat.le_of_mul_le_mul_left _ (Fintype.card_pos (α:=M))
  exact (le_of_eq (mul_left_comm ..)).trans (total.trans_eq (by ring))


/-- The explanations can be chosen after the second list is known.
The proposed panel must be chosen using only the first. -/
theorem generalize [Nonempty I] {a K : ℕ} {H : Type}
    (loss : H → I → Prop) (fit : U → I → Prop)
    (book : Twin (Fin a) I → Finset U) (size : ∀ y, (book y).card ≤ d)
    (select : ∀ x : Fin a → I, ∃ u, ∀ z : Fin a → I,
      a ≤ 8*K * count (fun j => loss u (z j)) →
      ∃ w ∈ book (x,z), Separated q (fit w) (x,z))
    (fixed : ∀ y m, book (exchange m y) = book y)
    (pos : 0 < a) (room : 8*K*d < 2^q) :
    ∃ u, 4*K*count (loss u) ≤ Fintype.card I := by
  let E (y : Twin (Fin a) I) := ∃ w ∈ book y, Separated q (fit w) y
  have upper := two_samples E fit book size (q:=q) (fun y m h => by
    simpa only [E,fixed] using h)
  by_contra! fail
  have lower (x : Fin a → I) : Fintype.card (Fin a → I) ≤
      8*K*count fun z => E (x,z) := by
    obtain ⟨u,h⟩ := select x
    have more : 2*Fintype.card I ≤ 8*K*count (loss u) := by
      rw [show 8*K = 2*(4*K) by ring, mul_assoc]
      exact Nat.mul_le_mul_left _ (fail u).le
    exact (repeated (loss u) pos more).trans (Nat.mul_le_mul_left _ (count_mono h))
  have t : Fintype.card (Twin (Fin a) I) ≤ 8*K*count E := by
    have b := sum_le_sum (s:=univ) fun x _ => lower x
    rw [sum_const,card_univ,smul_eq_mul,← mul_sum] at b
    rw [count_prod,Fintype.card_prod]
    exact b
  have u := (Nat.mul_le_mul_left (2^q) t).trans
    ((le_of_eq (mul_left_comm ..)).trans (Nat.mul_le_mul_left (8*K) upper))
  rw [← mul_assoc (8*K) d] at u
  exact (Nat.mul_lt_mul_of_pos_right room Fintype.card_pos).not_ge u

end Knowing.Advice
