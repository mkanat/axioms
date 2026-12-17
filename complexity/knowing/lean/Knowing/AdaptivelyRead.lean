import Knowing.RareOverlap

/-! # Counting transcripts of distinct oracle calls, even at adaptively chosen positions -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X I A Y : Type} [Fintype X] [Fintype I] [Fintype A] [Nonempty A] [Fintype Y]

omit [Nonempty A] in
theorem point (p : A) : chance (fun x : A => x = p) = 1 / (Fintype.card A : ℝ) := by
  have eq : (univ.filter fun x : A => x = p) = {p} := by ext; simp
  rw [chance,Advice.count_card,eq,card_singleton,Nat.cast_one]

/-- The addresses must be reconstructible from the transcript. We need
only this consequence of their being chosen in order. -/
theorem transcript_bound [DecidableEq X] [DecidableEq Y]
    (read : (X → A) → (Y → A)) (ask : (Y → A) → Y → X)
    (fresh : ∀ u, Function.Injective (ask u))
    (trace : ∀ a i, a (ask (read a) i) = read a i)
    (P : (Y → A) → Prop) :
    chance (fun a => P (read a)) ≤ chance P := by
  let E := univ.filter P
  let Q (u : Y → A) (a : X → A) := read a = u
  have sub (a) (p : P (read a)) : ∃ u ∈ E, Q u a :=
    ⟨read a,mem_filter.mpr ⟨mem_univ _,p⟩,rfl⟩
  have one (u : Y → A) (_ : u ∈ E) :
      chance (Q u) ≤ (1 / (Fintype.card A:ℝ))^Fintype.card Y := by
    by_cases seen : ∃ a, read a = u
    · obtain ⟨b,eb⟩ := seen
      let D := univ.image (ask u)
      have data {a : X → A} (h : read a = u) (i) : a (ask u i) = u i := by rw [← h,trace a i]
      have cap (a) (h : Q u a) : ∀ x ∈ D, a x = b x := by
        intro x hx
        obtain ⟨i,_,rfl⟩ := mem_image.mp hx
        exact (data h i).trans (data eb i).symm
      apply (chance_mono cap).trans
      have size : D.card = Fintype.card Y := by
        rw [show D = univ.image (ask u) from rfl,card_image_of_injective _ (fresh u),card_univ]
      rw [chance_on D (fun x z => z = b x)]
      simp only [point,prod_const,size,le_refl]
    · push Not at seen
      simp [Q,chance,Advice.count,seen]
  apply (chance_mono sub).trans
  apply (chance_bound E Q one).trans
  rw [chance,Advice.count_card,Fintype.card_fun,Nat.cast_pow,div_pow,one_pow,mul_one_div]

theorem adaptive (read : (X × I → A) → (Y × I → A)) (ask : (Y × I → A) → Y → X)
    (fresh : ∀ u, Function.Injective (ask u))
    (trace : ∀ f y i, f (ask (read f) y,i) = read f (y,i))
    {a l e h d t L : ℕ} (eq : a+l = Fintype.card I)
    (budget : Fintype.card I + e + h ≤ a + a)
    (pos : 0 < h) (many : 1 ≤ t)
    (cost : (L:ℝ) * (2^Fintype.card I * rate d ^ e + miss d ^ (t*h)) < 1) :
    chance (fun f => ∃ b, refutes (blocks (read f)) b L) ≤
      sum_risk (Fintype.card Y) (Fintype.card A) (Fintype.card I) t l := by
  let index (u : Y × I → A) (p : Y × I) := (ask u p.1,p.2)
  have inj (u) : Function.Injective (index u) := fun _ _ e =>
    Prod.ext (fresh u (congrArg (Prod.fst : X × I → X) e)) (congrArg (Prod.snd : X × I → I) e)
  apply le_trans _ (unlikely (X:=Y) (I:=I) (A:=A) eq budget pos many cost)
  exact transcript_bound read index inj (fun f p => trace f p.1 p.2)
    (fun u => ∃ b, refutes (blocks u) b L)

end Knowing.RowSearch
