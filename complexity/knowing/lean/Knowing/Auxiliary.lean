import Knowing.EmptyBlocks
import CslibFrontier.Computability.DecisionTree.Switching

/-!
# Auxiliary answer bits seen through shallow decision trees

Fixing almost all the auxiliary bits leaves a family of narrow DNFs
computable by shallow decision trees simultaneously. Failure is counted
over restrictions with the number of free bits held fixed.
-/

noncomputable section
namespace Knowing.Auxiliary
open Finset Cslib Cslib.BitString Cslib.Logic.PL Cslib.DecisionTree
open scoped Classical

variable {X A I R : Type} [DecidableEq X] [Fintype X] [Fintype A] [Fintype I] [Fintype R]
  {q d l : ℕ}

def Narrow (q : ℕ) (f : (X → Bool) → Bool) :=
  ∃ F : DNF X, (∀ t ∈ F, t.length ≤ q) ∧ (∀ t ∈ F, (t.map Prod.fst).Nodup) ∧
    ∀ x, DNF.eval x F = f x

def Miss (d : ℕ) (f : A → (X → Bool) → Bool) (ρ : PartialAssignment X) :=
  ∃ a, d ≤ complexity (fun x => f a (ρ.fill x))

theorem simultaneous (f : A → (X → Bool) → Bool) (width : ∀ a, Narrow q (f a))
    (cost : d ≤ l) (small : (16*q+1)*l ≤ Fintype.card X) :
    2^d * ((PartialAssignment.withFree X l).filter (Miss d f)).card ≤
      Fintype.card A * (PartialAssignment.withFree X l).card := by
  let W := PartialAssignment.withFree X l
  let B (a : A) := W.filter fun ρ => d ≤ complexity (fun x => f a (ρ.fill x))
  have one (a : A) : 2^d * (B a).card ≤ W.card := by
    obtain ⟨F,terms,once,eval⟩ := width a
    have eq : f a = fun x => DNF.eval x F := funext fun x => (eval x).symm
    unfold B W
    rw [eq]
    apply PartialAssignment.two_pow_mul_le_card_extensions
      (DNF.card_switching_le terms once _ l d) cost
    simpa using small
  have cover : W.filter (Miss d f) ⊆ univ.biUnion B := by
    intro ρ h
    obtain ⟨hw,a,v⟩ := mem_filter.mp h
    exact mem_biUnion.mpr ⟨a,mem_univ _,mem_filter.mpr ⟨hw,v⟩⟩
  have a := Nat.mul_le_mul_left (2^d) ((card_le_card cover).trans card_biUnion_le)
  rw [mul_sum] at a
  simpa only [sum_const,smul_eq_mul,card_univ] using
    a.trans (sum_le_sum fun i _ => one i)

/-- A biased generator may correlate later answers with all earlier
ones. This condition only tests the probabilities of fixed subcubes. -/
def Flat (b : ℕ) (draw : R → X → Bool) :=
  ∀ s : Finset X, s.card ≤ b → ∀ y : X → Bool,
    (univ.filter fun r => ∀ i ∈ s, draw r i = y i).card * 2^s.card ≤ 2 * Fintype.card R

omit [Fintype X] in
def trail (t : I → DecisionTree X Bool) (x : X → Bool) :=
  univ.biUnion fun i => (t i).queries x

omit [Fintype X] in
theorem repeat_trail (t : I → DecisionTree X Bool) {x y : X → Bool}
    (eq : ∀ j ∈ trail t x, y j = x j) :
    trail t y = trail t x ∧ ∀ i, (t i).eval y = (t i).eval x := by
  have e (i : I) : ∀ j ∈ (t i).queries x, y j = x j := fun j hj =>
    eq j (mem_biUnion.mpr ⟨i,mem_univ _,hj⟩)
  exact ⟨biUnion_congr rfl fun i _ => (t i).queries_eq_of_forall_mem_queries (e i),
    fun i => (t i).eval_eq_of_forall_mem_queries (e i)⟩


/-- Compare a biased table to fair independent bits. A whole vector of
answers must be correct. The trees can query bits in any order. -/
theorem compare (draw : R → X → Bool) (flat : Flat (Fintype.card I*d) draw)
    (f : I → (X → Bool) → Bool) (depth : ∀ i, complexity (f i) ≤ d) (z : I → Bool) :
    (univ.filter fun r => ∀ i, f i (draw r) = z i).card * 2^Fintype.card X ≤
      (univ.filter fun x => ∀ i, f i x = z i).card * (2*Fintype.card R) := by
  choose t eval short using fun i => complexity_le_iff.mp (depth i)
  let ok := fun x => ∀ i, f i x = z i
  let S := univ.filter fun r => ok (draw r)
  let w := fun (r : R) (y : X → Bool) =>
    if ∀ j ∈ trail t (draw r), y j = draw r j then 2^(trail t (draw r)).card else (0:ℕ)
  have left (r : R) : ∑ y, w r y = 2^Fintype.card X := by
    unfold w
    rw [← sum_filter,sum_const,smul_eq_mul,Fintype.card_filter_forall_mem_eq,
      Fintype.card_bool,← pow_add,card_compl_add_card]
  have right (y : X → Bool) :
      (∑ r ∈ S, w r y) ≤ if ok y then 2*Fintype.card R else 0 := by
    let a := trail t y
    let E := fun r => ∀ j ∈ a, draw r j = y j
    have each (r : R) (hr : r ∈ S) :
        w r y ≤ if E r ∧ ok y then 2^a.card else 0 := by
      unfold w
      split
      · next h =>
        obtain ⟨e,v⟩ := repeat_trail t h
        have agree : E r := fun j hj => (h j (e ▸ hj)).symm
        have same : ok y := by
          intro i
          rw [← eval i y,v i,eval i (draw r)]
          exact (mem_filter.mp hr).2 i
        rw [ite_eq_left ⟨agree,same⟩]
        exact le_of_eq (by unfold a; rw [e])
      exact Nat.zero_le _
    refine (sum_le_sum each).trans ?_
    by_cases yes : ok y
    · simp only [yes,and_true,ite_true]
      rw [← sum_filter,sum_const,smul_eq_mul]
      have size : a.card ≤ Fintype.card I*d := by
        rw [← card_univ]
        exact card_biUnion_le_card_mul univ
          (fun i => (t i).queries y) d (fun i _ => ((t i).card_queries_le_depth y).trans (short i))
      exact (Nat.mul_le_mul_right _ (card_le_card (filter_subset_filter E (subset_univ S)))).trans
        (flat a size y)
    simp [yes]
  have all := sum_le_sum (s:=univ) (fun y _ => right y)
  rw [sum_comm] at all
  simp_rw [left] at all
  rw [sum_const,smul_eq_mul,← sum_filter,sum_const,smul_eq_mul] at all
  exact all


theorem twice {H m : ℕ} (pos : 0 < H) (size : 2*m ≤ H) :
    (H+1)^m ≤ 2*H^m := by
  have almost (i : ℕ) (hi : i ≤ H) : (H+1)^i * (H-i) ≤ H^(i+1) := by
    induction i with
    | zero => simp
    | succ i ih =>
      have step : (H+1)*(H-(i+1)) ≤ (H-i)*H := by
        have e : H-i = (H-(i+1))+1 := by omega
        rw [e]
        nlinarith [Nat.sub_le H (i+1)]
      rw [pow_succ (H+1),mul_assoc,pow_succ H (i+1)]
      apply (Nat.mul_le_mul_left _ step).trans
      rw [← mul_assoc]
      exact Nat.mul_le_mul_right _ (ih (by omega))
  apply Nat.le_of_mul_le_mul_right _ pos
  have cap := Nat.mul_le_mul_left ((H+1)^m) (show H ≤ 2*(H-m) by omega)
  exact cap.trans (by
    rw [mul_left_comm, mul_assoc,← pow_succ]
    exact Nat.mul_le_mul_left _ (almost m (by omega)))

abbrev Coins (X : Type) (H : ℕ) := X → Bool × Fin H

/-- Apart from the rare flag zero the result is the fair coin. The
replacement when the flag is set can depend on all coins. -/
theorem forced_flat {H b : ℕ} (pos : 0 < H) (room : 2*b ≤ H)
    (draw : Coins X H → X → Bool) (law : ∀ r i, (r i).2.val ≠ 0 → draw r i = (r i).1) :
    Flat b draw := by
  intro s hs y
  let localSet (i : X) := insert (!y i,⟨0,pos⟩)
    (univ.image fun j : Fin H => (y i,j))
  let U (i : X) := if i ∈ s then localSet i else univ
  have sub : (univ.filter (fun r => ∀ i ∈ s, draw r i = y i)) ⊆ Fintype.piFinset U := by
    intro r hr
    apply Fintype.mem_piFinset.mpr
    intro i
    by_cases h : i ∈ s
    · have e := (mem_filter.mp hr).2 i h
      rw [show U i = localSet i from ite_eq_left h]
      by_cases a : (r i).1 = y i
      · exact mem_insert_of_mem (mem_image.mpr ⟨(r i).2,mem_univ _,by rw [← a]⟩)
      have zero : (r i).2.val = 0 := by
        by_contra bad
        exact a ((law r i bad).symm.trans e)
      apply mem_insert.mpr
      left
      apply Prod.ext _ (Fin.ext zero)
      cases p : (r i).1 <;> cases v : y i <;> simp [p,v] at a ⊢
    simp [U,h]
  have cap : (Fintype.piFinset U).card ≤ (H+1)^s.card*(2*H)^sᶜ.card := by
    rw [Fintype.card_piFinset]
    refine (prod_le_prod (fun (i : X) (_ : i ∈ univ) =>
      show (U i).card ≤ if i ∈ s then H+1 else 2*H from ?_)).trans ?_
    · by_cases h : i ∈ s
      · simp only [U,h,ite_true]
        exact (card_insert_le ..).trans (Nat.add_le_add_right
          (card_image_le.trans (by simp)) 1)
      simp [U,h]
    have eq : (univ.filter (fun x => x ∉ s)) = sᶜ := by ext; simp
    simp [prod_ite,eq]
  have good := twice (m:=s.card) pos (by omega)
  refine (Nat.mul_le_mul_right _ ((card_le_card sub).trans cap)).trans ?_
  refine le_trans (Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ good)) (le_of_eq ?_)
  unfold Coins
  rw [Fintype.card_fun,Fintype.card_prod,Fintype.card_bool,Fintype.card_fin,
    ← card_add_card_compl s,pow_add,mul_pow 2 H s.card]
  ring

end Knowing.Auxiliary
