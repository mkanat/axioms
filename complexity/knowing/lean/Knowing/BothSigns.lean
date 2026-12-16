import Knowing.OneDrop

/-! # Simulate unrestricted Boolean circuits with one change of order -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {X : Type} {src A : Set (X → ℝ)} {s t n b : ℕ} {u v : Signal X}

def value (f : Signal X) (x : X) := ind (f x)
def both (A : Set (X → ℝ)) (f : Signal X) :=
  value f ∈ A ∧ value (fun x => ¬ f x) ∈ A

theorem both.mono {B : Set (X → ℝ)} (sub : A ⊆ B) (h : both A u) : both B u :=
  ⟨sub h.1,sub h.2⟩

theorem Gates.join (run : Gates 2 src s A) (op : Bool)
    (hu : value u ∈ A) (hv : value v ∈ A) :
    Gates 2 src (s+1) (insert (value (binaryGate op u v)) A) := by
  let g (x y : ℝ) := if op then min x y else max x y
  have mono : ∀ {x y x' y'}, x ≤ x' → y ≤ y' → g x y ≤ g x' y' := by
    intro x y x' y' le le'
    cases op
    · exact max_le_max le le'
    exact min_le_min le le'
  have eq : value (binaryGate op u v) = (fun x => g (value u x) (value v x)) := by
    funext x
    cases op <;> by_cases h : u x <;> by_cases k : v x <;> norm_num [binaryGate,g,h,k,value,ind]
  rw [eq]
  exact run.pair hu hv g mono

theorem Gates.dual {D E : Set (Signal X)}
    (init : Gates 2 src s A) (ready : ∀ u ∈ D, both A u)
    (code : Inversions.Code D t b E) :
    ∃ B, Gates 2 src (s+2*(t-b)) B ∧ ∀ u ∈ E, both B u := by
  induction code with
  | start => exact ⟨A,by simpa using init,ready⟩
  | @join t b E f g op h hf hg ih =>
    obtain ⟨B,path,all⟩ := ih
    have cap : b ≤ t := by
      clear path all hf hg
      induction h with
      | start => omega
      | join _ _ _ _ h => omega
      | inv _ _ h => omega
    have yes := path.join op (all _ hf).1 (all _ hg).1
    have no := yes.join (!op) (Set.mem_insert_of_mem _ (all _ hf).2)
      (Set.mem_insert_of_mem _ (all _ hg).2)
    have eq : binaryGate (!op) (fun x => ¬ f x) (fun x => ¬ g x) =
        fun x => ¬binaryGate op f g x := by
      funext x
      apply propext
      cases op <;> simp [binaryGate]
      tauto
    rw [eq] at no
    rw [show s+2*(t+1-b)=s+2*(t-b)+1+1 by omega]
    refine ⟨_,no,?_⟩
    rintro u (rfl|hu)
    · exact ⟨Set.mem_insert_of_mem _ (Set.mem_insert _ _),Set.mem_insert _ _⟩
    exact (all u hu).mono ((Set.subset_insert _ _).trans (Set.subset_insert _ _))
  | @inv t b E f _ hf ih =>
    obtain ⟨B,path,all⟩ := ih
    rw [Nat.succ_sub_succ_eq_sub]
    refine ⟨B,path,?_⟩
    rintro u (rfl|hu)
    · exact ⟨(all _ hf).2,by simpa using (all _ hf).1⟩
    exact all u hu

theorem simulate {D : Set (Signal (Subsets n))} (code : Inversions.Code (bits n) s b D) :
    ∃ A B, Gates 2 (terminals n) n A ∧ total univ ∈ A ∧
      Gates 2 (insert (drop (total univ)) A) (2*n+2*(s-b)) B ∧ ∀ u ∈ D, both B u := by
  obtain ⟨A,C,path,goal,rest,free,minus⟩ := complements n
  have ok : ∀ u ∈ bits n, both C u := by
    rintro u (⟨p,rfl⟩|⟨i,rfl⟩)
    · exact ⟨free (.inl ⟨ind p,rfl⟩),free (.inl ⟨ind (¬p),rfl⟩)⟩
    have same : value (fun W => i ∈ W) = bit i := by
      funext W
      by_cases hi : i ∈ W <;> simp [hi,bit,ind,value]
    have opp : value (fun W => i ∉ W) = drop (bit i) := by
      funext W
      by_cases hi : i ∈ W <;> simp [hi,bit,ind,value,drop]
    exact ⟨same.symm ▸ free (.inr ⟨i,rfl⟩),opp.symm ▸ minus i⟩
  obtain ⟨B,last,h⟩ := rest.dual ok code
  exact ⟨A,B,path,goal,last,h⟩

end Knowing.Packing.Local
