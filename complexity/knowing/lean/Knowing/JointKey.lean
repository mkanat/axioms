import Knowing.ShortForce

/-! # Compressing a conjunction in logarithmically many rounds -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset

variable {X E I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {D q K d t h : ℕ} {P : I → Finset X} {f : E → Test X} {S T : Finset E}

def allTrue (f : E → Test X) (S : Finset E) : Test X := fun x => ∀ i ∈ S, f i x

omit [Fintype X] [Fintype I] [DecidableEq X] in
theorem all_mono (good : ∀ i, narrow t (f i)) (S : Finset E) :
    Monotone (allTrue f S) := fun _ _ sub ok i hi => (good i).1 sub (ok i hi)

omit [Fintype X] [Fintype I] [DecidableEq X] in
theorem single (good : ∀ i, narrow t (f i)) (small : S.card ≤ 1) :
    narrow t (allTrue f S) := by
  refine ⟨all_mono good _,?_⟩
  intro W yes
  by_cases emp : S = ∅
  · exact ⟨∅,empty_subset _,by simp,by simp [allTrue,emp]⟩
  obtain ⟨i,hi⟩ := ne_empty_iff_nonempty.mp emp
  obtain ⟨A,sub,le,ok⟩ := (good i).2 W (yes i hi)
  exact ⟨A,sub,le,fun j hj => (card_le_one.mp small _ hi _ hj) ▸ ok⟩

omit [Fintype X] [Fintype I] in
theorem halve_edges (S : Finset E) (cap : S.card ≤ 2^(h+1)) :
    ∃ U V, U ∪ V = S ∧ U.card ≤ 2^h ∧ V.card ≤ 2^h := by
  obtain ⟨U,sub,eq⟩ := exists_subset_card_eq (min_le_left S.card (2^h))
  refine ⟨U,S \ U,union_sdiff_of_subset sub,eq.trans_le (min_le_right ..),?_⟩
  rw [card_sdiff_of_subset sub,eq]
  rw [pow_succ] at cap
  omega

omit [Fintype I] in
theorem join_keys {p e : ℝ} {W : Finset X} (p0 : 0 ≤ p) (p1 : p ≤ 1)
    (good : ∀ i, narrow t (f i)) (twice : 2*d ≤ D)
    (a : hasKey p h e d (allTrue f S) W) (b : hasKey p h e d (allTrue f T) W) :
    hasKey p h (e+e) D (allTrue f (S ∪ T)) W := by
  obtain ⟨A,sa,ca,ha⟩ := a
  obtain ⟨B,sb,cb,hb⟩ := b
  refine ⟨A ∪ B,union_subset sa sb,(card_union_le ..).trans (by omega),?_⟩
  obtain ⟨u,v,_⟩ := rate_le p0 p1 h
  apply le_trans _ (add_le_add ha hb)
  refine le_trans (bernProb_mono u v ?_) (bernProb_or_le _ u v
    (fun Y => ¬allTrue f S (A ∪ Y)) (fun Y => ¬allTrue f T (B ∪ Y)))
  intro Y _ no
  by_contra! h
  apply no
  intro i hi
  rcases mem_union.mp hi with left|right
  · exact (good i).1 (union_subset_union subset_union_left Subset.rfl) (h.1 i left)
  exact (good i).1 (union_subset_union subset_union_right Subset.rfl) (h.2 i right)

theorem joint (a : Noise D) (flat : Flat P q D) (scale : K*a.R ≤ q) (pos : 0 < K)
    (good : ∀ i, narrow t (f i)) (le : t ≤ d) (twice : 2*d ≤ D)
    (S : Finset E) (h : ℕ) (cap : S.card ≤ 2^h) :
    ∃ A : Finset I, K^d * A.card ≤ 3^h * loss I ∧
      ∀ i, i ∉ A → allTrue f S (P i) →
        hasKey a.p h ((3:ℝ)^h*a.eps) d (allTrue f S) (P i) := by
  induction h generalizing S with
  | zero =>
    have r := a.tiny
    exact ⟨∅,by simp,fun _ _ h => (single good (by simpa using cap)).key le (by positivity) h⟩
  | succ h ih =>
    obtain ⟨U,V,rfl,u,v⟩ := halve_edges S cap
    obtain ⟨A,bA,kA⟩ := ih U u
    obtain ⟨B,bB,kB⟩ := ih V v
    let e := (3:ℝ)^h*a.eps
    have posE := a.tiny
    have e0 : 0 ≤ e+e := by unfold e; positivity
    obtain ⟨C,bC,kC⟩ := shorten a flat scale pos (all_mono good (U ∪ V)) e0 d h
    refine ⟨A ∪ B ∪ C,?_,?_⟩
    · have count : (A ∪ B ∪ C).card ≤ A.card+B.card+C.card :=
        (card_union_le ..).trans (Nat.add_le_add_right (card_union_le ..) _)
      apply (Nat.mul_le_mul_left _ count).trans
      rw [mul_add,mul_add,pow_succ]
      have lo : loss I ≤ 3^h * loss I := Nat.le_mul_of_pos_left _ (by positivity)
      linarith only [bA,bB,bC,lo]
    intro i avoid yes
    simp only [mem_union,not_or] at avoid
    have left := kA i avoid.1.1 (fun j m => yes j (mem_union_left _ m))
    have right := kB i avoid.1.2 (fun j m => yes j (mem_union_right _ m))
    obtain ⟨W,sub,sm,bnd⟩ := kC i avoid.2 (join_keys a.pos.le a.one good twice left right)
    refine ⟨W,sub,sm,le_trans bnd ?_⟩
    have high : a.eps ≤ e := le_mul_of_one_le_left posE.le (one_le_pow₀ (by norm_num))
    rw [pow_succ]
    unfold e at *
    linarith

end Knowing.Packing.Smaller
