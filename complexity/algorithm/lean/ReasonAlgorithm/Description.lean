import ReasonAlgorithm.Actions

/-! Description budgets for fixed procedures. The listing convention and
the class of correct procedures stay fixed across all test sizes. -/
namespace ReasonAlgorithm.Description

/-- All binary listings of length at most the budget, including the empty one. -/
def listings : Nat → List (List Bool)
  | 0 => [[]]
  | l+1 => [] :: ((listings l).map (false :: ·) ++ (listings l).map (true :: ·))

theorem listing_length (s : List Bool) (l : Nat) :
    s ∈ listings l ↔ s.length ≤ l := by
  induction l generalizing s with
  | zero => simp [listings]
  | succ l ih =>
    cases s with
    | nil => simp [listings]
    | cons b s => cases b <;> simp [listings,ih]

theorem distinct (l : Nat) : (listings l).Nodup := by
  induction l with
  | zero => simp [listings]
  | succ l ih =>
    have prepend (b : Bool) : ((listings l).map (b :: ·)).Nodup := by
      unfold List.Nodup
      rw [List.pairwise_map]
      exact List.Pairwise.imp (fun h eq => h (List.cons.inj eq).2) ih
    rw [listings,List.nodup_cons,List.nodup_append]
    refine ⟨by simp,prepend false,prepend true,?_⟩
    intro a ha b hb
    obtain ⟨_,_,rfl⟩ := List.mem_map.mp ha
    obtain ⟨_,_,rfl⟩ := List.mem_map.mp hb
    simp

theorem listing_count (l : Nat) : (listings l).length + 1 = 2^(l+1) := by
  induction l with
  | zero => rfl
  | succ l ih =>
    simp only [listings,List.length_cons,List.length_append,List.length_map]
    rw [Nat.pow_succ _ (l+1)]
    omega

variable {P : Type} (meets : P → Nat → Prop)

/-- If the first candidate ever fails, a candidate in the tail must
meet all the tests up to any cutoff enlarged to include that failure. -/
theorem finite_uniform (ps : List P)
    (all : ∀ N : Nat, ∃ p ∈ ps, ∀ n ≤ N, meets p n) :
    ∃ p ∈ ps, ∀ n, meets p n := by
  classical
  induction ps with
  | nil => simpa using all 0
  | cons p ps ih =>
    by_cases good : ∀ n, meets p n
    · exact ⟨p,List.mem_cons_self,good⟩
    obtain ⟨j,bad⟩ := Classical.not_forall.mp good
    suffices ∃ q ∈ ps, ∀ n, meets q n by
      obtain ⟨q,mem,h⟩ := this
      exact ⟨q,List.mem_cons_of_mem p mem,h⟩
    apply ih
    intro N
    obtain ⟨q,mem,h⟩ := all (max N j)
    rcases List.mem_cons.mp mem with eq|tail
    · subst q
      exact False.elim (bad (h j (Nat.le_max_right N j)))
    · exact ⟨q,tail,fun n le => h n (Nat.le_trans le (Nat.le_max_left N j))⟩

/-- P ranges over procedures correct on the entire family. A listing may
be invalid. Each valid listing denotes the same procedure at every size. -/
def Fits (decode : List Bool → Option P) (l : Nat) (p : P) : Prop :=
  ∃ s, s.length ≤ l ∧ decode s = some p

theorem fixed_budget (decode : List Bool → Option P) (l : Nat) :
    (∀ N : Nat, ∃ p, Fits decode l p ∧ ∀ n ≤ N, meets p n) ↔
    ∃ p, Fits decode l p ∧ ∀ n, meets p n := by
  let ps := (listings l).filterMap decode
  have mem (p : P) : p ∈ ps ↔ Fits decode l p := by
    simp [ps,List.mem_filterMap,Fits,listing_length]
  constructor
  · intro h
    obtain ⟨p,hp,bound⟩ := finite_uniform meets ps (fun N => by
      obtain ⟨p,hp,bound⟩ := h N
      exact ⟨p,(mem p).mpr hp,bound⟩)
    exact ⟨p,(mem p).mp hp,bound⟩
  · rintro ⟨p,hp,bound⟩ N
    exact ⟨p,hp,fun n _ => bound n⟩

variable {Input : Type}

/-- Each input through n must have a run, and all of its permitted runs
must fit the given work limit. Correctness on the whole family is a
separate condition on the fixed competitors, independent of the cutoff. -/
def WorkThrough (size : Input → Nat) (runs : P → Input → Run → Prop)
    (f : Nat → Nat) (p : P) (n : Nat) :=
  ∀ x, size x ≤ n → (∃ h, runs p x h) ∧ ∀ h, runs p x h → h.work ≤ f n

theorem polynomial (decode : List Bool → Option P) (l K d : Nat)
    (size : Input → Nat) (runs : P → Input → Run → Prop) :
    (∀ N : Nat, ∃ p, Fits decode l p ∧
      ∀ n ≤ N, WorkThrough size runs (fun i => K*(i+1)^d) p n) ↔
    ∃ p, Fits decode l p ∧ ∀ n, WorkThrough size runs (fun i => K*(i+1)^d) p n :=
  fixed_budget _ decode l

/-- A finite obstruction need not be a single size bad for all listings. -/
theorem obstruction (decode : List Bool → Option P) (l : Nat)
    (bad : ∀ p, Fits decode l p → ∃ n, ¬meets p n) :
    ∃ N : Nat, ∀ p, Fits decode l p → ∃ n ≤ N, ¬meets p n := by
  classical
  apply Classical.byContradiction
  intro h
  have all (N : Nat) : ∃ p, Fits decode l p ∧ ∀ n ≤ N, meets p n := by
    obtain ⟨p,hp⟩ := Classical.not_forall.mp
      (show ¬ (∀ p, Fits decode l p → ∃ n ≤ N, ¬meets p n) from fun hN => h ⟨N,hN⟩)
    exact ⟨p,Classical.byContradiction fun no => hp fun ok => False.elim (no ok),
      fun n le => Classical.byContradiction fun no => hp fun _ => ⟨n,le,no⟩⟩
  obtain ⟨p,hp,good⟩ := (fixed_budget meets decode l).mp all
  obtain ⟨n,no⟩ := bad p hp
  exact no (good n)

end ReasonAlgorithm.Description

namespace ReasonAlgorithm.Description.Example

/-- A numerical counterexample about profiles. On successive special
sizes a different profile jumps to the next special size. -/
def tick : Nat → Nat
  | 0 => 1
  | i+1 => (i+2)*(tick i+1)^(i+1)

theorem advance (i : Nat) : tick i < tick (i+1) := by
  rw [tick]
  have p : tick i+1 ≤ (tick i+1)^(i+1) := by
    simpa using Nat.pow_le_pow_right (n:=tick i+1) (by omega) (show 1 ≤ i+1 by omega)
  apply Nat.lt_of_succ_le
  simpa using Nat.mul_le_mul (show 1 ≤ i+2 by omega) p

theorem grows {i j : Nat} (le : i ≤ j) : tick i ≤ tick j := by
  induction le with
  | refl => exact Nat.le_refl _
  | step _ ih => exact Nat.le_trans ih (Nat.le_of_lt (advance _))

def side (i : Nat) := decide (i%2 = 0)

noncomputable def cost (b : Bool) (n : Nat) : Nat := by
  classical
  exact if h : ∃ i, tick i = n ∧ side i = b then tick (h.choose+1) else 1

theorem spike (i : Nat) : cost (side i) (tick i) = tick (i+1) := by
  classical
  have ex : ∃ j, tick j = tick i ∧ side j = side i := ⟨i,rfl,rfl⟩
  have same := ex.choose_spec.1
  have eq : ex.choose = i := by
    rcases Nat.lt_trichotomy ex.choose i with lt|e|gt
    · have := Nat.lt_of_lt_of_le (advance _) (grows lt)
      omega
    · exact e
    · have := Nat.lt_of_lt_of_le (advance _) (grows gt)
      omega
  rw [cost,dite_eq_left ex,eq]

theorem endpoint (N : Nat) : ∃ b, ∀ n ≤ N, cost b n ≤ N+1 := by
  classical
  have cheap (b : Bool) (avoid : ∀ i, tick i ≤ N → N < tick (i+1) → side i ≠ b) :
      ∀ n ≤ N, cost b n ≤ N+1 := by
    intro n le
    unfold cost
    split
    · rename_i h
      obtain ⟨eq,matchSide⟩ := h.choose_spec
      have := avoid h.choose (by omega)
      exact Nat.le_trans (Nat.le_of_not_gt (fun gt => this gt matchSide)) (by omega)
    · omega
  by_cases ex : ∃ i, tick i ≤ N ∧ N < tick (i+1)
  · obtain ⟨i,l,r⟩ := ex
    refine ⟨!(side i),cheap _ ?_⟩
    intro j a b
    rcases Nat.lt_trichotomy i j with lt|e|gt
    · exact False.elim (Nat.not_le_of_lt r (Nat.le_trans (grows lt) a))
    · subst j; cases side i <;> decide
    · exact False.elim (Nat.not_le_of_lt b (Nat.le_trans (grows gt) l))
  · exact ⟨false,cheap _ (fun i l r => False.elim (ex ⟨i,l,r⟩))⟩

theorem no_polynomial (b : Bool) (K d : Nat) : ∃ n, K*(n+1)^d < cost b n := by
  let i := 2*(K+d) + if b then 0 else 1
  have eq : side i = b := by cases b <;> simp [side,i] <;> omega
  have big : K < i+2 := by unfold i; omega
  have deg : d ≤ i+1 := by unfold i; omega
  refine ⟨tick i,?_⟩
  rw [← eq,spike,tick]
  exact Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_right big (Nat.pow_pos (by omega)))
    (Nat.mul_le_mul (Nat.le_refl _) (Nat.pow_le_pow_right (by omega) deg))

end ReasonAlgorithm.Description.Example
