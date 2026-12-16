import ReasonProblem.Requirements

/-! Minimal incompatible preservation requirements for a whole problem,
at a fixed limit on the number of retained states. -/
namespace ReasonProblem
open Finset

variable {X Q Y I : Type} (P : Problem X Q Y) (before : X → I → Prop)
  (after : Y → I → Prop) (k : ℕ)

def Fixed (s : Finset I) := Fits (preserve P before after ↑s) k

def Conflict (s : Finset I) :=
  ¬ Fixed P before after k s ∧ ∀ t ⊂ s, Fixed P before after k t

theorem fewer {s t : Finset I} (sub : t ⊆ s) (ok : Fixed P before after k s) :
    Fixed P before after k t := by
  obtain ⟨keep,finish,h⟩ := ok
  exact ⟨keep,finish,fun x q => ⟨(h x q).1,fun i hi => (h x q).2 i (sub hi)⟩⟩

theorem find_conflict (s : Finset I) (h : ¬Fixed P before after k s) :
    ∃ t ⊆ s, Conflict P before after k t := by
  classical
  have existsBad : ∃ n, ∃ t ⊆ s, ¬Fixed P before after k t ∧ t.card = n :=
    ⟨_,s,Subset.rfl,h,rfl⟩
  obtain ⟨t,sub,bad,eq⟩ := Nat.find_spec existsBad
  refine ⟨t,sub,bad,?_⟩
  intro u smaller
  by_contra notGood
  have le := Nat.find_min' existsBad (m := u.card)
    ⟨u,Subset.trans smaller.1 sub,notGood,rfl⟩
  exact (card_lt_card smaller).not_ge (eq ▸ le)

variable [Fintype I] [DecidableEq I]

/-- Permitting exactly the listed facts to vary (without requiring that
they do) suffices iff every minimal conflict contains one of them. -/
theorem hit (allow : Finset I) :
    Fixed P before after k (univ \ allow) ↔
    ∀ s, Conflict P before after k s → ∃ i ∈ s, i ∈ allow := by
  classical
  constructor
  · intro ok s h
    by_contra! miss
    exact h.1 (fewer P before after k (fun i hi =>
      mem_sdiff.mpr ⟨mem_univ _,miss i hi⟩) ok)
  · intro hits
    by_contra bad
    obtain ⟨t,sub,h⟩ := find_conflict P before after k _ bad
    obtain ⟨i,hi,allowed⟩ := hits t h
    exact (mem_sdiff.mp (sub hi)).2 allowed

omit [Fintype I] [DecidableEq I] in
theorem conflict_recode {U V W : Type} {i : U → X} {j : V → Q} {out : W → Y}
    (hi : Function.Surjective i) (hj : Function.Surjective j) (ho : Function.Surjective out)
    (s : Finset I) :
    Conflict (present P i j out) (before ∘ i) (after ∘ out) k s ↔
    Conflict P before after k s := by
  simp only [Conflict,Fixed,preserve_recode,recode _ hi hj ho]

end ReasonProblem
