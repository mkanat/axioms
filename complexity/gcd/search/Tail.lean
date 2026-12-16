import Residues
import Population

/-! The same input must pay for its reads, its first isolating tie,
and any placements still needed to display the common measure. -/
namespace GCDHandoff
open GCDAffine GCDPopulation Finset

/-- Data of a nonconstant tie after clearing the common dyadic scale. -/
structure Cut (p q m : ℕ) where
  S : Set ℤ
  draw : Slopes m S
  a : ℤ
  b : ℤ
  c : ℤ
  k : ℤ
  e : ℤ
  offset : ℤ
  sa : a∈S
  sb : b∈S
  sc : c∈S
  scale : k=1 ∨ k=2
  side : e=1 ∨ e= -1
  iso : k*(a-b)+e*(a-c) ≠ 0
  tie : (k*(a-b)+e*(a-c))*p+offset*q=0

/-- Replay the last placement and the continuation from the same free
coordinate. We even allow suffixes to retain discarded marks. -/
structure Replay (p q l : ℕ) where
  Z : ℚ
  h : ℕ
  j : ℕ
  S : Set Row
  T : Set Row
  before : Draw 1 h S
  after : Draw (l+1) j T
  x : Row
  y : Row
  z : Row
  k : ℤ
  e : ℤ
  X : Row
  Y : Row
  sx : x∈S
  sy : y∈S
  sz : z∈S
  scale : k=1 ∨ k=2
  side : e=1 ∨ e= -1
  tie : value (query k e x y z) p q Z = 0
  iso : let r := query k e x y z
        r.1≠0 ∨ r.2.2≠0
  tx : X∈T
  ty : Y∈T
  unit : value X p q Z - value Y p q Z = 2^j

theorem replay_short {p q l : ℕ} (cop : p.Coprime q) (big : 6<q) (r : Replay p q l) :
    Short p q l :=
  report r.before r.sx r.sy r.sz r.scale r.side cop big r.tie r.iso r.after r.tx r.ty r.unit

/-- m placements through the isolating read, j after. With at most one
helper the live slopes are those of at most one placement. -/
structure Run (p q : ℕ) where
  reads : ℕ
  m : ℕ
  j : ℕ
  c : ℕ
  cut : Cut p q (if c < 2 then min m 1 else m)
  replay : c = 2 → Replay p q j

theorem placement_price {p q l M : ℕ} (member : p ∈ hard q l) (large : 6<q)
    (deep : 3*2^M < q) (r : Run p q) :
    M < r.m ∧ 2 ≤ r.c ∧ (r.c = 2 → l < r.j) := by
  have cop := (mem_filter.mp (mem_sdiff.mp member).1).2.symm
  have t := r.cut
  have bound := tie_cost t.draw t.sa t.sb t.sc t.scale t.side cop t.iso t.tie
  split at bound
  · have le := Nat.pow_le_pow_right (by decide : 0<2) (min_le_right r.m 1)
    omega
  · rename_i hi
    refine ⟨?_,by omega,?_⟩
    · by_contra! h
      have := Nat.pow_le_pow_right (by decide : 0<2) h
      omega
    · intro h
      by_contra! low
      exact excludes member (mono (replay_short cop large (r.replay h)) low)

abbrev Input := Σ _ : ℕ, ℕ
def group (L N l : ℕ) : Finset Input := (Ico L (N+1)).sigma fun q => hard q l

theorem population (L N l : ℕ) :
    ∑ q ∈ Ico L (N+1), q.totient ≤ (group L N l).card + (N+1-L)*allowance l := by
  have le := sum_le_sum (s:=Ico L (N+1)) (fun q _ => count_hard q l)
  rw [sum_add_distrib,sum_const,smul_eq_mul,Nat.card_Ico] at le
  unfold group
  rw [card_sigma]
  exact le

/-- Start at 1 and append binary strict answers until the first isolated
tie. Distinct isolated inputs cannot have the same string. -/
structure Indexed (s : Finset Input) where
  run : ∀ i : s, Run i.val.2 i.val.1
  code : s → ℕ
  distinct : Function.Injective code
  pos : ∀ i, 0<code i
  endAt : ∀ i, code i < 2^(run i).reads

theorem deep_read {s : Finset Input} {d : ℕ} (many : 2^d ≤ s.card) (tree : Indexed s) :
    ∃ i, d < (tree.run i).reads := by
  by_contra! h
  let f : s → ↥(Ico 1 (2^d)) := fun i =>
    ⟨tree.code i,mem_Ico.mpr ⟨tree.pos i,(tree.endAt i).trans_le
      (Nat.pow_le_pow_right (by decide) (h i))⟩⟩
  have inj : Function.Injective f := fun _ _ eq => tree.distinct (congrArg Subtype.val eq)
  have lt := Fintype.card_le_of_injective f inj
  rw [Fintype.card_coe,Fintype.card_coe,Nat.card_Ico] at lt
  have nz : 0<(2:ℕ)^d := by positivity
  omega

theorem joint_cost {L N l d M : ℕ} (large : 6<L) (deep : 3*2^M<L)
    (many : 2^d + (N+1-L)*allowance l ≤ ∑ q ∈ Ico L (N+1), q.totient)
    (tree : Indexed (group L N l)) :
    ∃ i, let r := tree.run i
         d < r.reads ∧ M < r.m ∧ 2 ≤ r.c ∧ (r.c = 2 → l < r.j) := by
  have enough := Nat.le_of_add_le_add_right (many.trans (population _ _ _))
  obtain ⟨i,read⟩ := deep_read enough tree
  obtain ⟨q,hp⟩ := mem_sigma.mp i.property
  have ge := (mem_Ico.mp q).1
  exact ⟨i,read,placement_price hp (large.trans_le ge) (deep.trans_le ge) (tree.run i)⟩

def work {p q : ℕ} (r : Run p q) := r.reads + 2*(r.m+r.j) + r.c

theorem finite_any (tree : Indexed (group (12288+1) 16384 0)) :
    ∃ i, 55 ≤ work (tree.run i) := by
  obtain ⟨i,h⟩ := joint_cost (M:=12) (d:=25) (by decide) (by decide)
    (by rw [tail_size,allowance_small.1];decide) tree
  refine ⟨i,?_⟩
  dsimp [work] at *
  omega

theorem finite_two (tree : Indexed (group (12288+1) 16384 3))
    (cap : ∀ i, (tree.run i).c ≤ 2) :
    ∃ i, 61 ≤ work (tree.run i) := by
  obtain ⟨i,h⟩ := joint_cost (M:=12) (d:=24) (by decide) (by decide)
    (by rw [tail_size,allowance_small.2.2.2];decide) tree
  refine ⟨i,?_⟩
  specialize cap i
  dsimp [work] at *
  omega

end GCDHandoff
