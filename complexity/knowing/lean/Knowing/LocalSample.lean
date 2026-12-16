import Knowing.ClearSlice

/-! # Sampling paired pins to separate false answers from correct ones -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {I : Type} [Fintype I] {L m d : ℕ}

def pinBoth (p : Pins I) (e : (I → Bool) × (I → Bool)) :=
  fitsPins p e.1 ∧ fitsPins p e.2

def aligned (c : I × Bool) (x : I → Bool) := x c.1 = c.2

def paired (c : I × Bool) (e : (I → Bool) × (I → Bool)) :=
  aligned c e.1 ∧ aligned c e.2

theorem count_one (G : Finset (I → Bool)) :
    ∑ c, (G.filter (aligned c)).card = Fintype.card I * G.card := by
  simp only [card_filter]
  rw [sum_comm]
  have h (x : I → Bool) :
      ∑ c, (if aligned c x then 1 else 0 : ℕ) = Fintype.card I := by
    rw [Fintype.sum_prod_type]
    have one (i : I) : ∑ b, (if aligned (i,b) x then 1 else 0 : ℕ) = 1 := by
      cases k : x i <;> simp [aligned,k]
    simp only [one,sum_const,card_univ,smul_eq_mul,mul_one]
  simp [h,Nat.mul_comm]

theorem count_two (F : Finset ((I → Bool) × (I → Bool)))
    (apart : ∀ e ∈ F, d ≤ mismatch e.1 e.2) :
    ∑ c, (F.filter (paired c)).card ≤ (Fintype.card I - d) * F.card := by
  simp only [card_filter]
  rw [sum_comm]
  have each (e) (he : e ∈ F) :
      ∑ c, (if paired c e then 1 else 0 : ℕ) ≤ Fintype.card I - d := by
    have far := apart e he
    unfold mismatch at far
    rw [Fintype.sum_prod_type]
    have h (i : I) :
        ∑ b, (if paired (i,b) e then 1 else 0 : ℕ) =
          if e.1 i = e.2 i then 1 else 0 := by
      cases h₁ : e.1 i <;> cases h₂ : e.2 i <;> simp [paired,aligned,h₁,h₂]
    simp only [h,← card_filter]
    have both := card_filter_add_card_filter_not (s:=(univ : Finset I)) (fun i => e.1 i = e.2 i)
    rw [card_univ] at both
    have hh : d ≤ (univ.filter fun i => ¬ e.1 i = e.2 i).card := far
    omega
  simpa [Nat.mul_comm] using sum_le_sum each

theorem one_setting {A : Type} [Fintype A] [Nonempty A] (f g : A → ℕ)
    (h : ∑ x, f x ≤ ∑ x, g x) : ∃ x, f x ≤ g x := by
  by_contra! hh
  exact h.not_gt (sum_lt_sum_of_nonempty univ_nonempty fun i _ => hh i)

/-- The numerical condition for some local restrictions to leave a
partial matching with at least L edges. Only the code length and
the *minimum* separation of wrong pairs enter into the estimate. -/
def savings (r d m L g f : ℕ) :=
  (2*r)^m*L + (r*L+2)*(r-d)^m*f ≤ r^m*g

theorem sample_pins [Nonempty I] (G : Finset (I → Bool))
    (F : Finset ((I → Bool) × (I → Bool)))
    (apart : ∀ e ∈ F, d ≤ mismatch e.1 e.2)
    (enough : savings (Fintype.card I) d m L G.card F.card) :
    ∃ p q : Pins I,
      L ≤ (G.filter fun x => fitsPins p x ∧ fitsPins q x).card ∧
        ∀ e ∈ F, ¬(fitsPins p e.1 ∧ fitsPins q e.2) := by
  let r := Fintype.card I
  induction m generalizing G F with
  | zero =>
    simp only [savings,pow_zero,one_mul,mul_one] at enough
    have k : L ≤ G.card := by omega
    have t : (Fintype.card I*L+2)*(F.image Prod.fst).card ≤ G.card :=
      (Nat.mul_le_mul_left _ card_image_le).trans (by omega)
    obtain ⟨p,hp,clean⟩ := clear_slice G (F.image Prod.fst) k t
    exact ⟨p,p,hp.trans (card_le_card fun x hx =>
      mem_filter.mpr ⟨(mem_filter.mp hx).1,(mem_filter.mp hx).2,(mem_filter.mp hx).2⟩),
      fun e he j => clean _ (mem_image_of_mem _ he) j.1⟩
  | succ m ih =>
    let a c := (G.filter (aligned c)).card
    let b c := (F.filter (paired c)).card
    have pick : ∃ c, savings r d m L (a c) (b c) := by
      apply one_setting (fun c => (2*r)^m*L + (r*L+2)*(r-d)^m*b c) (fun c => r^m*a c)
      rw [sum_add_distrib,sum_const,card_univ,Fintype.card_prod,Fintype.card_bool,smul_eq_mul,
        ← mul_sum,← mul_sum,show ∑ c, a c = r*G.card from count_one G]
      change savings r d (m+1) L G.card F.card at enough
      unfold savings at enough
      refine le_trans (Nat.add_le_add_left
        (Nat.mul_le_mul_left _ (show ∑ c, b c ≤ (r-d)*F.card from count_two F apart)) _) ?_
      rw [pow_succ,pow_succ,pow_succ] at enough
      unfold r at *
      linarith
    obtain ⟨c,pick⟩ := pick
    obtain ⟨p,q,hp,clean⟩ := ih (G.filter (aligned c)) (F.filter (paired c))
      (fun e he => apart _ (mem_filter.mp he).1) pick
    let add (u : Pins I) : Pins I := fun i t => u i t ∧ (i = c.1 → t = c.2)
    have join (u : Pins I) (x) (hx : fitsPins u x) (hx' : aligned c x) :
        fitsPins (add u) x := fun i => ⟨hx i,fun eq => by subst i; exact hx'⟩
    refine ⟨add p,add q,hp.trans (card_le_card ?_),?_⟩
    · intro x hx
      obtain ⟨hx,hy,hz⟩ := mem_filter.mp hx
      obtain ⟨hx,hc⟩ := mem_filter.mp hx
      exact mem_filter.mpr ⟨hx,join p x hy hc,join q x hz hc⟩
    · intro e he k
      exact clean _ (mem_filter.mpr ⟨he,(k.1 c.1).2 rfl,(k.2 c.1).2 rfl⟩)
        ⟨fun i => (k.1 i).1,fun i => (k.2 i).1⟩

end Knowing.Routing
