import Knowing.ChoiceClauses

/-! # Selected children inherit exactly the requested prefix -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {X : Type} [DecidableEq X] {R : Layout X Bits} {root : ↥R.rows}
    {menu : Finset ℕ} {enabled : ℕ → Bool} {F : ℕ → Clause ℕ}

def pointer (u : Site R) (b : Bool) (v : Site R) : Wire R :=
  .data u (.pick (.child b) {.inl (v.1.val,v.2)} false)

def tip (u : Site R) (j : ℕ) : Wire R := .data u (.pick .leaf {.inr j} false)

def Writes (R : Layout X Bits) :=
  ∀ x b a, R.go x b a = Function.update a (R.rank x) b

variable (e : Rejection menu enabled F)

theorem followed {s : X → Row X Bits} {f : X → Setting} {u v : Site R} {b : Bool}
    (legal : Legal R.g R.go {u.1.val} s) (live : activeAt root f u = true)
    (selected : readWire root e f s (pointer u b v) = true) :
    activeAt root f v = true ∧ (s v.1.val).label = R.go u.1.val b (s u.1.val).label := by
  simp [readWire,pointer,live,answer,target] at selected
  obtain ⟨same,tag⟩ := selected
  rw [same] at tag
  refine ⟨by simp [activeAt,tag],?_⟩
  rw [← same]
  exact (legal u.1.val (mem_singleton_self _) b).2

theorem child_valid (u v : Site R) (b : Bool) (wide : 1 ≤ R.w) :
    Valid root e {(.active u,false),(pointer u b v,false),(.active v,true)} := by
  apply at_site e (u:=u) wide
  intro f s legal
  rw [truth_insert,truth_insert,truth_singleton]
  by_cases live : activeAt root f u = true
  · by_cases selected : readWire root e f s (pointer u b v) = true
    · exact .inr (.inr (followed e legal live selected).1)
    · exact .inr (.inl (Bool.eq_false_iff.mpr selected))
  exact .inl (Bool.eq_false_iff.mpr live)

theorem append_valid (u v : Site R) (b : Bool) (wide : 1 ≤ R.w) (writes : Writes R) :
    Valid root e {(.active u,false),(pointer u b v,false),
      (indicator v (R.rank u.1.val) (!b),false)} := by
  apply at_site e (u:=u) wide
  intro f s legal
  rw [truth_insert,truth_insert,truth_singleton]
  by_cases live : activeAt root f u = true
  · by_cases selected : readWire root e f s (pointer u b v) = true
    · obtain ⟨on,same⟩ := followed e legal live selected
      right; right
      simp [readWire,indicator,on,answer,same,writes _ _ _]
    exact .inr (.inl (Bool.eq_false_iff.mpr selected))
  exact .inl (Bool.eq_false_iff.mpr live)

theorem inherit_valid (u v : Site R) (b c : Bool) {i : ℕ} (earlier : i < R.rank u.1.val)
    (wide : 1 ≤ R.w) (writes : Writes R) :
    Valid root e {(pointer u b v,false),(indicator v i c,false),(indicator u i c,true)} := by
  apply at_site e (u:=u) wide
  intro f s legal
  rw [truth_insert,truth_insert,truth_singleton]
  by_cases selected : readWire root e f s (pointer u b v) = true
  · right
    by_cases live : activeAt root f u = true
    · obtain ⟨on,same⟩ := followed e legal live selected
      simp [readWire,indicator,on,live,answer,same,writes _ _ _,Function.update_of_ne earlier.ne]
      exact (Classical.em _).symm
    right
    simpa [readWire,pointer,indicator,live] using selected
  exact .inl (Bool.eq_false_iff.mpr selected)

theorem enabled_valid (u : Site R) (j : ℕ) (wide : 1 ≤ R.w) :
    Valid root e {(.active u,false),(tip u j,false),(.control j,true)} := by
  apply at_site e (u:=u) wide
  intro f s _
  rw [truth_insert,truth_insert,truth_singleton]
  by_cases live : activeAt root f u = true
  · by_cases selected : readWire root e f s (tip u j) = true
    · simp [tip,readWire,live,answer,target] at selected
      right; right
      rw [← selected]
      exact e.present _
    exact .inr (.inl (Bool.eq_false_iff.mpr selected))
  exact .inl (Bool.eq_false_iff.mpr live)

theorem leaf_valid (u : Site R) {i j : ℕ} {b : Bool} (mem : (i,b) ∈ F j)
    (wide : 1 ≤ R.w) :
    Valid root e {(tip u j,false),(indicator u i (!b),true)} := by
  apply at_site e (u:=u) wide
  intro f s _
  rw [truth_insert,truth_singleton]
  by_cases selected : readWire root e f s (tip u j) = true
  · right
    by_cases live : activeAt root f u = true
    · simp [tip,readWire,live,answer,target] at selected
      have wrong : (s u.1.val).label i ≠ b := by
        intro yes
        exact e.wrong (s u.1.val).label ⟨(i,b),selected.symm ▸ mem,yes⟩
      simp [readWire,indicator,live,answer]
      cases b <;> cases h : (s u.1.val).label i <;> simp [h] at wrong ⊢
    simpa [tip,indicator,readWire,live] using selected
  exact .inl (Bool.eq_false_iff.mpr selected)

end Knowing.PrefixProof
