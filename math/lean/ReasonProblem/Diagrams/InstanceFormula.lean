import ReasonProblem.Diagrams.ClassicalSteps

/-! Simultaneous term substitution and predicate renaming, with translations
into the literal substitution marks required by the proof book. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof

variable {N V M W H D : Type}

def inc (f : V → W) : Option V → Option W := place (fun i => some (f i)) none

def subF : {N V M W : Type} → (N → Pattern M) → (V → W) → Sentence N V → Sentence M W
  | _,_,_,_,σ,_,.eq a b => .eq (replace σ a) (replace σ b)
  | _,_,_,_,σ,f,.bit i t => .bit (f i) (replace σ t)
  | _,_,_,_,_,_,.absurd => .absurd
  | _,_,_,_,σ,f,.and p q => .and (subF σ f p) (subF σ f q)
  | _,_,_,_,σ,f,.imp p q => .imp (subF σ f p) (subF σ f q)
  | _,_,_,_,σ,f,.allN p => .allN (subF (under σ) f p)
  | _,_,_,_,σ,f,.allP p => .allP (subF σ (inc f) p)

theorem subF_eq {σ τ : N → Pattern M} {f g : V → W}
    (a : ∀ i, σ i = τ i) (b : ∀ i, f i = g i) (p : Sentence N V) :
    subF σ f p = subF τ g p := by
  have h {X Y : Type} {l r : X → Pattern Y} (e : ∀ i, l i = r i) (t : Pattern X) :
      replace l t = replace r t := by
    induction t with
    | var i => exact e i
    | lit => exact rfl
    | pair _ _ u v => exact congrArg₂ Pattern.pair u v
  induction p generalizing M W with
  | eq x y => exact congrArg₂ Sentence.eq (h a x) (h a y)
  | bit i t => exact congrArg₂ Sentence.bit (b i) (h a t)
  | absurd => rfl
  | and _ _ l r => exact congrArg₂ Sentence.and (l a b) (r a b)
  | imp _ _ l r => exact congrArg₂ Sentence.imp (l a b) (r a b)
  | allN _ l =>
    exact congrArg Sentence.allN (l (fun i => by cases i <;> first | rfl | exact congrArg up (a _)) b)
  | allP _ l =>
    exact congrArg Sentence.allP (l a (fun i => by cases i <;> first | rfl | exact congrArg some (b _)))

theorem subF_twice (σ : N → Pattern M) (f : V → W) (τ : M → Pattern H) (g : W → D)
    (p : Sentence N V) : subF τ g (subF σ f p) =
      subF (fun i => replace τ (σ i)) (fun i => g (f i)) p := by
  induction p generalizing M W H D with
  | eq x y => exact congrArg₂ Sentence.eq (combine σ τ x) (combine σ τ y)
  | bit _ t => exact congrArg (Sentence.bit _) (combine σ τ t)
  | absurd => rfl
  | and _ _ l r => exact congrArg₂ Sentence.and (l _ _ _ _) (r _ _ _ _)
  | imp _ _ l r => exact congrArg₂ Sentence.imp (l _ _ _ _) (r _ _ _ _)
  | allN t l =>
    apply congrArg Sentence.allN
    apply (l _ _ _ _).trans
    apply subF_eq _ (fun _ => rfl)
    rintro (_|i)
    · exact rfl
    exact replace_up _ _
  | allP t l =>
    apply congrArg Sentence.allP
    apply (l _ _ _ _).trans
    apply subF_eq (fun _ => rfl)
    rintro (_|i) <;> rfl

open Raw
variable {s z : Sign} {n : N → Sign} {v : V → Sign} {m : M → Sign} {w : W → Sign}
    {σ : N → Pattern M} {f : V → W}

def Replaces (s : Sign) (n : N → Sign) (m : M → Sign) (σ : N → Pattern M) :=
  ∀ i, Lookup s (n i) ((σ i).write m)

def Renames (z : Sign) (v : V → Sign) (w : W → Sign) (f : V → W) :=
  ∀ i, LookupP z (v i) (w (f i))

theorem substituteTerm (u : Replaces s n m σ) (t : Pattern N) :
    MapTerm s (t.write n) ((replace σ t).write m) := by
  induction t with
  | var i => exact Check.variableAt (u i)
  | lit _ => exact Check.literal _ _
  | pair _ _ l r => exact Check.combineAt l r

theorem beneathN (u : Replaces s n m σ) :
    Replaces (lift s) (Ink.push n) (Ink.push m) (under σ) := by
  rintro (_|i)
  · exact Check.underN s
  exact Check.furtherN (u i)
    (substituteTerm (σ := shift) (m := Ink.push m) (fun _ => Check.skipN _) (σ i))

theorem beneathP (u : Renames z v w f) : Renames (lift z) (Ink.push v) (Ink.push w) (inc f) := by
  rintro (_|i)
  · exact Check.underP z
  exact Check.furtherP (u i)

theorem substituteFormula (a : Replaces s n m σ) (b : Renames z v w f) (p : Sentence N V) :
    Change s z (p.write n v) ((subF σ f p).write m w) := by
  induction p generalizing M W s z with
  | eq x y => exact Check.equality _ (substituteTerm a x) (substituteTerm a y)
  | bit i t => exact Check.bitAt (b i) (substituteTerm a t)
  | absurd => exact Check.falseAt _ _
  | and _ _ l r => exact Check.andAt (l a b) (r a b)
  | imp _ _ l r => exact Check.impliesAt (l a b) (r a b)
  | allN _ l => exact Check.allNAt (l (beneathN a) b)
  | allP _ l => exact Check.allPAt (l a (beneathP b))

theorem supplyN (n : N → Sign) (t : Pattern N) :
    Replaces (give (t.write n)) (Ink.push n) n (plug t) := by
  rintro (_|i)
  · exact Check.frontN _
  exact Check.behindN _ _

theorem supplyP (v : V → Sign) (i : V) :
    Renames (give (v i)) (Ink.push v) v (place id i) := by
  rintro (_|j)
  · exact Check.frontP _
  exact Check.behindP _ _

end Henkin

end ReasonProblem.Diagrams.Reflection
