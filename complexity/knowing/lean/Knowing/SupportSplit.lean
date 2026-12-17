import Knowing.TestCost

/-! # One split per distinct support, even with duplicated addresses -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A I : Type} [Fintype I] {q k : ℕ} {M : I → Finset A}

namespace Tree

def known (a : A) : Tree A → Tree A
  | .leaf b => .leaf b
  | .test b l r => if a=b then r.known a else .test b (l.known a) (r.known a)

theorem known_spec (a : A) (S : Finset A) (h : a ∈ S) (T : Tree A) :
    (T.known a).depth ≤ T.depth ∧ (T.known a).eval (S.erase a) = T.eval S := by
  induction T with
  | leaf => exact ⟨le_rfl,rfl⟩
  | test b l r hl hr =>
    rw [known,depth,eval]
    by_cases e : a=b
    · subst b
      rw [ite_eq_left rfl,ite_eq_left h]
      exact ⟨hr.1.trans ((le_max_right ..).trans (Nat.le_succ _)),hr.2⟩
    rw [ite_eq_right e,depth,eval,hl.2,hr.2]
    exact ⟨Nat.succ_le_succ (max_le_max hl.1 hr.1),by simp [Ne.symm e]⟩

end Tree

def labels (M : I → Finset A) (q : ℕ) :=
  (univ : Finset (I → Bool)).filter fun f =>
    ∃ T : Tree A, T.depth ≤ q ∧ ∀ i, T.eval (M i) = f i

theorem labels_iff {f : I → Bool} : f ∈ labels M q ↔
    ∃ T : Tree A, T.depth ≤ q ∧ ∀ i, T.eval (M i) = f i := by simp [labels]

def part (M : I → Finset A) (S : Finset I) := fun i : ↥S => M i.val

theorem lighter (size : ∀ i, (M i).card ≤ k+1) (q : ℕ) {S : Finset I}
    (test : S ∈ tests M) :
    ∃ W : ↥S → Finset A, (∀ i, (W i).card ≤ k) ∧ labels (part M S) q ⊆ labels W q := by
  rcases mem_insert.mp test with rfl|m
  · exact ⟨part M ∅,fun i => False.elim (notMem_empty _ i.property),Subset.rfl⟩
  obtain ⟨a,used,rfl⟩ := mem_image.mp m
  have hits (i : ↥(support M a)) : a ∈ M i.val := (mem_filter.mp i.property).2
  refine ⟨fun i => (M i.val).erase a,fun i => ?_,?_⟩
  · rw [card_erase_of_mem (hits i)]
    have := size i.val
    omega
  intro f hf
  obtain ⟨T,d,ok⟩ := labels_iff.mp hf
  apply labels_iff.mpr
  obtain ⟨i,_,hi⟩ := mem_biUnion.mp used
  exact ⟨T.known a,(T.known_spec a _ hi).1.trans d,
    fun j => (T.known_spec a _ (hits j)).2.trans (ok j)⟩


def join (S : Finset I) (z : (↥(univ \ S : Finset I) → Bool) × (↥S → Bool)) (i : I) :=
  if h : i ∈ S then z.2 ⟨i,h⟩ else z.1 ⟨i,mem_sdiff.mpr ⟨mem_univ _,h⟩⟩

def joined (M : I → Finset A) (q : ℕ) (S : Finset I) :=
  ((labels (part M (univ \ S)) q) ×ˢ (labels (part M S) q)).image (join S)

theorem partition_outputs (M : I → Finset A) (q : ℕ) :
    labels M (q+1) ⊆ (tests M).biUnion (joined M q) := by
  intro f hf
  obtain ⟨T,d,ok⟩ := labels_iff.mp hf
  cases T with
  | leaf b =>
    refine mem_biUnion.mpr ⟨∅,mem_insert_self ..,mem_image.mpr
      ⟨(fun _ => b,fun _ => b),mem_product.mpr ⟨labels_iff.mpr
        ⟨.leaf b,Nat.zero_le _,fun _ => rfl⟩,labels_iff.mpr
        ⟨.leaf b,Nat.zero_le _,fun _ => rfl⟩⟩,?_⟩⟩
    funext i
    simpa [join,Tree.eval] using ok i
  | test a l r =>
    obtain ⟨dl,dr⟩ := max_le_iff.mp (Nat.succ_le_succ_iff.mp d)
    let S := support M a
    refine mem_biUnion.mpr ⟨S,test_mem _ _,mem_image.mpr ⟨
      (fun i => l.eval (M i.val),fun i => r.eval (M i.val)),mem_product.mpr
      ⟨labels_iff.mpr ⟨l,dl,fun _ => rfl⟩,labels_iff.mpr ⟨r,dr,fun _ => rfl⟩⟩,?_⟩⟩
    funext i
    simpa [join,Tree.eval,S,support] using ok i

theorem two_outputs (h : q = 0 ∨ ∀ i, M i = ∅) : (labels M q).card ≤ 2 := by
  let f := fun b : Bool => fun _ : I => b
  apply le_trans _ (card_image_le (s:=univ) (f:=f) |>.trans_eq Fintype.card_bool)
  apply card_le_card
  intro y m
  obtain ⟨T,d,e⟩ := labels_iff.mp m
  rcases h with rfl|empty
  · cases T with
    | leaf b => exact mem_image.mpr ⟨b,mem_univ _,funext e⟩
    | test => simp [Tree.depth] at d
  exact mem_image.mpr ⟨T.eval ∅,mem_univ _,funext fun i => (congrArg T.eval (empty i).symm).trans (e i)⟩

end Knowing.Capacity
