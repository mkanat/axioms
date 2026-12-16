import Knowing.RealWiring
import Knowing.Inversions

/-! # One decreasing real gate supplies every input complement -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {X : Type} {src A : Set (X → ℝ)} {s n : ℕ}

theorem Gates.extend (net : Gates 2 src s A) : src ⊆ A := by
  induction net with
  | start => exact Set.Subset.rfl
  | add _ _ _ _ ih => exact ih.trans (Set.subset_insert _ _)

theorem Gates.pair (net : Gates 2 src s A) {a b : X → ℝ}
    (ha : a ∈ A) (hb : b ∈ A) (g : ℝ → ℝ → ℝ)
    (mono : ∀ {x y x' y'}, x ≤ x' → y ≤ y' → g x y ≤ g x' y') :
    Gates 2 src (s+1) (insert (fun W => g (a W) (b W)) A) := by
  let F (v : Fin 2 → ℝ) := g (v 0) (v 1)
  have ok : Monotone F := fun _ _ h => mono (h _) (h _)
  exact Gates.add ok ![a,b] net (fun e => by fin_cases e; exact ha; exact hb)

def bit (i : Fin n) (W : Subsets n) : ℝ := if i ∈ W then 1 else 0
def total (U : Finset (Fin n)) (W : Subsets n) : ℝ := ∑ i ∈ U, bit i W
def drop {Ω : Type} (z : Ω → ℝ) (W : Ω) : ℝ := 1 - z W

variable {S B : Set (Subsets n → ℝ)}

theorem Gates.plus (net : Gates 2 src s A) {a b : X → ℝ} (ha : a ∈ A) (hb : b ∈ A) :
    Gates 2 src (s+1) (insert (fun W => a W + b W) A) :=
  net.pair ha hb (· + ·) (fun h h' => add_le_add h h')

/-- Sum the inputs once. Use the same partial sums in the reverse pass. -/
theorem partial_sums (U : Finset (Fin n)) :
    ∃ A, Gates 2 (terminals n) U.card A ∧ total U ∈ A ∧
      ∀ {S B : Set (Subsets n → ℝ)} {s : ℕ}, A ⊆ B → Gates 2 S s B →
        ∀ z ∈ B, ∃ C, Gates 2 S (s + 2*U.card) C ∧ B ⊆ C ∧
          ∀ i ∈ U, (fun W => z W + total U W - bit i W) ∈ C := by
  induction U using Finset.induction_on with
  | empty =>
    refine ⟨terminals n,.start,Or.inl ⟨0,?_⟩,?_⟩
    · funext W
      simp [total]
    intro S B s sub h z hz
    exact ⟨B,by simpa using h,Set.Subset.rfl,by simp⟩
  | @insert i U hi ih =>
    obtain ⟨D,net,prev,go⟩ := ih
    have inp : bit i ∈ D := net.extend (Or.inr ⟨i,rfl⟩)
    have eq : total (insert i U) = fun W => bit i W + total U W := by
      funext W
      simp [total,hi]
    rw [card_insert_of_notMem hi,eq]
    refine ⟨_,net.plus inp prev,Set.mem_insert _ _,?_⟩
    intro S B s sub h z hz
    have sub' : D ⊆ B := (Set.subset_insert _ D).trans sub
    have n₁ := h.plus hz (sub' prev)
    have n₂ := n₁.plus (Set.mem_insert_of_mem _ hz) (Set.mem_insert_of_mem _ (sub' inp))
    obtain ⟨C,path,old,rest⟩ := go
      (sub'.trans ((Set.subset_insert _ _).trans (Set.subset_insert _ _))) n₂ _
      (Set.mem_insert _ _)
    rw [show s+2*(U.card+1) = s+1+1+2*U.card by omega]
    refine ⟨C,path,((Set.subset_insert _ _).trans (Set.subset_insert _ _)).trans old,?_⟩
    intro j hj
    rcases mem_insert.mp hj with rfl|hj
    · rw [show (fun W => z W + (bit j W + total U W) - bit j W) =
        (fun W => z W + total U W) from funext fun W => by ring]
      apply old
      exact Set.mem_insert_of_mem _ (Set.mem_insert _ _)
    simpa only [add_assoc] using rest j hj

theorem complements (n : ℕ) :
    ∃ A C, Gates 2 (terminals n) n A ∧ total univ ∈ A ∧
      Gates 2 (insert (drop (total univ)) A) (2*n) C ∧ terminals n ⊆ C ∧
      ∀ i : Fin n, drop (bit i) ∈ C := by
  obtain ⟨A,fwd,top,back⟩ := partial_sums (univ : Finset (Fin n))
  obtain ⟨C,bwd,sub,each⟩ := back (Set.subset_insert (drop (total univ)) A)
    Gates.start _ (Set.mem_insert _ _)
  simp only [card_univ,Fintype.card_fin,Nat.zero_add] at fwd bwd
  refine ⟨A,C,fwd,top,bwd,(fwd.extend.trans (Set.subset_insert _ _)).trans sub,fun i => ?_⟩
  change (fun W => 1 - bit i W) ∈ C
  simpa only [drop,sub_add_cancel] using each i (mem_univ _)

end Knowing.Packing.Local
