import Knowing.ProofBlock

/-! # Replacing a signed copy in order, including the leaves used by each replacement -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

variable {V I : Type} [DecidableEq V] {ρ : V → ℕ} {F : I → Line V}
    {path : ℕ → V} {edge : ℕ → List I} {s : List I} {S : Line V}
    {n a b h : ℕ}

def stepLine (path : ℕ → V) (i : ℕ) : Line V :=
  {(path i,false),(path (i+1),true)}

structure Cycle (ρ : V → ℕ) (F : I → Line V)
    (path : ℕ → V) (edge : ℕ → List I) (n h : ℕ) : Prop where
  back : path n = path 0
  rise : ∀ i, 0 < i → i < n → ρ (path i) < ρ (path (i+1))
  finish : ∀ i, 0 < i → i < n → ρ (path i) < ρ (path 0)
  arcs : ∀ i < n, Tree ρ F (edge i) (stepLine path i)
  lengths : ∀ i < n, (edge i).length ≤ h

/-- The ordered way to move a positive literal from a to b. In
particular choosing b = n returns to the representative. -/
theorem Cycle.advance (c : Cycle ρ F path edge n h) (start : 0 < a)
    (le : a ≤ b) (stop : b ≤ n) (size : S.card ≤ 2)
    (late : ∀ i, a ≤ i → i < b → Earlier ρ (path i,true) S)
    (p : Tree ρ F s (insert (path a,true) S)) :
    ∃ t, Tree ρ F t (insert (path b,true) S) ∧
      t.length ≤ s.length + (b-a)*h ∧
      ∀ k, k ∈ t ↔ k ∈ s ∨ ∃ i, a ≤ i ∧ i < b ∧ k ∈ edge i := by
  induction b, le using Nat.le_induction with
  | base =>
    refine ⟨s,p,by simp,?_⟩
    intro k
    simp
    intro _ h1 h2
    exact (not_lt.mpr h1 h2).elim
  | succ i lo ih =>
    obtain ⟨t,q,len,mem⟩ := ih (by omega) (fun j hj hj' => late j hj (by omega))
    have left := late i lo (by omega)
    have right : Earlier ρ (path i,true) {(path (i+1),true)} := by
      simpa [Earlier] using c.rise i (by omega) stop
    have sz : (S ∪ {(path (i+1),true)}).card ≤ 4 :=
      (card_union_le ..).trans (by simp; omega)
    refine ⟨t ++ edge i,?_,?_,?_⟩
    · simpa [union_comm] using Tree.step (path i,true) q (c.arcs i stop) left right sz
    · rw [List.length_append,show (i+1-a) = i-a+1 by omega,add_mul,one_mul]
      have := c.lengths i stop
      omega
    intro k
    rw [List.mem_append,mem]
    constructor
    · rintro (u|v)
      · rcases u with old|⟨j,x,y,z⟩
        · exact .inl old
        exact .inr ⟨j,x,by omega,z⟩
      exact .inr ⟨i,lo,by omega,v⟩
    rintro (old|⟨j,x,y,z⟩)
    · exact .inl (.inl old)
    rcases lt_or_eq_of_le (Nat.le_of_lt_succ y) with lt|rfl
    · exact .inl (.inr ⟨j,x,lt,z⟩)
    exact .inr z

theorem Cycle.negative (c : Cycle ρ F path edge n h) (pos : 0 < b)
    (inside : b < n) (size : S.card ≤ 2) (late : Earlier ρ (path b,false) S)
    (p : Tree ρ F s (insert (path b,false) S)) :
    ∃ t, Tree ρ F t (insert (path 0,false) S) ∧
      t.length ≤ s.length + b*h ∧
      ∀ k, k ∈ t ↔ k ∈ s ∨ ∃ i < b, k ∈ edge i := by
  have first : Tree ρ F (edge 0) {(path 1,true),(path 0,false)} := by
    simpa [stepLine,pair_comm] using c.arcs 0 (by omega)
  have later (i) (pos : 0 < i) (lt : i < n) :
      Earlier ρ (path i,true) {(path 0,false)} := by
    simpa [Earlier] using c.finish i pos lt
  obtain ⟨t,q,cost,mem⟩ := c.advance (by decide) pos inside.le (by simp)
    (fun i hi hi' => later i hi (by omega)) first
  have sz : (S ∪ {(path 0,false)}).card ≤ 4 := (card_union_le ..).trans (by simp; omega)
  refine ⟨s ++ t,?_,?_,?_⟩
  · simpa [union_comm] using Tree.step (path b,false) p q late (later b pos inside) sz
  · rw [List.length_append]
    change t.length ≤ (edge 0).length + (b-1)*h at cost
    have := c.lengths 0 (by omega)
    have eq := congrArg (· * h) (show b-1+1 = b by omega)
    rw [add_mul,one_mul] at eq
    omega
  intro k
  rw [List.mem_append,mem]
  refine or_congr Iff.rfl ⟨?_,?_⟩
  · rintro (e|⟨i,_,lo,ok⟩)
    · exact ⟨0,pos,e⟩
    exact ⟨i,lo,ok⟩
  rintro ⟨i,lo,ok⟩
  by_cases hi : i = 0
  · exact .inl (hi ▸ ok)
  exact .inr ⟨i,by omega,lo,ok⟩

end Knowing.ProofCut
