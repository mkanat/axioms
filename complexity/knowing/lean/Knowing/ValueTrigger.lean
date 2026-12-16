import Knowing.ConditionalCore

/-! # Short triggers for real thresholds that vary from input to input -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

abbrev Value (X : Type) := Finset X → ℝ
def cut {X : Type} (f : Value X) (y : ℝ) : Test X := fun W => y ≤ f W

def thin {X : Type} (t : ℕ) (f : Value X) :=
  Monotone f ∧ ∀ W, ∃ T ⊆ W, T.card ≤ t ∧ f W ≤ f T

variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I] {D Q K h t : ℕ}
    {A J : Finset I} {P w : I → Finset X} {C : Finset X} {e : ℝ}
    {f : Value X} {y : I → ℝ}

omit [DecidableEq X] [Fintype X] [Fintype I] in
theorem cut_mono (mon : Monotone f) (a : ℝ) : Monotone (cut f a) :=
  fun _ _ sub le => le_trans le (mon sub)

omit [DecidableEq X] [Fintype X] [Fintype I] in
theorem thin.cut (good : thin t f) (a : ℝ) : narrow t (cut f a) := by
  refine ⟨cut_mono good.1 _,fun W h => ?_⟩
  obtain ⟨T,sub,size,attain⟩ := good.2 W
  exact ⟨T,sub,size,le_trans h attain⟩

theorem core_trigger (a : Noise (D+1)) (mon : Monotone f)
    (peak : core A w a.R (D+D) C) (ne : A.Nonempty)
    (size : ∀ i ∈ A, (w i).card ≤ D) (e0 : 0 ≤ e)
    (good : ∀ i ∈ A, force a.p h e (cut f (y i)) (w i)) :
    ∃ i ∈ A, C ⊆ w i ∧ force a.p (h+1) (e+a.eps) (cut f (y i)) C := by
  let B := part A w C
  have live : B.Nonempty := peak.live ne
  obtain ⟨i,hi,low⟩ := B.exists_min_image y live
  obtain ⟨m,s⟩ := mem_filter.mp hi
  have fit := (card_le_card s).trans (size i m)
  let r j := w j \ C
  have law : diffuse B r a.R D := peak.conditional a.scale (by omega)
  have width (j) (u : j ∈ B) : (r j).card ≤ D :=
    (card_le_card sdiff_subset).trans (size _ (mem_filter.mp u).1)
  refine ⟨i,m,s,add_noise a e0 _ (weighted_hit a live width law) ?_⟩
  rintro Y ⟨j,b,v⟩
  have st : w j ⊆ C ∪ Y := by
    intro z hz
    by_cases hc : z ∈ C
    · exact mem_union_left _ hc
    exact mem_union_right _ (v (mem_sdiff.mpr ⟨hz,hc⟩))
  exact extend_force a.pos.le a.one (good j (mem_filter.mp b).1)
    (fun _ high => (low j b).trans (le_trans high (mon (union_subset_union st Subset.rfl))))

theorem rare_values (a : Noise (D+1)) (mon : Monotone f)
    (flat : diffuse J P Q D) (scale : K*a.R ≤ Q) (pos : 0 < K)
    (incl : A ⊆ J) (e0 : 0 ≤ e)
    (key : ∀ i ∈ A, hasKey a.p h e D (cut f (y i)) (P i))
    (no : ∀ i ∈ A, ¬hasKey a.p (h+1) (e+a.eps) t (cut f (y i)) (P i)) :
    K^(t+1) * A.card ≤ J.card := by
  by_cases empty : A = ∅
  · simp [empty]
  have pick (i) : ∃ W : Finset X, i ∈ A →
      W ⊆ P i ∧ W.card ≤ D ∧ force a.p h e (cut f (y i)) W := by
    by_cases m : i ∈ A
    · obtain ⟨W,s,c,r⟩ := key i m
      exact ⟨W,fun _ => ⟨s,c,r⟩⟩
    exact ⟨∅,fun h => (m h).elim⟩
  choose w aux using pick
  obtain ⟨C,best⟩ := take_core A w a.R (D+D)
  obtain ⟨i,m,s,hit⟩ := core_trigger a mon best (ne_empty_iff_nonempty.mp empty)
    (fun j u => (aux j u).2.1) e0 (fun j u => (aux j u).2.2)
  have lower : t < C.card :=
    lt_of_not_ge fun le => no i m ⟨C,s.trans (aux i m).1,le,hit⟩
  exact best.exception flat incl (fun j u => (aux j u).1) scale pos lower
    ((card_le_card s).trans (aux i m).2.1)

end Knowing.Packing.Local
