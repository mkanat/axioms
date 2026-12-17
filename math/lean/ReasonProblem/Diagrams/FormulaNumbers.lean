import ReasonProblem.Diagrams.FreshLetters

/-! Every formula with named free letters has a unique address among the
Collection numeral writings. No choice of a decoding function is needed. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

variable {V N : Type}

def Separate (f : N → Sign) := ∀ ⦃i j⦄, f i = f j → i = j

theorem deeper {f : N → Sign} (h : Separate f) : Separate (Ink.push f) := by
  rintro (_|i) (_|j) e
  · exact rfl
  · exact (Raw.apart _ _ e).elim
  · exact (Raw.apart _ _ e.symm).elim
  exact congrArg some (h (Raw.parts e).2)

variable {f : N → Sign} {g : V → Sign}

theorem decodeTerm (h : Separate f) (x y : Pattern N) (e : x.write f = y.write f) : x = y := by
  induction x generalizing y with
  | var i =>
    cases y with
    | var j => exact congrArg Pattern.var (h (Raw.parts e).2)
    | lit | pair => exact (Raw.apart _ _ (Raw.parts e).1).elim
  | lit i =>
    cases y with
    | var => exact (Raw.apart _ _ (Raw.parts e).1.symm).elim
    | lit => exact congrArg Pattern.lit (Raw.parts e).2
    | pair => exact (Raw.apart _ _ (Raw.parts (Raw.parts e).1).2).elim
  | pair _ _ l r =>
    cases y with
    | var => exact (Raw.apart _ _ (Raw.parts e).1.symm).elim
    | lit => exact (Raw.apart _ _ (Raw.parts (Raw.parts e).1).2.symm).elim
    | pair =>
      exact congrArg₂ Pattern.pair
        (l _ (Raw.parts (Raw.parts e).2).1) (r _ (Raw.parts (Raw.parts e).2).2)

private def sameLength : Sign → Sign → Prop
  | tip,tip => True
  | fork _ x,fork _ y => sameLength x y
  | _,_ => False

private theorem tagLength {a b x y : Sign} (e : fork a x = fork b y) (t : sameLength a a) :
    sameLength a b := (Raw.parts e).1 ▸ t

theorem decodeFormula (h : Separate f) (k : Separate g)
    (p q : Sentence N V) (e : p.write f g = q.write f g) : p = q := by
  induction p with
  | eq x y =>
    cases q with
    | eq =>
      exact congrArg₂ Sentence.eq (decodeTerm h x _ (Raw.parts (Raw.parts e).2).1)
        (decodeTerm h y _ (Raw.parts (Raw.parts e).2).2)
    | _ =>
      first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (tagLength e trivial)
  | bit i t =>
    cases q with
    | bit =>
      exact congrArg₂ Sentence.bit (k (Raw.parts (Raw.parts e).2).1)
        (decodeTerm h t _ (Raw.parts (Raw.parts e).2).2)
    | _ =>
      first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (tagLength e trivial)
  | absurd => cases q <;> first | rfl | exact (Raw.apart _ _ e).elim
  | and _ _ l r =>
    cases q with
    | and =>
      exact congrArg₂ Sentence.and (l h k _ (Raw.parts (Raw.parts e).2).1)
        (r h k _ (Raw.parts (Raw.parts e).2).2)
    | _ =>
      first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (tagLength e trivial)
  | imp _ _ l r =>
    cases q with
    | imp =>
      exact congrArg₂ Sentence.imp (l h k _ (Raw.parts (Raw.parts e).2).1)
        (r h k _ (Raw.parts (Raw.parts e).2).2)
    | _ =>
      first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (tagLength e trivial)
  | allN _ l =>
    cases q with
    | allN => exact congrArg Sentence.allN (l (deeper h) k _ (Raw.parts e).2)
    | _ =>
      first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (tagLength e trivial)
  | allP _ l =>
    cases q with
    | allP => exact congrArg Sentence.allP (l h (deeper k) _ (Raw.parts e).2)
    | _ =>
      first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (tagLength e trivial)

abbrev Line := Sentence Sign Sign
abbrev Word := Pattern Sign
def code (p : Line) := p.write id id
def index (p : Line) := (code p).label

theorem unambiguous {p q : Line} (e : index p = index q) : p = q :=
  decodeFormula (f := id) (g := id) (fun _ _ h => h) (fun _ _ h => h) _ _
    (Sign.exact_label _ _ e)

end Henkin

end ReasonProblem.Diagrams.Reflection
