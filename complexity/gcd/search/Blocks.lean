import Near

/-! Counting the strict paths left after removing short reports and
nearby integer relations. The local codes need only distinguish early
two-helper runs in one interval. -/
namespace GCDHandoff
open Finset

def H (s : ℕ) := 3*2^s
def A (s : ℕ) := 2*(H s)^2
def selected (L N l s B : ℕ) : Finset Input :=
  (Ico L (N+1)).sigma fun q => hard q l \ nearExceptions q (A s) B

theorem population_selected {L N l s B : ℕ} (ab : A s≤B) (bl : B<L) :
    ∑ q ∈ Ico L (N+1), q.totient ≤
      (selected L N l s B).card + (N+1-L)*(allowance l+A s*(6*B)) := by
  have e (q : ℕ) (hq : q ∈ Ico L (N+1)) :
      q.totient ≤ (hard q l \ nearExceptions q (A s) B).card + (allowance l+A s*(6*B)) := by
    have p := close_count ab (bl.trans_le (mem_Ico.mp hq).1)
    have z : (hard q l).card ≤ (hard q l \ nearExceptions q (A s) B).card +
        (nearExceptions q (A s) B).card := card_le_card_sdiff_add_card
    have := count_hard q l
    omega
  have h := sum_le_sum e
  rw [sum_add_distrib,sum_const,smul_eq_mul,Nat.card_Ico] at h
  unfold selected
  rw [card_sigma]
  exact h

/-- Record of a pair of different thresholds from one block in the
same bin. The two local expressions use the same helper function. -/
structure PairCuts (p q s M D : ℕ) where
  r : Row
  w : Row
  rr : Local s r
  ww : Local s w
  u : ℚ
  v : ℚ
  x : ℚ
  y : ℚ
  us : |u|≤(2:ℚ)^M
  rx : atRatio r u v x = 0
  wy : atRatio w u v y = 0
  ry : atRatio r u v y ≠ 0
  wx : atRatio w u v x ≠ 0
  cx : |(p:ℚ)/q-x| * D ≤ 1
  cy : |(p:ℚ)/q-y| * D ≤ 1

variable {L N l s B M D K : ℕ}

def early {S : Finset Input} (tree : Indexed S) (M : ℕ) :=
  {i : S // (tree.run i).c = 2 ∧ (tree.run i).m ≤ M}

/-- After restricting to one bin and suppressing nonbranching reads,
index one cut per remaining read, including the final tie. Each has a
placement block number. No bound on their number is assumed here. -/
structure Blocks {S : Finset Input} (tree : Indexed S) (s M D K : ℕ) where
  bin : early tree M → Fin D
  code : early tree M → ℕ
  cuts : early tree M → ℕ
  last : ∀ i, code i < 2^(cuts i)
  unique : Function.Injective (fun i => (bin i,code i))
  block : ∀ i, Fin (cuts i) → Fin K
  pair : ∀ i j k, j ≠ k → block i j = block i k →
    PairCuts i.val.val.2 i.val.val.1 s M D

variable {tree : Indexed (selected L N l s B)}

theorem per_path (blocks : Blocks tree s M D K)
    (bl : B<L) (dp : 0<D) (lim : 4*(H s)^2*2^M*N ≤ B*D)
    (i : early tree M) : blocks.cuts i ≤ K := by
  obtain ⟨hq,hp⟩ := mem_sigma.mp i.val.property
  obtain ⟨ok,miss⟩ := mem_sdiff.mp hp
  obtain ⟨lo,hi⟩ := mem_Ico.mp hq
  have pq := mem_range.mp (mem_filter.mp (mem_sdiff.mp ok).1).1
  have f : Function.Injective (blocks.block i) := by
    intro j k eq
    by_contra diff
    let a := blocks.pair i j k diff eq
    exact miss (two_cuts pq (bl.trans_le lo) dp
      ((Nat.mul_le_mul_left _ (Nat.le_of_lt_succ hi)).trans lim)
      a.rr a.ww a.us a.rx a.wy a.ry a.wx a.cx a.cy)
  simpa using Fintype.card_le_of_injective (blocks.block i) f

theorem concurrent {d T : ℕ} (blocks : Blocks tree s M D K)
    (bl : B<L) (dp : 0<D) (lim : 4*(H s)^2*2^M*N ≤ B*D)
    (ab : A s≤B) (large : 6<L) (deep : 3*2^T<L)
    (many : 2^d + D*2^K + (N+1-L)*(allowance l+A s*(6*B)) <
      ∑ q ∈ Ico L (N+1), q.totient) :
    ∃ i, let r := tree.run i
         d < r.reads ∧ T < r.m ∧ 2 ≤ r.c ∧ (r.c = 2 → M < r.m ∧ l < r.j) := by
  classical
  let S := selected L N l s B
  have enough : 2^d+D*2^K < S.card :=
    Nat.lt_of_add_lt_add_right (many.trans_le (population_selected ab bl))
  let E := early tree M
  let localCode : E → Fin D × Fin (2^K) := fun i => (blocks.bin i, ⟨blocks.code i,
    (blocks.last i).trans_le (Nat.pow_le_pow_right (by decide) (per_path blocks bl dp lim i))⟩)
  have linj : Function.Injective localCode := by
    intro i j h
    exact blocks.unique (congrArg (fun a => (a.1,a.2.val)) h)
  suffices ∃ i, d < (tree.run i).reads ∧
      ¬((tree.run i).c = 2 ∧ (tree.run i).m ≤ M) by
    obtain ⟨i,r,late⟩ := this
    obtain ⟨hq,hp⟩ := mem_sigma.mp i.property
    have a := (mem_Ico.mp hq).1
    obtain ⟨m,c,j⟩ := placement_price (mem_sdiff.mp hp).1
      (large.trans_le a) (deep.trans_le a) (tree.run i)
    exact ⟨i,r,m,c,fun e => ⟨lt_of_not_ge (fun h => late ⟨e,h⟩),j e⟩⟩
  by_contra! all
  let f : S → Fin (2^d) ⊕ (Fin D × Fin (2^K)) := fun i =>
    if h : d < (tree.run i).reads then .inr (localCode ⟨i,all i h⟩)
    else .inl ⟨tree.code i,(tree.endAt i).trans_le
      (Nat.pow_le_pow_right (by decide) (le_of_not_gt h))⟩
  have finj : Function.Injective f := by
    intro i j h
    unfold f at h
    split_ifs at h
    · exact congrArg Subtype.val (linj (Sum.inr.inj h))
    · exact tree.distinct (congrArg Fin.val (Sum.inl.inj h))
  have bound := Fintype.card_le_of_injective f finj
  rw [Fintype.card_coe,Fintype.card_sum,Fintype.card_prod,Fintype.card_fin,
      Fintype.card_fin,Fintype.card_fin] at bound
  exact enough.not_ge bound

end GCDHandoff
