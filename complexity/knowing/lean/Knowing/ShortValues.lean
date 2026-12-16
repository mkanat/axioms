import Knowing.LengthTail

/-! # Averaging the length of the shortest trigger for each threshold -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {D Q K t : ℕ} {J : Finset I} {P : I → Finset X} {f : Value X}

def sufficient (a : Noise (D+1)) (f : Value X) (W : Finset X) (T : Finset X) :=
  T ⊆ W ∧ T.card ≤ D ∧ force a.p 1 a.eps (cut f (f W)) T

omit [Fintype I] in
theorem shortest (a : Noise (D+1)) (good : thin t f) (width : t ≤ D) (W : Finset X) :
    ∃ T, sufficient a f W T ∧ ∀ U, sufficient a f W U → T.card ≤ U.card := by
  let H := univ.filter (sufficient a f W)
  have ne : H.Nonempty := by
    obtain ⟨T,s,c,hit⟩ := (good.cut (f W)).key width a.tiny.le (p:=a.p) (h:=1) (W:=W) le_rfl
    exact ⟨T,mem_filter.mpr ⟨mem_univ _,s,c,hit⟩⟩
  obtain ⟨T,ht,low⟩ := H.exists_min_image card ne
  exact ⟨T,(mem_filter.mp ht).2,fun U hu => low U (mem_filter.mpr ⟨mem_univ _,hu⟩)⟩

theorem average (a : Noise (D+1)) (good : thin t f) (width : t ≤ D)
    (flat : diffuse J P Q D) (scale : K*a.R ≤ Q) (big : 2 ≤ K) :
    ∃ T : I → Finset X, (∀ i, sufficient a f (P i) (T i)) ∧
      K*(∑ i ∈ J, (T i).card) ≤ 2*J.card := by
  choose T hit best using fun i => shortest a good width (P i)
  refine ⟨T,hit,mean_length J (fun i => (T i).card) D (fun i _ => (hit i).2.1) big ?_⟩
  intro j
  refine rare_values a good.1 flat scale (by omega) (filter_subset ..)
    (y:=fun i => f (P i)) (h:=0) (le_refl 0) ?_ ?_
  · intro i _
    exact (good.cut _).key width le_rfl le_rfl
  intro i hi key
  simp only [zero_add] at key
  obtain ⟨U,s,c,ok⟩ := key
  have l := (mem_filter.mp hi).2
  exact l.not_ge ((best i U ⟨s,c.trans (l.le.trans (hit i).2.1),ok⟩).trans c)

end Knowing.Packing.Local
