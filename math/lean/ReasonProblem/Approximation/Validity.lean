import ReasonProblem.Approximation.Failure
import ReasonProblem.Proofs.Incompleteness

/-! Validity of a proposed name is as general as absence of a
certificate. Each request in the separating example returns a point
interval. Only the requirement across different requests is in doubt. -/
namespace ReasonProblem.Measure.Certification
open Current Arithmetic Quantity Script Selection Instructions Arity Thirds Simulate
  CollectionRatioSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def point (b : Bool) : Band :=
  if b then ⟨Ratio.one,Ratio.one⟩ else ⟨Ratio.none,Ratio.none⟩

def offer (s : Search) : Sends Two (fun x => point (s.flag x.2 x.1)) :=
  let q := s.scan.after ((last .num .num).withOther (previous .num .num))
  let z := Measure.literal Two Ratio.none
  let a := Measure.literal Two Ratio.one
  choose q (Measure.both a a) (Measure.both z z)

def rule (s : Search) (i : Count) : Raw := Label.fixFirst (offer s).code i

theorem answers (s : Search) (i k : Count) :
    decode (rule s i) k = point (s.flag k i) :=
  congrArg band ((Label.fixed (offer s).code i k).trans ((offer s).ok (i,k)))

theorem pointwise (s : Search) (i k : Count) :
    let w := decode (rule s i) k
    w.low = w.high ∧ Measure.inspect w w k = true := by
  have a : (decode (rule s i) k).low = (decode (rule s i) k).high := by
    rw [answers]
    cases s.flag k i <;> rfl
  refine ⟨a,(both_iff _ _).mpr ⟨(Ratio.test_iff _ _).mpr ?_,(Ratio.test_iff _ _).mpr ?_⟩⟩
  · rw [a]; exact Ratio.refl _
  rw [a]; exact Ratio.grow _ _

theorem start (s : Search) (i : Count) :
    decode (rule s i) zero = ⟨Ratio.none,Ratio.none⟩ := by
  rw [answers]
  cases e : s.flag zero i
  · rfl
  obtain ⟨j,h,_⟩ := (s.early _ _).mp e
  exact (not_lt_zero _ h).elim

theorem fails (s : Search) (i : Count) (h : s.Appears i) :
    ∃ k, ¬(decode (rule s i) k).low ≤ᵣ (decode (rule s i) zero).high := by
  obtain ⟨k,w⟩ := h
  have e := (s.early (next k) i).mpr ⟨k,before _,w⟩
  refine ⟨next k,?_⟩
  rw [start,answers,e]
  exact Ratio.one_pos.not_le

theorem good (s : Search) (i : Count) : Valid (decode (rule s i)) ↔ ¬s.Appears i := by
  constructor
  · intro t g
    obtain ⟨k,h⟩ := fails s i g
    exact h (t.overlap k zero)
  intro n
  apply (valid_iff _).mpr
  intro a b
  rw [answers,answers,s.never n a,s.never n b]
  exact (valid_iff _).mp (Name.exactRatio Ratio.none).valid a b

def uniform (P : Count → Prop) :=
  ∃ p : Code Two Report, ∀ i, Valid (decode (Label.fixFirst p i)) ↔ P i

theorem characterizes (P : Count → Prop) :
    uniform P ↔ ∃ s : Search, ∀ i, (¬s.Appears i) ↔ P i := by
  constructor
  · rintro ⟨p,h⟩
    exact ⟨failures.onInputs (Label.special p),fun i =>
      (not_congr (failures.appears_on (Label.special p) i)).trans
        ((no_failure (Label.fixFirst p i)).symm.trans (h i))⟩
  rintro ⟨s,h⟩
  exact ⟨(offer s).code,fun i => (good s i).trans (h i)⟩

def Sound (s : Search) :=
  ∀ p : Raw, s.Appears (Simulate.write p) → Valid (decode p)

namespace Gap
open Describe
def family := rule Question.search
def candidate (s : Search) := s.onInputs (Label.special (offer Question.search).code)
def omitted (s : Search) := family (Question.index (candidate s))

theorem valid_at (i : Count) :
    Valid (decode (family i)) ↔ ¬ Selection.meaning Question.formula.text i :=
  (good Question.search i).trans (not_congr
    ((Question.found i).trans (Question.meaning_iff i).symm))

theorem instance_of (s : Search) (i : Count) :
    (candidate s).Appears i ↔ s.Appears (Simulate.write (family i)) :=
  s.appears_on (Label.special (offer Question.search).code) i

theorem misses (s : Search) (h : Sound s) :
    Valid (decode (omitted s)) ∧ ¬s.Appears (Simulate.write (omitted s)) :=
  let g := Question.omission (candidate s) (fun i t => (valid_at i).mp (h (family i) ((instance_of s i).mp t)))
  ⟨(valid_at _).mpr g.1,fun t => g.2 ((instance_of s _).mpr t)⟩

theorem incomplete (s : Search)
    (all : ∀ p : Raw, s.Appears (Simulate.write p) ↔ Valid (decode p)) : False :=
  let v := misses s (fun p => (all p).mp)
  v.2 ((all (omitted s)).mpr v.1)

end Gap
end ReasonProblem.Measure.Certification
