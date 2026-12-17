import ReasonProblem.Diagrams.CandidateNames

/-! Renaming variable positions in a two-sorted sentence preserves its
interpretation. The meanings also respect equality of sign arguments and
agreement of predicate arguments. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof
variable {N M V W : Type} {ρ : N → Word} {σ : M → Word} {δ : V → Sign} {ε : W → Sign}

def reletter (f : N → M) (g : V → W) := @subF N V M W (fun i => atom (f i)) g

theorem replaceLetters {f : N → M} (e : ∀ i, σ (f i) = ρ i) (p : Pattern N) :
    replace σ (replace (fun i => atom (f i)) p) = replace ρ p :=
  (combine _ _ _).trans (replace_ext e p)

theorem moreLetters {A B X : Type} {p : A → X} {q : B → X} {f : A → B}
    (e : ∀ i, q (f i) = p i) (x : X) :
    ∀ i, place q x (inc f i) = place p x i := by
  rintro (_|i)
  · rfl
  exact e i

theorem relettered (p : Sentence N V) (f : N → M) (g : V → W)
    (l : ∀ i, σ (f i) = ρ i) (r : ∀ i, ε (g i) = δ i) :
    Means (reletter f g p) σ ε ↔ Means p ρ δ := by
  induction p generalizing M W with
  | eq x y =>
    change Eqv (replace σ (replace (fun i => atom (f i)) x))
      (replace σ (replace (fun i => atom (f i)) y)) ↔ _
    rw [replaceLetters l,replaceLetters l]
    exact Iff.rfl
  | bit i t =>
    change Has (ε (g i)) (replace σ (replace (fun i => atom (f i)) t)) ↔ _
    rw [r i,replaceLetters l]
    exact Iff.rfl
  | absurd => exact Iff.rfl
  | and _ _ a b => exact and_congr (a f g l r) (b f g l r)
  | imp _ _ a b => exact imp_congr (a f g l r) (b f g l r)
  | allN p ih =>
    have e (i) : under (fun j => atom (f j)) i = atom (inc f i) := by cases i <;> rfl
    apply forall_congr'
    intro x
    rw [subF_eq e (fun _ => rfl)]
    exact ih _ g (moreLetters l x) r
  | allP _ ih => exact forall_congr' fun x => ih f _ l (moreLetters r x)


theorem eqvTerms {σ : N → Word} (h : ∀ i, Eqv (ρ i) (σ i)) (x : Pattern N) :
    Eqv (replace ρ x) (replace σ x) := by
  induction x with
  | var i => exact h i
  | lit => exact Eqv.self _
  | pair _ _ l r => exact l.pair r

theorem sameMeaning {σ : N → Word} {ε : V → Sign}
    (l : ∀ i, Eqv (ρ i) (σ i)) (r : ∀ i, Agree (δ i) (ε i)) (p : Sentence N V) :
    Means p ρ δ ↔ Means p σ ε := by
  induction p with
  | eq x y =>
    have a := eqvTerms l x
    have b := eqvTerms l y
    exact ⟨fun h => a.symm.trans (h.trans b),fun h => a.trans (h.trans b.symm)⟩
  | bit i t => exact ((eqvTerms l t).respects _).trans (r i _)
  | absurd => exact Iff.rfl
  | and _ _ a b => exact and_congr (a l r) (b l r)
  | imp _ _ a b => exact imp_congr (a l r) (b l r)
  | allN _ ih =>
    apply forall_congr'
    intro x
    apply ih _ r
    rintro (_|i)
    · exact .self _
    exact l i
  | allP _ ih =>
    apply forall_congr'
    intro x
    apply ih l
    rintro (_|i)
    · exact .self _
    exact r i

end Henkin

end ReasonProblem.Diagrams.Reflection
