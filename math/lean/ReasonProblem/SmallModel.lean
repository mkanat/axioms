import ReasonProblem.Transfer
import Mathlib.Tactic.DeriveCountable
import Mathlib.Logic.Equiv.List

/-! A countable range for the set quantifiers can preserve every formula.
The evaluation of names here is semantic, not effective. -/
namespace ReasonProblem.Transfer
open HF
noncomputable section
open Classical

deriving instance Countable for Term
deriving instance Countable for Statement

/-- A finite description for a list of sets. A request asks for a
counterexample to a formula with parameters. -/
inductive Description where
  | blank
  | code (n : ℕ)
  | cons (head tail : Description)
  | request (p : Statement) (xs : List ℕ) (sets : Description)
  deriving Countable, Inhabited

def pad {X : Type*} (d : X) (xs : List X) : ℕ → X := fun i => xs.getD i d

theorem shift {X : Type*} (d : X) (xs : List X) (x : X) :
    bind (pad d xs) x = pad d (x::xs) := by
  funext i
  cases i <;> rfl

def counter (p : Statement) (xs : List ℕ) (s : List (Set ℕ)) (t : Set ℕ) :=
  ¬holds ordinary (pad 0 xs) (pad ∅ (t::s)) p

def select (p : Statement) (xs : List ℕ) (s : List (Set ℕ)) : Set ℕ :=
  if h : ∃ t, counter p xs s t then h.choose else ∅

theorem selected {p xs s} (h : ∃ t, counter p xs s t) :
    counter p xs s (select p xs s) := by
  rw [select, dite_eq_left h]
  exact h.choose_spec

def unpackList : Description → List (Set ℕ)
  | .blank => []
  | .code n => [internal n]
  | .cons a b => (unpackList a).headD ∅ :: unpackList b
  | .request p xs d => [select p xs (unpackList d)]

def denote (d : Description) := (unpackList d).headD ∅

def bundle : List Description → Description
  | [] => .blank
  | a::s => .cons a (bundle s)

theorem unpack_bundle (l : List Description) : unpackList (bundle l) = l.map denote := by
  induction l with
  | nil => rfl
  | cons a l ih => simp [bundle, unpackList, ih, denote]

def restricted : Model ℕ Description :=
  ⟨0,Nat.succ,(· + ·),(· * ·),fun n d => n ∈ denote d⟩

theorem pad_agrees (ds : List Description) (i : ℕ) :
    denote (pad .blank ds i) = pad ∅ (ds.map denote) i := by
  induction ds generalizing i with
  | nil => rfl
  | cons d ds ih =>
    cases i with
    | zero => rfl
    | succ n => exact ih n

theorem same_number (t : Term) (x : ℕ → ℕ) : val restricted x t = val ordinary x t := by
  induction t <;> simp_all [val, restricted, ordinary]

/-- Quantifiers over sets now range over descriptions. With any finite
lists of parameters, the truth value of *every* formula is preserved. -/
theorem elementary (p : Statement) (xs : List ℕ) (ds : List Description) :
    holds restricted (pad 0 xs) (pad .blank ds) p ↔
      holds ordinary (pad 0 xs) (pad ∅ (ds.map denote)) p := by
  induction p generalizing xs ds with
  | eq a b => simp [holds, same_number]
  | member a i =>
    simp only [holds, same_number]
    exact iff_of_eq (congrArg (fun t : Set ℕ => val ordinary (pad 0 xs) a ∈ t)
      (pad_agrees ds i))
  | neg _ ih => exact not_congr (ih xs ds)
  | conj _ _ i j => exact and_congr (i xs ds) (j xs ds)
  | allN _ ih => simp only [holds, shift, ih]
  | allS p ih =>
    simp only [holds, shift, ih, List.map_cons]
    constructor
    · intro h t
      by_contra ht
      have bad := selected (p := p) (xs := xs) (s := ds.map denote) ⟨t,ht⟩
      apply bad
      have good := h (.request p xs (bundle ds))
      simpa only [denote, unpackList, unpack_bundle, List.headD_cons] using good
    exact fun h d => h (denote d)

theorem every_finite (a : ℕ) : denote (.code a) = internal a := rfl

theorem proper : ∃ P : Set ℕ, ∀ d, denote d ≠ P := by
  obtain ⟨e,onto⟩ := exists_surjective_nat Description
  let P : Set ℕ := {i | i ∉ denote (e i)}
  refine ⟨P, fun d h => ?_⟩
  obtain ⟨i,rfl⟩ := onto d
  exact iff_not_self (show i ∈ denote (e i) ↔ i ∉ denote (e i) from
    Set.ext_iff.mp h i)

end
end ReasonProblem.Transfer
