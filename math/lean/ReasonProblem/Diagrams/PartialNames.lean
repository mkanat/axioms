import ReasonProblem.Diagrams.SignsByLetter

/-! Names of sets may have a restricted domain. We read invalid names as a
single fixed value, with formulas for the changed incidence test. Existence of
this total reading uses unique descriptions of values. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Target

structure Chart (U : Universe) where
  code : Sign → Obj U → Prop
  cover : ∀ x, ∃ i, code i x
  respects : ∀ {i j x}, Agree i j → code i x → code j x
  only : ∀ {i x y}, code i x → code i y → x ≈ᵛ y
  domain : Express1 (fun i => ∃ x, code i x)
  incidence : Express2 (fun i j => ∃ x y, code i x ∧ code j y ∧ x ∈ᵛ y)

namespace Chart
variable {U : Universe} (S : Chart U) (a : Obj U)

def Good (i : Sign) := ∃ x, S.code i x
def Value (i : Sign) (x : Obj U) := S.code i x ∨ ¬S.Good i ∧ x ≈ᵛ a

theorem unique (em : Space.ClassicalCases) (i : Sign) : Unique (S.Value a i) := by
  constructor
  · rcases em (S.Good i) with ⟨x,k⟩|k
    · exact ⟨x,.inl k⟩
    exact ⟨a,.inr ⟨k,.refl _⟩⟩
  rintro x y (h|⟨n,h⟩) (k|⟨m,k⟩)
  · exact S.only h k
  · exact (m ⟨_,h⟩).elim
  · exact (n ⟨_,k⟩).elim
  exact h.trans k.symm

variable (em : Space.ClassicalCases)
def read (i : Sign) := describe (S.Value a i) (S.unique a em i)

theorem reads {i : Sign} {x : Obj U} (h : S.code i x) : S.read a em i ≈ᵛ x :=
  described (.inl h)

theorem missing {i : Sign} (h : ¬S.Good i) : S.read a em i ≈ᵛ a :=
  described (.inr ⟨h,.refl _⟩)

theorem unchanged {i j : Sign} (t : Agree i j) : S.read a em i ≈ᵛ S.read a em j := by
  rcases em (S.Good i) with ⟨x,h⟩|h
  · exact (S.reads a em h).trans (S.reads a em (S.respects t h)).symm
  have k : ¬S.Good j := fun ⟨x,m⟩ => h ⟨x,S.respects t.symm m⟩
  exact (S.missing a em h).trans (S.missing a em k).symm

def Use (d i j : Sign) := (S.Good i ∧ Agree i j) ∨ (¬S.Good i ∧ Agree d j)

theorem useFormula (em : Space.ClassicalCases) (d : Sign) : Express2 (S.Use d) :=
  fun f g => ((S.domain f).and (f.agrees g)).or em
    ((S.domain f).not.and ((Letter.given d).agrees g))

variable {S a} {d i j : Sign}

include em in
theorem useAt (k : S.code d a) (i : Sign) : ∃ j x, S.Use d i j ∧ S.code j x := by
  rcases em (S.Good i) with ⟨x,h⟩|h
  · exact ⟨i,x,.inl ⟨⟨x,h⟩,.self _⟩,h⟩
  exact ⟨d,a,.inr ⟨h,.self _⟩,k⟩

theorem used (k : S.code d a) {x : Obj U} (f : S.Use d i j) (g : S.code j x) :
    S.read a em i ≈ᵛ x := by
  rcases f with ⟨_,e⟩|⟨h,e⟩
  · exact S.reads a em (S.respects e.symm g)
  exact (S.missing a em h).trans (S.only k (S.respects e.symm g))

theorem totalFormula (k : S.code d a) :
    Express2 (fun i j => S.read a em i ∈ᵛ S.read a em j) := by
  intro C u v l r
  have f : Definable C (fun w => ∃ i j, S.Use d (u w) i ∧ S.Use d (v w) j ∧
      ∃ x y, S.code i x ∧ S.code j y ∧ x ∈ᵛ y) := by
    apply Definable.someP em
    apply Definable.someP em
    have x := (Letter.latest C).moreP
    have y := Letter.latest C.moreP
    exact (S.useFormula em d l.moreP.moreP x).and
      ((S.useFormula em d r.moreP.moreP y).and (S.incidence x y))
  apply f.change
  intro w
  constructor
  · rintro ⟨i,j,g,h,x,y,p,q,m⟩
    exact (memEq (used em k g p) (used em k h q)).mpr m
  intro t
  obtain ⟨i,x,g,p⟩ := useAt em k (u w)
  obtain ⟨j,y,h,q⟩ := useAt em k (v w)
  exact ⟨i,j,g,h,x,y,p,q,t.change (used em k g p) (used em k h q)⟩

def present (k : S.code d a) (em : Space.ClassicalCases) : Presentation U where
  read := S.read a em
  respects := S.unchanged a em
  onto x := let ⟨i,h⟩ := S.cover x; ⟨i,S.reads a em h⟩
  incident := totalFormula em k

theorem impossible [Fragment U] (S : Chart U) (em : Space.ClassicalCases) : False := by
  obtain ⟨_,k⟩ := S.cover Target.empty
  exact (present k em).contradiction em

end Chart

end Henkin

end ReasonProblem.Diagrams.Reflection
