import Knowing.Boost

/-! # A shared monotone circuit for all threshold votes -/

noncomputable section
namespace Knowing.Inversions.Votes
open Finset Matching
open scoped Classical

variable {V I X : Type} {src : Set (Signal X)} {s t K d : ℕ}
abbrev Voter (V : Type) := Signal (Graph V)
def result (l : List (Signal X)) (i : ℕ) : Signal X := fun x => i ≤ votes l x

theorem add_one (f : Signal X) (l : List (Signal X)) (i : ℕ) :
    result (f::l) (i+1) = binaryGate false (result l (i+1))
      (binaryGate true (result l i) f) := by
  funext x
  by_cases h : f x <;> simp [result,add,bit,h,binaryGate]
  omega

def Includes (l : List (Signal X)) (D : Set (Signal X)) := ∀ i, result l i ∈ D

private theorem row {f : Signal X} {l : List (Signal X)} {D : Set (Signal X)}
    (old : Gates src t D) (incl : Includes l D) (has : f ∈ D) (n : ℕ) :
    ∃ B, Gates src (t+2*n) B ∧ D ⊆ B ∧
      ∀ i ≤ n, result (f::l) i ∈ B := by
  induction n with
  | zero =>
    refine ⟨D,by simpa,Set.Subset.rfl,fun i hi => ?_⟩
    rw [show result (f::l) i = result l 0 by
      funext x; simp [result,Nat.eq_zero_of_le_zero hi]]
    exact incl 0
  | succ n ih =>
    obtain ⟨B,b,keep,prior⟩ := ih
    have first := Gates.join true b (keep (incl n)) (keep has)
    have second := Gates.join false first (Set.mem_insert_of_mem _ (keep (incl (n+1))))
      (Set.mem_insert _ _)
    rw [Nat.mul_succ,← Nat.add_assoc]
    refine ⟨_,second,fun _ h => Set.mem_insert_of_mem _ (Set.mem_insert_of_mem _ (keep h)),?_⟩
    intro i hi
    rcases Nat.eq_or_lt_of_le hi with eq|lt
    · rw [eq,add_one]
      exact Set.mem_insert _ _
    exact Set.mem_insert_of_mem _ (Set.mem_insert_of_mem _ (prior i (by omega)))

def budget (s n : ℕ) := n*(s+2*n)

theorem construct (l : List (Signal X))
    (constants : ∀ p : Prop, (fun _ => p) ∈ src) (small : ∀ f ∈ l, ∃ t ≤ s, Computes src t f) :
    ∃ D, ∃ u ≤ budget s l.length, Gates src u D ∧ Includes l D := by
  induction l with
  | nil => exact ⟨_,0,Nat.zero_le _,.start,fun i => constants (i ≤ 0)⟩
  | cons f l ih =>
    obtain ⟨A,u,ua,a,all⟩ := ih (fun g hg => small g (List.mem_cons_of_mem _ hg))
    obtain ⟨v,vb,B,b,has⟩ := small f List.mem_cons_self
    obtain ⟨_,c,ka,kb⟩ := append a b
    obtain ⟨_,r,_,inside⟩ := row c (l:=l) (fun i => ka (all i)) (kb has) (l.length+1)
    refine ⟨_,_,?_,r,fun i => ?_⟩
    · simp only [List.length_cons,budget] at *
      rw [Nat.succ_mul l.length]
      have more := Nat.mul_le_mul_left l.length
        (show s+2*l.length ≤ s+2*(l.length+1) by omega)
      omega
    by_cases h : i ≤ l.length + 1
    · exact inside i h
    have eq : result (f::l) i = (fun _ => False) := by
      funext x
      have k := limit (f::l) x
      simp only [List.length_cons] at k
      exact propext (iff_false_intro (show ¬i ≤ votes (f::l) x by omega))
    rw [eq]
    exact (show ∀ {n D}, Gates src n D → (fun _ => False) ∈ D by
      intro n D g
      induction g with
      | start => exact constants False
      | join _ _ _ _ h => exact Set.mem_insert_of_mem _ h) r

theorem separate [Fintype I] [Nonempty I] (x y : I → Graph V)
    (size : Fintype.card (I × I) < 2^d) (pos : 0 < K) (f : I → Voter V)
    (small : ∀ i, ∃ t ≤ s, Computes (inputs V) t (f i))
    (h : ∀ i j, K * score f (y j) + Fintype.card I < K * score f (x i)) :
    ∃ F, (∃ t ≤ budget s (steps K d), Computes (inputs V) t F) ∧
      (∀ i, F (x i)) ∧ ∀ j, ¬F (y j) := by
  obtain ⟨l,e,voters,good⟩ := amplify (x:=fun p => x p.1) (y:=fun p => y p.2)
    size pos (f:=f) (fun p => h _ _)
  obtain ⟨B,u,le,run,all⟩ := construct (src:=inputs V) (s:=s) l
      (fun p => .inl ⟨p,fun _ => Iff.rfl⟩) (fun g hg => by
    obtain ⟨i,rfl⟩ := voters g hg
    exact small i)
  obtain ⟨j,_,worst⟩ := univ.exists_max_image (fun j => votes l (y j)) univ_nonempty
  rw [e] at le
  refine ⟨result l (votes l (y j)+1),⟨u,le,B,run,all _⟩,?_,?_⟩
  · exact fun i => good (i,j)
  exact fun i => Nat.not_succ_le_self _ ∘ fun h => h.trans (worst i (mem_univ i))

end Knowing.Inversions.Votes
