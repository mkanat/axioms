import ReasonProblem.FiniteRecord.Tests

/-! A finite sweep over the integer grid of a box. Labels need no
effective enumeration uniform in the stock. The stock stays fixed. -/
namespace ReasonProblem.FiniteRecord
open Classical
variable {J X : Type} [Primcodable X] {P : X → (J → ℕ) → Prop} {b : X → ℕ}

def Components (P : X → (J → ℕ) → Prop) :=
  ∀ {Y : Type} [Primcodable Y] (f : Y → X) (v : Y → J → ℕ), Computable f →
    (∀ i, Computable (fun y => v y i)) → ComputablePred fun y => P (f y) (v y)

theorem partial_grid (hb : Computable b) (h : Components P) (s : Finset J) :
    Components fun x v => ∀ w, (∀ i ∈ s, w i < b x) → (∀ i ∉ s, w i = v i) → P x w := by
  induction s using Finset.induction_on with
  | empty =>
    intro Y _ f v cf cv
    apply (h f v cf cv).of_eq
    intro y
    constructor
    · intro m w _ e
      rwa [show w = v y from funext fun i => e i (by simp)]
    exact fun m => m _ (by simp) (by simp)
  | insert j s out ih =>
    intro Y _ f v cf cv
    let g (a : Y × ℕ) := Function.update (v a.1) j a.2
    have cg (i : J) : Computable (fun a => g a i) := by
      by_cases e : i = j
      · simpa [g,e] using (Computable.snd (α := Y) (β := ℕ))
      exact ((cv i).comp Computable.fst).of_eq fun a => by simp [g,e]
    have q := ih (fun a : Y × ℕ => f a.1) g (cf.comp Computable.fst) cg
    apply (all_below (r := fun y k => ∀ w, (∀ i ∈ s, w i < b (f y)) →
      (∀ i ∉ s, w i = g (y,k) i) → P (f y) w) (hb.comp cf) q).of_eq
    intro y
    constructor
    · intro p w l t
      refine p (w j) (l j (by simp)) w (fun i u => l i (Finset.mem_insert_of_mem u)) ?_
      intro i m
      by_cases e : i = j
      · simp [g,e]
      simpa [g,e] using t i (by simp [m,e])
    intro p k l w m t
    apply p w
    · intro i a
      rcases Finset.mem_insert.mp a with rfl|u
      · rw [t i out]
        simpa [g] using l
      exact m _ u
    intro i a
    obtain ⟨e,u⟩ := not_or.mp (mt Finset.mem_insert.mpr a)
    simpa [g,e] using t i u

theorem grid [Fintype J] (hb : Computable b) (h : Components P) :
    ComputablePred fun x => ∀ v, (∀ i, v i < b x) → P x v := by
  have a := partial_grid hb h Finset.univ id (fun _ _ => 0)
    Computable.id (fun _ => Computable.const _)
  exact a.of_eq fun x => by simp

end ReasonProblem.FiniteRecord
