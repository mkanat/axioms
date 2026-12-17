import Knowing.PackingPaths

/-! # The board reads exactly the required table entry -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Fast Blocks Computability Batch

variable {n d : ℕ} {q : Questions d} {x : Bits d}

theorem sat_iff (le : ∀ a, (q a).length ≤ n) :
    (formula (board n q x)).IsSatisfiable ↔
      ∃ c : Choice d, (∀ g, FormulaSAT.sat (q (g,c g)) = true) ∧ allowed x c := by
  rw [formula_iff]
  constructor
  · rintro ⟨w,ok⟩
    obtain ⟨path,active,clear,cert⟩ := (runs_iff _ _ _).mp ok
    choose c hc using path.some
    have used (i : Data d) (hi : i ∈ picks c) : (w ∘ data n) i = true := by
      obtain ⟨g,_,rfl⟩ := mem_image.mp hi
      rcases active g (c (g,false)) (c (g,true)) with h | h | h
      · exact False.elim (Bool.noConfusion ((hc _).symm.trans h))
      · exact False.elim (Bool.noConfusion ((hc _).symm.trans h))
      exact h
    refine ⟨c,fun g => ?_,fun p hp ha hb ht => ?_⟩
    · have h := cert (g,c g)
      rw [hc g] at h
      exact h.yes
    rcases clear p hp with h | h | h
    · exact Bool.noConfusion ((used _ ha).symm.trans h)
    · exact Bool.noConfusion ((used _ hb).symm.trans h)
    exact Bool.noConfusion ((used _ ht).symm.trans h)
  rintro ⟨c,yes,clear⟩
  have supply (a : Addr d) : ∃ v : Values n, certified (exactBits c a) v (q a) := by
    apply supply_values (le a)
    rcases a with ⟨g,i⟩
    intro h
    have e : c g = i := of_decide_eq_true h
    exact e ▸ yes g
  choose v hv using supply
  let y := fun i => decide (i ∈ picks c)
  let w : Wire d n → Bool := Sum.elim y (Sum.elim (beforeDigit c)
    (Sum.elim (exactBits c) (Function.uncurry v)))
  refine ⟨w,(runs_iff _ _ _).mpr ?_⟩
  change runs q x y (beforeDigit c) (exactBits c) v
  refine ⟨transition_ok c,?_,?_,hv⟩
  · intro g i j
    by_cases a : c (g,false) = i
    · by_cases b : c (g,true) = j
      · subst i j
        exact Or.inr (Or.inr (decide_eq_true (mem_image.mpr ⟨g,mem_univ _,rfl⟩)))
      exact Or.inr (Or.inl (by simp [exactBits,b]))
    exact Or.inl (by simp [exactBits,a])
  intro p hp
  simp only [y,decide_eq_false_iff_not]
  by_contra! bad
  exact clear p hp bad.1 bad.2.1 bad.2.2

theorem no (le : ∀ a, (q a).length ≤ n) (neg : ∀ a, FormulaSAT.sat (q a) = false) :
    ¬ (formula (board n q x)).IsSatisfiable := by
  rw [sat_iff le]
  rintro ⟨c,yes,_⟩
  exact Bool.noConfusion ((yes (0,false)).symm.trans (neg _))

theorem read_iff (le : ∀ a, (q a).length ≤ n) {c : Choice d}
    (exactly : ∀ a, FormulaSAT.sat (q a) = true ↔ c a.1 = a.2) :
    (formula (board n q x)).IsSatisfiable ↔ allowed x c := by
  rw [sat_iff le]
  constructor
  · rintro ⟨b,hb,ok⟩
    have eq : c = b := funext fun g => (exactly (g,b g)).mp (hb _)
    rwa [eq]
  exact fun h => ⟨c,fun g => (exactly _).mpr rfl,h⟩

end Knowing.SATBits
