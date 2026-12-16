import Knowing.Polar
import Knowing.GridCut

/-! # Recovering a whole rectangle from four messages per index -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

variable {V F G : Type} [Fintype V] [DecidableEq V] [Field F] [Fintype G] [DecidableEq G]

/-- An arbitrary common message, used by all sites for this sample.
The group at an output gets its own bits on both sides. -/
def SharedRead (P : Family V F) (t : F) (u v : V → G) (site : V × V → G) (r : ℕ) :=
  ∃ (msg : Finset V → Finset V → Fin (2^r))
    (read : V × V → Fin (2^r) → Finset V → Finset V → F),
    ∀ x y e, (P x y e).eval t =
      read e (msg x y) (x ∩ fiber u (site e)) (y ∩ fiber v (site e))

private abbrev Reports (V : Type) (r : ℕ) :=
  V → Fin (2^r) × Fin (2^r) × Fin (2^r) × Fin (2^r)

private theorem bits (r : ℕ) : Fintype.card (Reports V r) ≤ 2^(4*Fintype.card V*r) := by
  simp only [Reports,Fintype.card_fun,Fintype.card_prod,Fintype.card_fin,← pow_add,← pow_mul]
  exact le_of_eq (by ring)

private theorem packet {P : Family V F} (nz : (pairs P).det ≠ 0)
    {u v : V → G} {site : V × V → G} {r : ℕ} {t : F}
    (bil : BilinearAt P t) (loc : SharedRead P t u v site r) (H : Finset G) :
    (inGroups u H).card * (inGroups v Hᶜ).card ≤
      4*Fintype.card V*r + rootMultiplicity t (pairs P).det := by
  obtain ⟨msg,read,out⟩ := loc
  let send (s : Finset (V × V)) : Reports V r := fun i =>
    (msg {i} (rowSet s i), msg ∅ (rowSet s i), msg (colSet s i) {i}, msg (colSet s i) ∅)
  let U := inGroups u H ×ˢ inGroups v Hᶜ
  rw [← card_product]
  refine rowCode _ nz t U send (bits r) ?_
  intro x hx y hy same e
  by_cases own : site e ∈ H
  · have empty (s) (hs : s ⊆ U) (i) : rowSet s i ∩ fiber v (site e) = ∅ := by
      apply eq_empty_of_forall_notMem
      intro j hj
      obtain ⟨a,b⟩ := mem_inter.mp hj
      have d := (mem_filter.mp (mem_product.mp (hs (mem_filter.mp a).2)).2).2
      exact mem_compl.mp d ((mem_filter.mp b).2.symm ▸ own)
    rw [byRow bil,byRow bil]
    apply sum_congr rfl
    intro i _
    have a : msg {i} (rowSet x i) = msg {i} (rowSet y i) := congrArg Prod.fst (congrFun same i)
    have b : msg ∅ (rowSet x i) = msg ∅ (rowSet y i) :=
      congrArg (fun z => z.2.1) (congrFun same i)
    simp only [mixed,out,empty x hx,empty y hy,a,b]
  · have empty (s) (hs : s ⊆ U) (j) : colSet s j ∩ fiber u (site e) = ∅ := by
      apply eq_empty_of_forall_notMem
      intro i hi
      obtain ⟨a,b⟩ := mem_inter.mp hi
      have d := (mem_filter.mp (mem_product.mp (hs (mem_filter.mp a).2)).1).2
      exact own ((mem_filter.mp b).2 ▸ d)
    rw [byCol bil,byCol bil]
    apply sum_congr rfl
    intro j _
    have a : msg (colSet x j) {j} = msg (colSet y j) {j} :=
      congrArg (fun z => z.2.2.1) (congrFun same j)
    have b : msg (colSet x j) ∅ = msg (colSet y j) ∅ :=
      congrArg (fun z => z.2.2.2) (congrFun same j)
    simp only [mixed,out,empty x hx,empty y hy,a,b]

/-- If the mixed difference is bilinear then either the message is long
on average or the interpolation degree is a substantial fraction of the
number of points. -/
theorem quadratic (P : Family V F) (anchor : StartsOr P) {R : ℕ}
    (d : ∀ x y e, (P x y e).natDegree ≤ R)
    (T : Finset F) (u v : F → V → G) (site : F → V × V → G) (r : F → ℕ)
    (cap : ∀ t ∈ T, ∀ g, 2*(fiber (u t) g).card ≤ Fintype.card V)
    (bil : ∀ t ∈ T, BilinearAt P t)
    (loc : ∀ t ∈ T, SharedRead P t (u t) (v t) (site t) (r t)) :
    T.card * Fintype.card V ≤ 32*(∑ t ∈ T, r t) + 8*Fintype.card V*R := by
  have step (t) (ht : t ∈ T) : Fintype.card V^2 ≤
      8*(4*Fintype.card V*r t + rootMultiplicity t (pairs P).det) := by
    obtain ⟨H,cross⟩ := across (u t) (v t) (cap t ht)
    exact cross.trans (Nat.mul_le_mul_left 8 (packet (pairStart anchor) (bil t ht) (loc t ht) H))
  have b := sum_le_sum step
  rw [sum_const,smul_eq_mul,← mul_sum,sum_add_distrib,← mul_sum] at b
  have cost := (totalOrder (pairs P).det T).trans (pairDegree d)
  by_cases p : Fintype.card V = 0
  · simp [p]
  apply Nat.le_of_mul_le_mul_left _ (Nat.pos_of_ne_zero p)
  linarith

end Knowing.Deform
