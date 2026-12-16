import Knowing.AdviceDescent

/-! # A certificate supplies only positive facts from the preceding arity -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

open Patterns
variable {X : Type} {R T : Rules X} {Y U b D : Finset X} {h s B : ℕ}

/-- A local table can omit exclusions. It must include at least
one for each h-subset. Every entry needs a positive certificate. -/
structure Table (R : Rules X) (h : ℕ) (Y : Finset X) (T : Rules X) : Prop where
  valid : T ⊆ R
  inside : ∀ p ∈ T, p.1.card = h ∧ p.1 ⊆ Y ∧ p.2 ⊆ p.1
  cover : ∀ U ⊆ Y, U.card = h → ∃ b ⊆ U, (U,b) ∈ T

def full (R : Rules X) (Y : Finset X) :=
  R.filter fun p => p.1 ⊆ Y ∧ p.2 ⊆ p.1

theorem full_table (ok : Covers R h) (same : Uniform R h) (Y : Finset X) :
    Table R h Y (full R Y) where
  valid := filter_subset ..
  inside := fun p hp => ⟨same _ (mem_filter.mp hp).1,(mem_filter.mp hp).2⟩
  cover U sub size := by
    obtain ⟨b,small,m⟩ := ok _ size
    exact ⟨b,small,mem_filter.mpr ⟨m,sub,small⟩⟩

theorem full_answers (R : Rules X) (Y : Finset X) : answers (full R Y) Y = answers R Y := by
  ext z
  simp only [answers,mem_filter]
  constructor
  · rintro ⟨sub,legal⟩
    refine ⟨sub,fun p hp inY eq => ?_⟩
    apply legal p _ inY eq
    exact mem_filter.mpr ⟨hp,inY,by rw [← eq]; exact inter_subset_left⟩
  exact fun ⟨sub,legal⟩ => ⟨sub,fun p m => legal p (mem_filter.mp m).1⟩

theorem more_answers (sub : T ⊆ R) (Y : Finset X) :
    answers R Y ⊆ answers T Y := by
  intro z hz
  obtain ⟨a,b⟩ := mem_filter.mp hz
  exact mem_filter.mpr ⟨a,fun p m => b p (sub m)⟩

/-- Verification may enumerate legal prefixes of the named table
even if some valid exclusions have been omitted. -/
theorem Table.width (t : Table R h Y T) (sub : U ⊆ Y) :
    (answers T U).card ≤ (U.card+1)^h := by
  apply (card_le_card_shatterer _).trans
  apply le_trans _ (small_bound U h)
  exact card_le_card (shattered U (Nat.le_succ h) fun V m => t.cover V (m.trans sub))

theorem Table.size (t : Table R h Y T) : T.card ≤ (Y.card+1)^h * 2^h := by
  let S := (small Y h).filter fun u => u.card = h
  let entries := fun u : Finset X => u.powerset.image (fun b => (u,b))
  have inc : T ⊆ S.biUnion entries := by
    rintro ⟨U,b⟩ m
    obtain ⟨sz,sub,smallB⟩ := t.inside _ m
    exact mem_biUnion.mpr ⟨U,mem_filter.mpr ⟨mem_small.mpr ⟨sub,sz.le⟩,sz⟩,
      mem_image.mpr ⟨b,mem_powerset.mpr smallB,rfl⟩⟩
  have one (U) (m : U ∈ S) : (entries U).card ≤ 2^h :=
    card_image_le.trans (by rw [card_powerset,(mem_filter.mp m).2])
  exact ((card_le_card inc).trans (card_biUnion_le_card_mul _ _ _ one)).trans
    (Nat.mul_le_mul_right _ ((card_filter_le ..).trans (small_bound Y h)))

def Impossible (T : Rules X) (L : Label X) (U b D : Finset X) :=
  ∀ z ∈ answers T (U ∪ L.1 ∪ D), U ∩ z = b → ¬Agrees L.1 z L.2

theorem impossible_iff {L : Label X} :
    Impossible T L U b D ↔ ¬Extends T L.2 U b L.1 D := by
  constructor
  · rintro no ⟨z,legal,word,ok⟩
    apply no _ (restrict_word legal (Subset.refl _))
    · rw [← inter_assoc,inter_eq_left.mpr (show U ⊆ U ∪ L.1 ∪ D by grind),word]
    intro x hx
    simpa [hx] using ok _ hx
  rintro no z hz word ok
  exact no ⟨z,(mem_filter.mp hz).2,word,ok⟩

variable [Fintype X]

/-- Membership is a collection of bounded positive checks. There
is no call to an oracle for nonmembership in R. -/
def certify (R : Rules X) (h s B : ℕ) (L : Label X) : Rules X :=
  univ.filter fun p => p.1.card = s ∧ p.2 ⊆ p.1 ∧
    ∃ (D : Finset X) (T : Rules X), D.card ≤ B ∧
      Table R h (p.1 ∪ L.1 ∪ D) T ∧ Impossible T L p.1 p.2 D

theorem certify_eq (ok : Covers R h) (same : Uniform R h) (s B : ℕ) (L : Label X) :
    certify R h s B L = descend R s B L := by
  ext ⟨U,b⟩
  simp only [certify,mem_filter,mem_univ,true_and,mem_descend]
  constructor
  · rintro ⟨sz,sub,D,T,hd,t,none⟩
    refine ⟨sz,sub,D,hd,impossible_iff.mp ?_⟩
    exact fun z m => none z (more_answers t.valid _ m)
  rintro ⟨sz,sub,D,hd,no⟩
  refine ⟨sz,sub,D,_,hd,full_table ok same _,?_⟩
  unfold Impossible
  rw [full_answers]
  exact impossible_iff.mpr no


omit [Fintype X] in
theorem more_options (inc : T ⊆ R) (U : Finset X) (x : X) (p : Prop) :
    options R U x p ⊆ options T U x p :=
  fun _ hz => mem_options.mpr
    ⟨more_answers inc _ (mem_options.mp hz).1,(mem_options.mp hz).2⟩

omit [Fintype X] in
theorem full_side (R : Rules X) (U : Finset X) (x : X) (p : Prop) :
    side (full R (insert x U)) U x p = side R U x p := by
  unfold side options
  rw [full_answers]

variable {J : Type} [Fintype J]

/-- Give one local table per row, using only exclusions with
positive evidence. The verifier computes the votes itself. -/
def CertVotes (R : Rules X) (h r : ℕ) (A : J → Label X) (u : J → Bool) (x : X) (b : Prop) :=
  ∃ T : J → Rules X, (∀ j, Table R h (insert x (A j).1) (T j)) ∧
    count (fun j => u j = true) <
      2*count (fun j => u j = true ∧ Vote (T j) r (A j) x b)

omit [Fintype X] in
theorem certVotes_iff (ok : Covers R h) (same : Uniform R h)
    (r : ℕ) (A : J → Label X) (u : J → Bool) (x : X) (b : Prop) :
    CertVotes R h r A u x b ↔ Accept R r A u x b := by
  constructor
  · rintro ⟨T,legal,t⟩
    refine t.trans_le (Nat.mul_le_mul_left _ (count_mono fun j g => ⟨g.1,?_⟩))
    have v := g.2
    unfold Vote at v ⊢
    split
    · next hx => rwa [ite_eq_left hx] at v
    next hx =>
      rw [ite_eq_right hx] at v
      refine le_trans (Nat.mul_le_mul_left _ (card_le_card ?_)) v
      exact more_options (legal j).valid _ _ _
  intro a
  refine ⟨fun j => full R (insert x (A j).1),fun _ => full_table ok same _,?_⟩
  simpa only [Accept,Vote,full_side] using a

end Knowing.Advice
