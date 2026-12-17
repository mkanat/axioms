import Knowing.OrdinaryCap
import Knowing.BankCoherence

/-! # The two deterministic tests give the budget required by the guards -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X T : Type} [Fintype X] {r s u : ℕ}
    {a : Rooms X T} {E : X → X → Prop} {U : T → T → Prop} {W : Finset X}

structure Screen (a : Rooms X T) (E : X → X → Prop) (s u : ℕ) : Prop where
  ordinary : quadratic E (zone a univ none) s
  width : ∀ b, (zone a univ (some b)).card ≤ u*s
  rows : ∀ b, ∀ x y, a.role x ≠ some b → a.role y ≠ some b → x ≠ y →
    8*dotOn (sign E) (zone a univ (some b)) x y ≤ s

theorem whole (a : Rooms X T) (W : Finset X) (b : Option Bool) :
    zone a W b ⊆ zone a univ b :=
  fun _ hx => mem_filter.mpr ⟨mem_univ _,(mem_filter.mp hx).2⟩

omit [Fintype X] in
theorem sign_diag (E : X → X → Prop) (C : Finset X) (x : X) :
    dotOn (sign E) C x x = C.card := by
  have each (y) : sign E x y * sign E x y = 1 := by
    by_cases h : E x y <;> simp [sign,h]
  simp [dotOn,each]

theorem dominated (test : Screen a E s u) (pos : 0 < s)
    (cl : compatible E W) (b : Bool) (big : s ≤ 4*(zone a W (some b)).card) :
    (outside a W b).card ≤ 8*u := by
  refine few_rows (M:=sign E) pos (test.width b) big (whole _ _ _) ?_
    (fun _ _ => sign_diag _ _ _) ?_
  · intro x hx j hj
    obtain ⟨xw,xb⟩ := mem_filter.mp hx
    obtain ⟨jw,jb⟩ := mem_filter.mp hj
    have ne : x ≠ j := fun eq => xb (eq.symm ▸ jb)
    simp [sign,cl _ xw _ jw ne]
  exact fun _ hx _ hy ne => test.rows b _ _ (mem_filter.mp hx).2 (mem_filter.mp hy).2 ne

theorem screened_cap (law : Local a E U) (cap : Capped U r)
    (test : Screen a E s u) (pos : 0 < s) (room : 11*s+4 ≤ 4*r) :
    Capped E (r+2*(4*u)) := by
  intro W cl
  have good (b) (big : s ≤ 4*(zone a W (some b)).card) : W.card ≤ r+2*(4*u) := by
    have := bank_cap law cap cl b
    have := dominated test pos cl b big
    have := split_at a W b
    omega
  by_cases left : s ≤ 4*(zone a W (some false)).card
  · exact good false left
  by_cases right : s ≤ 4*(zone a W (some true)).card
  · exact good true right
  have ord : compatible E (zone a W none) :=
    fun _ hx _ hy ne => cl _ (mem_filter.mp hx).1 _ (mem_filter.mp hy).1 ne
  have := ordinary_cap test.ordinary (whole _ _ _) ord
  have := split_total a W
  omega

end Knowing.CircuitBanks
