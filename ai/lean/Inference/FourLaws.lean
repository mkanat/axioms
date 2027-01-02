import Mathlib.Data.Set.Card
import Inference.Four
import Inference.StrategyLaws

/-! The enumeration in Four gives exactly the answer sheets of systems of
laws. Sorting into three buckets at each digit keeps one copy of each sheet. -/

namespace Inference.Four
open ReasonSpace.Paper Strategy

private theorem order_length {n k : ℕ} {xs : List ℕ} (h : (k,xs) ∈ orders n) :
    xs.length = n := by
  induction n generalizing k xs with
  | zero => simp [orders] at h; simp [h]
  | succ n ih =>
    obtain ⟨⟨j,ys⟩,mem,g⟩ := List.mem_flatMap.mp h
    have len := ih mem
    rcases List.mem_append.mp g with a | a <;>
      obtain ⟨i,_,eq⟩ := List.mem_map.mp a <;>
      cases eq <;> simp [len]

/-- Insert the head into its tie block or immediately before the next
larger value. Only comparisons on the list have to be preserved. -/
private theorem enumerate (xs : List ℝ) :
    ∃ (k : ℕ) (f : ℝ → ℕ), (k,xs.map f) ∈ orders xs.length ∧
      (∀ a ∈ xs, f a < k) ∧ ∀ a ∈ xs, ∀ b ∈ xs, f a < f b ↔ a < b := by
  classical
  induction xs with
  | nil => exact ⟨0,fun _ => 0,by simp [orders]⟩
  | cons x xs ih =>
    obtain ⟨k,f,mem,bound,lt⟩ := ih
    by_cases old : x ∈ xs
    · refine ⟨k,f,List.mem_flatMap.mpr ⟨(k,xs.map f),mem,List.mem_append.mpr (.inl ?_)⟩,?_,?_⟩
      · exact List.mem_map.mpr ⟨f x,List.mem_range.mpr (bound x old),rfl⟩
      · intro a ha; exact bound a (by simp at ha; grind)
      · intro a ha b hb; exact lt a (by simp at ha; grind) b (by simp at hb; grind)
    have gap : ∃ i ≤ k, ∀ a ∈ xs, i ≤ f a ↔ x < a := by
      let S := xs.toFinset.filter (x < ·)
      by_cases h : S.Nonempty
      · obtain ⟨y,hy,min⟩ := Finset.exists_min_image S f h
        obtain ⟨yxs,xy⟩ := Finset.mem_filter.mp hy
        have inY := List.mem_toFinset.mp yxs
        refine ⟨f y,(bound _ inY).le,fun a ha => ⟨fun le => ?_,fun xa =>
          min a (Finset.mem_filter.mpr ⟨List.mem_toFinset.mpr ha,xa⟩)⟩⟩
        exact xy.trans_le (le_of_not_gt fun gt => le.not_gt ((lt _ ha _ inY).mpr gt))
      exact ⟨k,le_rfl,fun a ha => iff_of_false (bound _ ha).not_ge
        (fun xa => h ⟨a,Finset.mem_filter.mpr ⟨List.mem_toFinset.mpr ha,xa⟩⟩)⟩
    obtain ⟨i,hi,pos⟩ := gap
    let shift (j : ℕ) := if i ≤ j then j+1 else j
    let g (a : ℝ) := if a = x then i else shift (f a)
    have fresh (a) (ha : a ∈ xs) : a ≠ x := by rintro rfl; contradiction
    have val (a) (ha : a ∈ xs) : g a = shift (f a) := ite_eq_right (fresh a ha)
    have gx : g x = i := ite_eq_left rfl
    refine ⟨k+1,g,List.mem_flatMap.mpr ⟨(k,xs.map f),mem,List.mem_append.mpr (.inr ?_)⟩,?_,?_⟩
    · refine List.mem_map.mpr ⟨i,List.mem_range.mpr (Nat.lt_succ_of_le hi),?_⟩
      change (k+1,i :: (xs.map f).map shift) = (k+1,g x :: xs.map g)
      rw [gx,List.map_map,List.map_congr_left (f := shift ∘ f) (g := g) (fun a ha => (val a ha).symm)]
    · intro a ha
      rcases List.mem_cons.mp ha with rfl | h
      · omega
      rw [val a h]
      have := bound a h
      unfold shift
      split <;> omega
    · intro a ha b hb
      rcases List.mem_cons.mp ha with rfl | ma <;> rcases List.mem_cons.mp hb with rfl | mb
      · simp
      · rw [gx,val b mb,← pos b mb]; unfold shift; split <;> omega
      · rw [gx,val a ma,lt_iff_le_not_ge (a := a)]
        have := fresh a ma
        have := pos a ma
        unfold shift
        split <;> grind
      · rw [val a ma,val b mb,← lt a ma b mb]
        unfold shift
        split_ifs <;> omega

private theorem unique_codes (n : ℕ) (xs : List ℕ) (c : ℕ)
    (common : ∀ x ∈ xs, x / 3^n = c) :
    (collect n xs).Nodup ∧ ∀ x, x ∈ collect n xs ↔ x ∈ xs := by
  induction n generalizing xs c with
  | zero =>
    cases xs with
    | nil => simp [collect]
    | cons y ys =>
      simp only [pow_zero,Nat.div_one] at common
      simp [collect]
      intro a h
      exact (common a (List.mem_cons_of_mem _ h)).trans (common y (List.mem_cons_self ..)).symm
  | succ n ih =>
    cases xs with
    | nil => simp [collect]
    | cons y ys =>
      let xs := y :: ys
      let group (i : ℕ) := collect n (xs.filter fun x => x / 3^n % 3 == i)
      have spec (i : ℕ) : (group i).Nodup ∧
          ∀ x, x ∈ group i ↔ x ∈ xs ∧ x / 3^n % 3 = i := by
        have high : ∀ x ∈ xs.filter (fun x => x / 3^n % 3 == i), x / 3^n = i + 3*c := by
          intro x hx
          obtain ⟨mem,d⟩ := List.mem_filter.mp hx
          rw [← beq_iff_eq.mp d,← common x mem,pow_succ,← Nat.div_div_eq_div_mul,Nat.mod_add_div]
        simpa only [List.mem_filter,beq_iff_eq] using ih _ _ high
      change (group 0 ++ group 1 ++ group 2).Nodup ∧ ∀ x, x ∈ group 0 ++ group 1 ++ group 2 ↔ x ∈ xs
      simp only [List.nodup_append,(spec 0).1,(spec 1).1,(spec 2).1,List.mem_append,
        (spec 0).2,(spec 1).2,(spec 2).2]
      grind

private def ternary : Ordering → ℕ
  | .lt => 0
  | .eq => 1
  | .gt => 2

/-- The twelve legal questions in the same order as the digits in code.
The first argument of each query is the judge. -/
noncomputable def answers (s : Laws (Fin 4)) : ℕ :=
  let d := fun q => ternary (ask q s)
  [d ⟨0,1,2,by decide,by decide,by decide⟩,d ⟨0,1,3,by decide,by decide,by decide⟩,
   d ⟨0,2,3,by decide,by decide,by decide⟩,d ⟨1,0,3,by decide,by decide,by decide⟩,
   d ⟨1,2,3,by decide,by decide,by decide⟩,d ⟨2,0,1,by decide,by decide,by decide⟩,
   d ⟨2,0,3,by decide,by decide,by decide⟩,d ⟨2,1,3,by decide,by decide,by decide⟩,
   d ⟨3,0,1,by decide,by decide,by decide⟩,d ⟨3,1,2,by decide,by decide,by decide⟩,
   d ⟨1,0,2,by decide,by decide,by decide⟩,d ⟨3,0,2,by decide,by decide,by decide⟩].foldl
      (fun n d => n * 3 + d) 0

private theorem realizes_code (a b c d e f : ℕ) :
    ∃ s : Laws (Fin 4), answers s = code a b c d e f := by
  let r : Fin 4 → Fin 4 → ℝ := ![![0,a,b,c],![a,0,d,e],![b,d,0,f],![c,e,f,0]]
  obtain ⟨s,h⟩ := realize_queries r (by intro i j; fin_cases i <;> fin_cases j <;> rfl)
  have cast (i j : ℕ) : ternary (cmp (i : ℝ) (j : ℝ)) = digit i j := by
    simp [cmp,cmpUsing,digit]
    split_ifs <;> rfl
  exact ⟨s,by simp [answers,h,r,cast,code]⟩

theorem mem_iff (x : ℕ) : x ∈ weakSheets ↔ ∃ s : Laws (Fin 4), answers s = x := by
  constructor
  · intro hx
    obtain ⟨⟨k,l⟩,h,rfl⟩ := List.mem_map.mp hx
    have len := order_length h
    obtain ⟨a,_,rfl,len1⟩ := List.length_eq_succ_iff.mp len
    obtain ⟨b,_,rfl,len2⟩ := List.length_eq_succ_iff.mp len1
    obtain ⟨c,_,rfl,len3⟩ := List.length_eq_succ_iff.mp len2
    obtain ⟨d,_,rfl,len4⟩ := List.length_eq_succ_iff.mp len3
    obtain ⟨e,_,rfl,len5⟩ := List.length_eq_succ_iff.mp len4
    obtain ⟨f,_,rfl,len6⟩ := List.length_eq_succ_iff.mp len5
    rw [List.length_eq_zero_iff.mp len6]
    exact realizes_code a b c d e f
  · rintro ⟨s,rfl⟩
    let xs := [s.length 0 1,s.length 0 2,s.length 0 3,s.length 1 2,s.length 1 3,s.length 2 3]
    obtain ⟨k,f,mem,_,lt⟩ := enumerate xs
    have step (a b : ℝ) (ha : a ∈ xs) (hb : b ∈ xs) :
        digit (f a) (f b) = ternary (cmp a b) := by
      simp [digit,cmp,cmpUsing,lt a ha b hb,lt b hb a ha]
      split_ifs <;> rfl
    refine List.mem_map.mpr ⟨(k,xs.map f),mem,?_⟩
    simp (disch := simp [xs]) only [xs,List.map_cons,List.map_nil,project,code,answers,
      ask_length,s.length_comm 1 0,s.length_comm 2 0,s.length_comm 3 0,s.length_comm 2 1,
      s.length_comm 3 1,s.length_comm 3 2,step]

private theorem bound (s : Laws (Fin 4)) : answers s < 3^12 := by
  have aux (l : List ℕ) (h : ∀ d ∈ l, d < 3) (a : ℕ) :
      l.foldl (fun n d => n * 3 + d) a < (a+1)*3^l.length := by
    induction l generalizing a with
    | nil => simp
    | cons d l ih =>
      simp only [List.forall_mem_cons] at h
      rw [List.foldl_cons,List.length_cons,pow_succ',← mul_assoc]
      exact (ih h.2 _).trans_le (Nat.mul_le_mul_right _ (by omega))
  have small (q : Query (Fin 4)) : ternary (ask q s) < 3 := by cases ask q s <;> decide
  unfold answers
  dsimp only
  apply lt_of_lt_of_le (aux _ _ _)
  · exact le_of_eq (one_mul _)
  · simp only [List.forall_mem_cons,small,List.not_mem_nil,IsEmpty.forall_iff,implies_true,true_and]

def sheets (known : Prior) : Set ℕ :=
  {x | (∃ s : Laws (Fin 4), answers s = x) ∧ accepts known x}

theorem count_sheets (known : Prior) : (sheets known).ncard = count known := by
  let xs := weakSheets.filter (accepts known)
  have high (x : ℕ) (h : x ∈ xs) : x / 3^12 = 0 := by
    obtain ⟨s,rfl⟩ := (mem_iff x).mp (List.mem_filter.mp h).1
    exact Nat.div_eq_of_lt (bound s)
  obtain ⟨nd,mem⟩ := unique_codes 12 xs 0 high
  have eq : sheets known = ↑(collect 12 xs).toFinset := by
    ext x
    rw [Finset.mem_coe,List.mem_toFinset,mem,List.mem_filter,mem_iff]
    rfl
  rw [eq,Set.ncard_coe_finset,List.toFinset_card_of_nodup nd]
  rfl

theorem valid_sheets : (sheets []).ncard = 3147 := (count_sheets _).trans valid

end Inference.Four
