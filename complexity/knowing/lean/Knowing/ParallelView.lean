import Knowing.QueryDimension

/-! # All membership questions chosen before reading any replies -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A I J : Type} {q k n : ℕ}

/-- Use no address twice. Padding positions have no query. -/
def Clean (u : J → Option A) :=
  ∀ i j a, u i = some a → u j = some a → i=j

def yes (v : Option A) (S : Finset A) := ∃ a ∈ S, v = some a

def view (U : Finset J) (u : J → Option A) (S : Finset A) :=
  U.filter fun j => yes (u j) S

def Parallel (M : I → Finset A) (q : ℕ) :=
  ∀ f : I → Bool, ∃ u : Fin q → Option A, Clean u ∧ ∃ g : Finset (Fin q) → Bool,
    ∀ i, g (view univ u (M i)) = f i

def Printed (q k n : ℕ) :=
  ∃ (A I : Type) (_ : Fintype I) (M : I → Finset A),
    Fintype.card I = n ∧ (∀ i, (M i).card ≤ k) ∧ Parallel M q

theorem view_size {u : J → Option A} (ok : Clean u) (U : Finset J) (S : Finset A) :
    (view U u S).card ≤ S.card := by
  apply le_trans _ (card_image_le (f:=some) (s:=S))
  apply card_le_card_of_injOn u
  · intro i m
    obtain ⟨a,ha,e⟩ := (mem_filter.mp m).2
    exact mem_image.mpr ⟨a,ha,e.symm⟩
  intro i m j _ e
  obtain ⟨a,_,h⟩ := (mem_filter.mp m).2
  exact ok i j a h (e.symm.trans h)

theorem tree_of_view (U : Finset J) (u : J → Option A) (g : Finset J → Bool) :
    ∃ T : Tree A, T.depth ≤ U.card ∧ ∀ S, T.eval S = g (view U u S) := by
  induction U using Finset.induction_on generalizing g with
  | empty => exact ⟨.leaf (g ∅),Nat.zero_le _,by simp [view,Tree.eval]⟩
  | @insert i U m ih =>
    obtain ⟨L,d,f⟩ := ih g
    obtain ⟨R,e,h⟩ := ih (fun S => g (insert i S))
    rw [card_insert_of_notMem m]
    have add (S : Finset A) :
        view (insert i U) u S = if yes (u i) S then insert i (view U u S) else view U u S := by
      ext j
      by_cases m : yes (u i) S <;> by_cases e : j=i <;> simp [e,view,m]
    cases eq : u i with
    | none =>
      refine ⟨L,d.trans (Nat.le_succ _),fun S => ?_⟩
      simp [f,add,yes,eq]
    | some x =>
      refine ⟨.test x L R,Nat.succ_le_succ (max_le d e),fun S => ?_⟩
      by_cases hit : x ∈ S <;> simp [Tree.eval,hit,h,f,add,yes,eq]

theorem Parallel.universal {M : I → Finset A} (p : Parallel M q) : Universal M q := by
  intro f
  obtain ⟨u,_,g,e⟩ := p f
  obtain ⟨T,h,ok⟩ := tree_of_view univ u g
  exact ⟨T,by simpa using h,fun i => (ok _).trans (e i)⟩

theorem Printed.ordinary (p : Printed q k n) : Attain q k n := by
  obtain ⟨A,I,_,M,h,small,all⟩ := p
  exact ⟨A,I,inferInstance,M,h,small,all.universal⟩

end Knowing.Capacity
