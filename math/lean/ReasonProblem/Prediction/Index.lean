import ReasonProblem.Prediction.Program

/-! Enumerate three written participants with a single input.
Every index has a meaning. Every ordered triple occurs. Repeating
a triple at another index is harmless. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Rewriting ReasonSpace

def restore (f : Count → Word) (n : Count) :=
  if isFirst n then A
  else if isFirst (prior n) then B
  else if isFirst (prior (prior n)) then C
  else
    let u := parts (prior (prior n))
    Term.joint (f u.1) (f u.2)

def grow := Attach.iterate (X := Count → Word) (fun _ => A) restore

theorem grows (w : Word) (n : Count) (h : number w <ₙ n) : grow n (number w) = w := by
  induction w generalizing n with
  | point i =>
    rcases split n with rfl|⟨k,rfl⟩
    · exact (not_lt_zero _ h).elim
    rcases i with _|(_|_) <;> rfl
  | joint x y a b =>
    rcases split n with rfl|⟨k,rfl⟩
    · exact (not_lt_zero _ h).elim
    have f : join (number x) (number y) ≤ₙ k := lt_next.mp h
    have e : isFirst (key (number x) (number y)) = false := by
      cases g : isFirst (key (number x) (number y))
      · rfl
      exact (((first _).then_lt (key_left _ _)).ne ((first_test _).mp g).symm).elim
    change restore (grow k) (join (number x) (number y)) = _
    unfold restore join
    rw [prior_next,prior_next,e,separates]
    exact congrArg₂ Term.joint (a k ((left_lt _ _).then_le f)) (b k ((right_lt _ _).then_le f))

def decode (n : Count) := grow (next n) n
theorem inverse (w : Word) : decode (number w) = w := grows _ _ (before _)

theorem restored (n : Count) : number (decode n) = n := by
  obtain ⟨w,rfl⟩ := every_input n
  exact congrArg number (inverse w)

def triple (n : Count) : Count × Count × Count := ((parts n).1, parts (parts n).2)
def stage (p x y : Word) := key (number p) (key (number x) (number y))
def subject (n : Count) := decode (triple n).1
def firstChoice (n : Count) := decode (triple n).2.1
def secondChoice (n : Count) := decode (triple n).2.2

theorem includes (p x y : Word) :
    subject (stage p x y) = p ∧ firstChoice (stage p x y) = x ∧ secondChoice (stage p x y) = y := by
  have h : triple (stage p x y) = (number p,number x,number y) := by
    unfold triple stage
    rw [separates]
    exact congrArg (fun a => (number p,a)) (separates _ _)
  unfold subject firstChoice secondChoice
  rw [h]
  exact ⟨inverse _,inverse _,inverse _⟩

def splitThree : Gives .num Input triple :=
  ((previous .num .num).withOther (splitCode.after (last _ _))).after splitCode

def trial : Makes .num (fun i => examine (triple i)) := predict.after splitThree

def output (n : Count) := resultOf (subject n) (firstChoice n) (secondChoice n)
theorem indexed (n : Count) : eval trial.code n = output n := by
  have h := answers (subject n) (firstChoice n) (secondChoice n)
  change eval predict.code (number (decode _),number (decode _),number (decode _)) = _ at h
  rw [restored,restored,restored] at h
  exact (trial.ok n).trans ((predict.ok (triple n)).symm.trans h)

theorem rejects (n : Count) :
    eval trial.code n = zero ↔ ¬ Permitted (subject n) (firstChoice n) (secondChoice n) := by
  rw [indexed]
  exact denied _ _ _

end ReasonProblem.Prediction
