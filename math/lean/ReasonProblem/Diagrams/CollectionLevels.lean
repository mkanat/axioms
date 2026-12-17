import ReasonProblem.Diagrams.Unconditional
import ReasonProblem.Formation.Numeral

/-! A level can be specified by an actual legal Collection expression on two
given individuals. Regrouping does not change the represented ordinal or the
level. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open ReasonSpace ReasonSpace.Paper Numerals
variable {I : Type} {a b : I} {t s : Term I}

def numberAt (t : Term I) := old (ordinal (Spelling.erase t))
def levelAt (t : Term I) := level (Spelling.erase t)

theorem starts_at (b : I) :
    Eqv (numberAt (.point b)) (old empty) ∧ levelAt (.point b) = old omega :=
  ⟨eqv_old.mpr ordinal_zero,rfl⟩

theorem legal_input (ab : a ≠ b) (h : Numeral a b t) : Legal t := by
  have p := Formation.usable ab (Spelling.erase t)
  rw [Spelling.recover h] at p
  exact p

theorem collection_step (ab : a ≠ b) (h : Numeral a b t) :
    Legal t ∧ Legal (wrap a t) ∧ Success (numberAt t) (numberAt (wrap a t)) ∧
      PowerSet (levelAt t) (levelAt (wrap a t)) :=
  ⟨legal_input ab h,legal_input ab (.more h),old_success (ordinal_next (Spelling.erase t)),
    successive_powers (Spelling.erase t)⟩

theorem spelling_iff (ab : a ≠ b) (h : Numeral a b t) (k : Numeral a b s) :
    Regroup t s ↔ Eqv (numberAt t) (numberAt s) := by
  have test := Formation.exact ab (Spelling.erase t) (Spelling.erase s)
  rw [Spelling.recover h,Spelling.recover k] at test
  exact test.trans (Iff.trans
    ⟨fun e => e ▸ Same.refl (ordinal (Spelling.erase t)),fun e => ordinal_unique e⟩
    eqv_old.symm)

theorem same_level (ab : a ≠ b) (h : Numeral a b t) (k : Numeral a b s)
    (e : Regroup t s) : levelAt t = levelAt s :=
  congrArg level (ordinal_unique (eqv_old.mp ((spelling_iff ab h k).mp e)))

theorem numbers (ab : a ≠ b) (x : Value) :
    Inside x (old omega) ↔ ∃ t, Numeral a b t ∧ Legal t ∧ Eqv x (numberAt t) := by
  constructor
  · intro m
    obtain ⟨i,t⟩ := num m
    refine ⟨useAt a b i,Spelling.names a b i,Formation.usable ab i,?_⟩
    unfold numberAt
    rw [Spelling.roundtrip]
    exact t
  rintro ⟨t,_,_,e⟩
  exact e.symm.left (old_inside.mpr (ordinal_mem (Spelling.erase t)))

theorem misses_level (ab : a ≠ b) (x : Value) :
    ∃ t, Numeral a b t ∧ Legal (wrap a t) ∧ ¬Inside (levelAt (wrap a t)) x := by
  obtain ⟨i,h⟩ := no_container x
  have p := Spelling.names a b i
  refine ⟨_,p,legal_input ab (.more p),?_⟩
  change ¬Inside (level (next (Spelling.erase (useAt a b i)))) x
  rw [Spelling.roundtrip]
  exact h

end ReasonProblem.Diagrams.Extended
