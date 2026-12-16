import Knowing.Diagonal

/-! # The inputs to NOT gates, read in order

A b-bit integer h counts the transcript in lexicographic order. It never
falls as edges are added. Each threshold of h plus the output bit is a
small monotone circuit, even when the original output is not monotone.
-/

noncomputable section
namespace Knowing.Inversions
open Matching
open scoped Classical

variable {V X : Type} {s b t u : ℕ} {src A B : Set (Signal X)}

theorem append (left : Gates src t A) (right : Gates src u B) :
    ∃ D, Gates src (t+u) D ∧ A ⊆ D ∧ B ⊆ D := by
  induction right with
  | start =>
    refine ⟨A,left,Set.Subset.rfl,?_⟩
    induction left with
    | start => exact Set.Subset.rfl
    | join _ _ _ _ ih => exact ih.trans (Set.subset_insert _ _)
  | join op _ ha hb ih =>
    obtain ⟨D,d,h,k⟩ := ih
    exact ⟨_,.join op d (k ha) (k hb),h.trans (Set.subset_insert _ _),
      Set.insert_subset_insert k⟩

theorem combine {a c : Signal X} (left : Computes src t a) (right : Computes src u c)
    (op : Bool) : Computes src (t+u+1) (binaryGate op a c) := by
  obtain ⟨_,lt,ha⟩ := left
  obtain ⟨_,rt,hc⟩ := right
  obtain ⟨_,d,h,k⟩ := append lt rt
  exact ⟨_,.join op d (h ha) (k hc),Set.mem_insert _ _⟩

/-- Give the suffix of a program the fixed answer to the first negation.
Outside the indicated set the new output may be arbitrary. -/
theorem freeze {g f : Signal X} (pre : Code src t 0 B)
    (post : Code (insert (fun x => ¬g x) B) u b A) (hf : f ∈ A)
    (constants : ∀ p : Prop, (fun _ => p) ∈ src) (val : Prop) :
    ∃ D y, Code src (t+u) b D ∧ y ∈ D ∧ ∀ x, (g x ↔ val) → (f x ↔ y x) := by
  have old : src ⊆ B := by
    suffices ∀ {i D}, Gates src i D → src ⊆ D from this (zero pre)
    intro i D d
    induction d with
    | start => exact Set.Subset.rfl
    | join _ _ _ _ ih => exact ih.trans (Set.subset_insert _ _)
  have ok : Agrees id (fun x => g x ↔ val) (insert (fun x => ¬g x) B) B := by
    rintro a (rfl|ha)
    · exact ⟨_,old (constants (¬val)),fun _ h => not_congr h⟩
    exact ⟨_,ha,fun _ _ => Iff.rfl⟩
  obtain ⟨D,c,_,agree⟩ := extend post pre ok
  obtain ⟨y,mem,e⟩ := agree f hf
  exact ⟨D,y,c,mem,e⟩

def bit (p : Prop) : ℕ := if p then 1 else 0

theorem bit_le (p : Prop) : bit p ≤ 1 := by unfold bit; split <;> omega

def Increasing (h : Graph V → ℕ) :=
  ∀ x y, (∀ i j, x i j → y i j) → h x ≤ h y

def Thresholds (s b : ℕ) (f : Signal (Graph V)) (h : Graph V → ℕ) :=
  ∀ i < 2^b, ∃ t ≤ (b+1)*(s+1),
    Computes (inputs V) t (fun x => i < h x + bit (f x))

private theorem bound {z : ℕ} (sz : t+u+1=s) (small : z ≤ (b+1)*(t+u+1)) :
    t+z+1 ≤ (b+1+1)*(s+1) := by
  rw [← sz, Nat.succ_mul, Nat.mul_succ]
  omega

theorem transcript {F : Set (Signal (Graph V))} {f : Signal (Graph V)}
    (c : Code (inputs V) s b F) (out : f ∈ F) :
    ∃ h : Graph V → ℕ, Increasing h ∧ (∀ x, h x < 2^b) ∧ Thresholds s b f h := by
  induction b generalizing s F f with
  | zero =>
    refine ⟨fun _ => 0,fun _ _ _ => le_rfl,fun _ => by simp,?_⟩
    intro i hi
    have e : i = 0 := by simpa using hi
    refine ⟨s, by simp, F,zero c,?_⟩
    have eq : (fun x => i < 0 + bit (f x)) = f := by
      funext x
      by_cases v : f x <;> simp [e,bit,v]
    rwa [eq]
  | succ b ih =>
    obtain ⟨t,u,B,g,sz,pre,hg,post⟩ := first c
    have ctr (p : Prop) : (fun _ => p) ∈ inputs V := .inl ⟨p,fun _ => Iff.rfl⟩
    obtain ⟨_,a,c₀,ha,e₀⟩ := freeze pre post out ctr False
    obtain ⟨_,d,c₁,hd,e₁⟩ := freeze pre post out ctr True
    obtain ⟨p,hp,bp,tp⟩ := ih c₀ ha
    obtain ⟨q,hq,bq,tq⟩ := ih c₁ hd
    let h := fun x => if g x then 2^b + q x else p x
    have gc : Computes (inputs V) t g := ⟨B,zero pre,hg⟩
    refine ⟨h,?_,?_,?_⟩
    · intro x y le
      have up := mono (zero pre) x y le g hg
      have := bp x
      have := hp x y le
      have := hq x y le
      unfold h
      split_ifs <;> first | omega | solve_by_elim
    · intro x
      unfold h
      rw [pow_succ]
      split <;> have := bp x <;> have := bq x <;> omega
    intro i hi
    rw [pow_succ] at hi
    by_cases half : i < 2^b
    · obtain ⟨z,small,run⟩ := tp i half
      refine ⟨_,bound sz small,?_⟩
      have eq : (fun x => i < h x + bit (f x)) =
          binaryGate false g (fun x => i < p x + bit (a x)) := by
        funext x
        by_cases e : g x
        · simp [binaryGate,e,h]
          omega
        simp [binaryGate,e,h,e₀ x (iff_false_intro e)]
      rw [eq]
      exact combine gc run false
    obtain ⟨z,small,run⟩ := tq (i-2^b) (by omega)
    refine ⟨_,bound sz small,?_⟩
    have eq : (fun x => i < h x + bit (f x)) =
        binaryGate true g (fun x => i - 2^b < q x + bit (d x)) := by
      funext x
      by_cases e : g x
      · simp [binaryGate,h,e,e₁ x (iff_true_intro e)]
        omega
      simp [binaryGate,h,e]
      have := bp x
      have := bit_le (f x)
      omega
    rw [eq]
    exact combine gc run true

end Knowing.Inversions
