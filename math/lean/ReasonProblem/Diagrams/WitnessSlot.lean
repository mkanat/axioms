import ReasonProblem.Diagrams.LayoutProof

/-! To introduce a witness at a previously unused letter, put it first and
shift the other slots. Generalization recovers the original formula if the
denial of the instance would lead to a contradiction. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Raw Space
def equalSigns (x y : Sign) : Decidable (x = y) :=
  match Arithmetic.decideEqual x.label y.label with
  | .isTrue h => .isTrue (Sign.exact_label _ _ h)
  | .isFalse h => .isFalse (fun e => h (congrArg Sign.label e))

def admitAt (n : Sign → Sign) (i x : Sign) :=
  match equalSigns x i with
  | .isTrue _ => tip
  | .isFalse _ => Ink.more (n x)

theorem admitted (n : Sign → Sign) (i : Sign) : admitAt n i i = tip := by
  unfold admitAt
  cases equalSigns i i with
  | isTrue => rfl
  | isFalse k => exact (k rfl).elim

theorem other {i x : Sign} (n : Sign → Sign) (h : x ≠ i) :
    admitAt n i x = Ink.more (n x) := by
  unfold admitAt
  cases equalSigns x i with
  | isTrue e => exact (h e).elim
  | isFalse => rfl

variable {c : Line} {i : Sign} {p : Sentence (Option Sign) Sign} {q : Sentence Sign (Option Sign)}

def applyN (p : Sentence (Option Sign) Sign) (i : Sign) : Line :=
  subF (fun j => .var (place id i j)) id p

def applyP (q : Sentence Sign (Option Sign)) (i : Sign) : Line :=
  subF FiniteProof.atom (place id i) q

def reserve (c p : Line) := fork (code c) (code p)

theorem newLeft (c p : Line) : ¬Inside (reserve c p) (code c) := (Space.finite _).1 _
theorem newRight (c p : Line) : ¬Inside (reserve c p) (code p) := (Space.finite _).2 _

theorem newN (h : ¬Inside i (code c)) (n v : Sign → Sign) :
    Change skip keep (c.write n v) (c.write (admitAt n i) v) := by
  have e : c.write (admitAt n i) v = c.write (fun j => Ink.more (n j)) v :=
    onFormula (a := id) (v := id) c
      (fun j k => other n fun g => h (g ▸ k)) (fun _ _ => rfl)
  rw [e]
  exact Check.formula c (Check.riseN n) (Check.fixedP v)

theorem newP (h : ¬Inside i (code c)) (n v : Sign → Sign) :
    Change keep skip (c.write n v) (c.write n (admitAt v i)) := by
  have e : c.write n (admitAt v i) = c.write n (fun j => Ink.more (v j)) :=
    onFormula (a := id) (v := id) c
      (fun _ _ => rfl) (fun j k => other v fun g => h (g ▸ k))
  rw [e]
  exact Check.formula c (Check.fixedN n) (Check.riseP v)

theorem seeN (h : ¬Inside i (code (.allN p))) (n v : Sign → Sign) :
    (applyN p i).write (admitAt n i) v = p.write (Ink.push n) v := by
  apply (writeRename (a := fun j => admitAt n i (place id i j)) (v := v)
    (fun _ => rfl) (fun _ => rfl) p).trans
  apply onFormula (a := Ink.push id) (v := id) _ _ (fun _ _ => rfl)
  rintro (_|j) k
  · exact admitted _ _
  apply other
  intro g
  change j = i at g
  cases g
  exact h (.right _ ((Inside.right _ (.here _)).trans k))

theorem seeP (h : ¬Inside i (code (.allP q))) (n v : Sign → Sign) :
    (applyP q i).write n (admitAt v i) = q.write n (Ink.push v) := by
  apply (writeRename (a := n) (v := fun j => admitAt v i (place id i j)) (f := id)
    (fun _ => rfl) (fun _ => rfl) q).trans
  apply onFormula (a := id) (v := Ink.push id) _ (fun _ _ => rfl)
  rintro (_|j) k
  · exact admitted _ _
  apply other
  intro g
  change j = i at g
  cases g
  exact h (.right _ ((Inside.right _ (.here _)).trans k))

theorem generalizeN (a : ¬Inside i (code c)) (b : ¬Inside i (code (.allN p)))
    (h : Consequence c (applyN p i)) : Consequence c (.allN p) := by
  intro n v
  have g := h (admitAt n i) v
  rw [seeN b] at g
  exact Given.generalN (newN a n v) g

theorem generalizeP (a : ¬Inside i (code c)) (b : ¬Inside i (code (.allP q)))
    (h : Consequence c (applyP q i)) : Consequence c (.allP q) := by
  intro n v
  have g := h n (admitAt v i)
  rw [seeP b] at g
  exact Given.generalP (newP a n v) g

theorem possibleN (h : Possible c) (k : Consequence c (neg (.allN p))) :
    Possible (.and c (neg (applyN p (reserve c (.allN p))))) := by
  intro f
  exact h ((generalizeN (newLeft _ _) (newRight _ _) f.deny.dn).contra k)

theorem possibleP (h : Possible c) (k : Consequence c (neg (.allP q))) :
    Possible (.and c (neg (applyP q (reserve c (.allP q))))) := by
  intro f
  exact h ((generalizeP (newLeft _ _) (newRight _ _) f.deny.dn).contra k)

end Henkin

end ReasonProblem.Diagrams.Reflection
