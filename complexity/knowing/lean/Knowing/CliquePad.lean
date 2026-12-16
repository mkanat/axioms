import Knowing.Copies

/-! # Transferring a colored clique construction to an ordinary simple graph -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Matching
variable {K V W X : Type} {n k s b : ℕ}

def simple (G : Graph V) := (∀ i, ¬G i i) ∧ ∀ i j, G i j → G j i

def clique (k : ℕ) (G : Graph V) :=
  ∃ p : Fin k → V, ∀ i j, i ≠ j → G (p i) (p j)

def solves (n k s b : ℕ) :=
  ∃ f, Circuit (inputs (Fin n)) s b f ∧ ∀ G, simple G → (f G ↔ clique k G)

def full (c : V → K) (G : Graph V) :=
  ∃ p : K → V, (∀ i, c (p i) = i) ∧ ∀ i j, i ≠ j → G (p i) (p j)

theorem full_iff [Fintype K] {c : V → K} {G : Graph V}
    (proper : ∀ v w, G v w → c v ≠ c w) (size : Fintype.card K = k) :
    full c G ↔ clique k G := by
  let e : K ≃ Fin k := Fintype.equivFinOfCardEq size
  constructor
  · rintro ⟨p,_,ok⟩
    exact ⟨fun i => p (e.symm i),fun i j h => ok _ _ (e.symm.injective.ne h)⟩
  rintro ⟨p,ok⟩
  have inj : Function.Injective (fun i => c (p (e i))) := by
    intro i j eq
    by_contra h
    exact proper _ _ (ok _ _ (e.injective.ne h)) eq
  choose a ha using (Finite.surjective_of_injective inj)
  have ai : Function.Injective a := by
    intro i j h
    rw [← ha i,h,ha]
  exact ⟨fun i => p (e (a i)),ha,fun i j h => ok _ _ (e.injective.ne (ai.ne h))⟩

def joined (G : Graph V) : Graph (V ⊕ W)
  | .inl v, .inl w => G v w
  | .inr i, .inr j => i ≠ j
  | _, _ => True

theorem joined_full (c : V → K) (G : Graph V) (W : Type) :
    full (Sum.map c (id : W → W)) (joined G) ↔ full c G := by
  constructor
  · rintro ⟨p,h,ok⟩
    have left (i : K) : ∃ v, p (.inl i) = .inl v := by
      have r := h (.inl i)
      cases e : p (.inl i) <;> simp [e] at r ⊢
    choose v hv using left
    refine ⟨v,fun i => ?_,fun i j d => ?_⟩
    · simpa [hv] using h (.inl i)
    simpa [hv,joined] using ok (.inl i) (.inl j) (by simp [d])
  rintro ⟨p,h,ok⟩
  refine ⟨Sum.map p id,?_,?_⟩
  · rintro (i|i) <;> simp [h]
  rintro (i|i) (j|j) ne <;> simp [joined] at ne ⊢
  · exact ok i j ne
  exact ne

theorem pull_clique {r : W → V} (sur : Function.Surjective r) (G : Graph V) :
    clique k (fun i j => G (r i) (r j)) ↔ clique k G := by
  constructor
  · rintro ⟨p,h⟩
    exact ⟨r ∘ p,h⟩
  rintro ⟨p,h⟩
  choose q hq using fun i => sur (p i)
  exact ⟨q,fun i j d => by simpa only [hq] using h i j d⟩

def embeds (n k : ℕ) (B : Set (Signal X)) (test : Signal X) :=
  ∃ r : X → Graph (Fin n), project B (inputs _) r ∧
    (∀ x, simple (r x)) ∧ ∀ x, clique k (r x) ↔ test x

theorem embeds.run {B : Set (Signal X)} {test : Signal X}
    (h : embeds n k B test) (solve : solves n k s b) : Circuit B s b test := by
  obtain ⟨r,p,g,ok⟩ := h
  obtain ⟨_,c,hf⟩ := solve
  exact c.pull r p fun x => (hf _ (g x)).trans (ok x)

theorem transfer [Fintype K] [Fintype V] [Nonempty V]
    {B : Set (Signal X)} {test : Signal X}
    (base : constants B) (c : V → K) (G : X → Graph V)
    (good : ∀ x, simple (G x)) (proper : ∀ x v w, G x v w → c v ≠ c w)
    (wires : ∀ v w, (fun x => G x v w) ∈ B)
    (correct : ∀ x, full c (G x) ↔ test x)
    (roles : Fintype.card K ≤ k) (room : Fintype.card V + (k - Fintype.card K) ≤ n)
     : embeds n k B test := by
  let D := Fin (k - Fintype.card K)
  have size : Fintype.card (V ⊕ D) ≤ Fintype.card (Fin n) := by simpa [D] using room
  obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le size
  let r := Function.invFun e
  have sur : Function.Surjective r := (Function.leftInverse_invFun e.injective).surjective
  let H (x : X) : Graph (V ⊕ D) := joined (G x)
  let map (x : X) : Graph (Fin n) := fun v w => H x (r v) (r w)
  have easy (x : X) : simple (H x) := by
    constructor
    · rintro (i|i) <;> simp [H,joined,(good x).1]
    rintro (i|i) (j|j) h
    · exact (good x).2 i j h
    · trivial
    · trivial
    exact Ne.symm h
  have var (v w : V ⊕ D) : (fun x => H x v w) ∈ B := by
    rcases v with v|v <;> rcases w with w|w
    · exact wires _ _
    · exact base True
    · exact base True
    exact base _
  refine ⟨map,?_,?_,?_⟩
  · rintro a (⟨p,hp⟩|⟨i,j,hij⟩)
    · rw [show a = (fun _ => p) from funext fun y => propext (hp y)]
      exact base p
    rw [show a = (fun g => g i j) from funext fun y => propext (hij y)]
    exact var (r i) (r j)
  · exact fun x => ⟨fun i => (easy x).1 (r i),fun i j => (easy x).2 (r i) (r j)⟩
  intro x
  have colors : ∀ v w, H x v w → Sum.map c id v ≠ Sum.map c id w := by
    rintro (v|v) (w|w) <;> simp [H,joined]
    exact proper x v w
  have count : Fintype.card (K ⊕ D) = k := by simp [D,Nat.add_sub_of_le roles]
  rw [show clique k (map x) ↔ clique k (H x) from pull_clique sur (H x),
    ← full_iff colors count,joined_full,correct x]

end Knowing.Packing
