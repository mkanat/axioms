import Knowing.WeightedHit

/-! # Conditioning on a dense set of cells and retaining independence bounds -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {X I : Type} [DecidableEq X] [Fintype X]
  {A J : Finset I} {w P : I → Finset X} {C : Finset X} {Q K R D d : ℕ}

def core (A : Finset I) (w : I → Finset X) (R D : ℕ) (C : Finset X) :=
  C.card ≤ D ∧ ∀ S : Finset X, S.card ≤ D →
    R^S.card * (part A w S).card ≤ R^C.card * (part A w C).card

theorem take_core (A : Finset I) (w : I → Finset X) (R D : ℕ) :
    ∃ C, core A w R D C := by
  let small := univ.filter (fun S : Finset X => S.card ≤ D)
  have ne : small.Nonempty := ⟨∅,by simp [small]⟩
  obtain ⟨C,mem,best⟩ := small.exists_max_image
    (fun S => R^S.card * (part A w S).card) ne
  exact ⟨C,(mem_filter.mp mem).2,fun S h => best S (mem_filter.mpr ⟨mem_univ _,h⟩)⟩

omit [Fintype X] in
theorem core.large (peak : core A w R D C) :
    A.card ≤ R^C.card * (part A w C).card := by
  simpa [part] using peak.2 ∅ (by simp)

omit [Fintype X] in
theorem core.live (peak : core A w R D C) (ne : A.Nonempty) : (part A w C).Nonempty :=
  card_pos.mp (Nat.pos_of_mul_pos_left ((card_pos.mpr ne).trans_le peak.large))

omit [Fintype X] in
theorem core.conditional (peak : core A w R D C) (pos : 0 < R)
    (fit : C.card + d ≤ D) : diffuse (part A w C) (fun i => w i \ C) R d := by
  intro T hT
  let B := part (part A w C) (fun i => w i \ C) T
  by_cases emp : B = ∅
  · simp [show part (part A w C) (fun i => w i \ C) T = ∅ from emp]
  obtain ⟨i,m⟩ := ne_empty_iff_nonempty.mp emp
  have t : T ⊆ w i \ C := (mem_filter.mp m).2
  have dis : Disjoint C T :=
    disjoint_left.mpr (fun _ hc ht => (mem_sdiff.mp (t ht)).2 hc)
  have sub : B ⊆ part A w (C ∪ T) := by
    intro j hj
    obtain ⟨u,v⟩ := mem_filter.mp hj
    obtain ⟨a,b⟩ := mem_filter.mp u
    exact mem_filter.mpr ⟨a,union_subset b (v.trans sdiff_subset)⟩
  have h := peak.2 (C ∪ T) ((card_union_le ..).trans (by omega))
  rw [card_union_of_disjoint dis,pow_add,mul_assoc] at h
  exact (Nat.mul_le_mul_left _ (card_le_card sub)).trans
    (Nat.le_of_mul_le_mul_left h (pow_pos pos _))

omit [Fintype X] in
theorem core.exception {M : ℕ} (peak : core A w R M C)
    (flat : diffuse J P Q D) (incl : A ⊆ J) (sub : ∀ i ∈ A, w i ⊆ P i)
    (scale : K*R ≤ Q) (pos : 0 < K) (lo : d ≤ C.card) (hi : C.card ≤ D) :
    K^d * A.card ≤ J.card := by
  have st : part A w C ⊆ part J P C := by
    intro i h
    obtain ⟨a,b⟩ := mem_filter.mp h
    exact mem_filter.mpr ⟨incl a,b.trans (sub _ a)⟩
  calc
    _ ≤ K^C.card * (R^C.card*(part A w C).card) :=
      Nat.mul_le_mul (Nat.pow_le_pow_right pos lo) peak.large
    _ = (K*R)^C.card * (part A w C).card := by rw [mul_pow,mul_assoc]
    _ ≤ Q^C.card * (part J P C).card := Nat.mul_le_mul (Nat.pow_le_pow_left scale _) (card_le_card st)
    _ ≤ _ := flat C hi

end Knowing.Packing.Local
