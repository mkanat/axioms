import Knowing.PairCount

/-! # Selecting one set of masks and two sets of local pins -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {I J N X : Type} [Fintype I] [Nonempty I] [Fintype J] [Nonempty J]
    [Fintype N] [Nonempty N] [Fintype X]
    {σ : Equiv.Perm N} {ρ : Equiv.Perm I} {a : J → Equiv.Perm N}
    {V : Test N} {u d m L : ℕ} {γ : ℝ}
    {C : Finset (I → Bool)} {E : (I → Bool) → N → Bool}

/-- Uniform meaning of the exterior right word across all the proofs.
On the fixed wiring only the two selectors per position and the
coordinate masks depend on the setting. -/
def pinned (C : Finset (I → Bool)) (V : Test I) (ρ : Equiv.Perm I) (p q : Pins I) : Test I :=
  fun x y => x ∈ C ∧ y ∈ C ∧ fitsPins p x ∧ fitsPins q (move ρ.symm y) ∧
    V x (move ρ.symm y)

theorem trim_relation (U : Test I) (stable : Preserves C ρ)
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (enough : savings (Fintype.card I) d m L (good C U).card (errors C U).card) :
    ∃ p q A, L ≤ A.card ∧ PartialMatch (pinned C U ρ p q) ρ A := by
  have far (e) (he : e ∈ errors C U) : d ≤ mismatch e.1 e.2 := by
    obtain ⟨h,k⟩ := mem_errors.mp he
    exact apart _ h.1 _ h.2 k.1
  obtain ⟨p,q,many,clean⟩ := sample_pins (good C U) (errors C U) far enough
  refine ⟨p,q,_,many,?_⟩
  intro x y
  constructor
  · rintro ⟨hx,hy,hp,hq,ok⟩
    have b : move ρ (move ρ.symm y) = y := by simpa using undo ρ.symm y
    have eq : x = move ρ.symm y := by
      by_contra! ne
      exact clean (x,move ρ.symm y) (mem_errors.mpr
        ⟨⟨hx,(stable _).mp (by rwa [b])⟩,ne,ok⟩) ⟨hp,hq⟩
    rw [← eq] at hq ok
    exact ⟨mem_filter.mpr ⟨mem_filter.mpr ⟨hx,ok⟩,hp,hq⟩,by rw [eq,b]⟩
  · rintro ⟨hv,rfl⟩
    obtain ⟨hx,hp,hq⟩ := mem_filter.mp hv
    obtain ⟨hx,hy⟩ := mem_filter.mp hx
    unfold pinned
    rw [undo]
    exact ⟨hx,(stable _).mpr hx,hp,hq,hy⟩

/-- A sufficient condition using the total number of distinct pairs
per setting. The number of masks is B^K. Z is the number of codewords,
P the number of inputs with a good answer and H the pair bound. -/
def sparse_room (r d m L B K Z P H : ℕ) :=
  2 * (B^K * ((2*r)^m*L) + (r*L+2)*(r-d)^m*(Z*H^K)) ≤ r^m*(Z*P^K)

theorem sparse_after [DecidableEq J] {x y : X → N → Bool} {H : ℕ} (compat : Compatible σ a)
    (inj : Function.Injective x) (ok : ∀ t, V (x t) (y t))
    (close : ∀ t, rate (move σ (x t)) (y t) ≤ γ)
    (few : (pairs V).card ≤ H)
    (bal : Fintype.card (J → X) ≤ 2 * (univ.filter (Balanced σ x y a u)).card)
    (sep : UniquelySpaced C E γ u) (stable : Preserves C ρ)
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (enough : sparse_room (Fintype.card I) d m L (2^Fintype.card N) (Fintype.card J)
      C.card (Fintype.card X) H) :
    ∃ b p q A, L ≤ A.card ∧
      PartialMatch (pinned C (embedded (capped V σ a b γ u) σ E) ρ p q) ρ A := by
  let U b := embedded (capped V σ a b γ u) σ E
  let r := Fintype.card I
  have lower : C.card*Fintype.card X^Fintype.card J ≤ 2 * ∑ b, (good C (U b)).card := by
    simpa only [Fintype.card_fun] using count_correct C E compat inj ok close bal
  have upper : ∑ b, (errors C (U b)).card ≤ C.card*H^Fintype.card J :=
    (count_incorrect V σ a sep).trans (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left few _))
  have combined : ∃ b, savings r d m L (good C (U b)).card (errors C (U b)).card := by
    apply one_setting (fun b => (2*r)^m*L+(r*L+2)*(r-d)^m*(errors C (U b)).card)
      (fun b => r^m*(good C (U b)).card)
    rw [sum_add_distrib,sum_const,card_univ,smul_eq_mul,← mul_sum,← mul_sum,
      Fintype.card_fun,Fintype.card_fun,Fintype.card_bool]
    apply Nat.le_of_mul_le_mul_left _ (show 0 < 2 by decide)
    calc
      _ ≤ _ := Nat.mul_le_mul_left _ (Nat.add_le_add_left (Nat.mul_le_mul_left _ upper) _)
      _ ≤ _ := enough
      _ ≤ _ := (Nat.mul_le_mul_left (r^m) lower).trans_eq (by ring)
  obtain ⟨b,saved⟩ := combined
  exact ⟨b,trim_relation _ stable apart saved⟩

end Knowing.Routing
