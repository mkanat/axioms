import ReasonProblem.Diagrams.CommonParameters

/-! An address for every set formula with finitely many occurrences of free
letters. All addresses are Collection labels. The tags below are used only to
list syntax, with no set-theoretic interpretation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

abbrev Line := Formula Sign
abbrev Body := Formula (Option Sign)

variable {V : Type}

def code : {V : Type} → Formula V → (V → Sign) → Sign
  | _,.bot,_ => tip
  | _,.equal i j,f => fork tip (fork (f i) (f j))
  | _,.member i j,f => fork (Ink.more tip) (fork (f i) (f j))
  | _,.and p q,f => fork (Ink.more (Ink.more tip)) (fork (code p f) (code q f))
  | _,.or p q,f => fork (Ink.more (Ink.more (Ink.more tip))) (fork (code p f) (code q f))
  | _,.imp p q,f => fork (Ink.more (Ink.more (Ink.more (Ink.more tip)))) (fork (code p f) (code q f))
  | _,.all p,f => fork (Ink.more (Ink.more (Ink.more (Ink.more (Ink.more tip)))))
      (code p (Ink.push f))
  | _,.ex p,f => fork (Ink.more (Ink.more (Ink.more (Ink.more (Ink.more (Ink.more tip))))))
      (code p (Ink.push f))

private def width : Sign → Sign → Prop
  | tip,tip => True
  | fork _ x,fork _ y => width x y
  | _,_ => False

private theorem sameTag {a b x y : Sign} (e : fork a x = fork b y) (t : width a a) :
    width a b := (Raw.parts e).1 ▸ t

theorem distinct {f : V → Sign} (h : Separate f)
    (p q : Formula V) (e : code p f = code q f) : p = q := by
  induction p with
  | bot => cases q <;> first | rfl | exact (Raw.apart _ _ e).elim
  | equal i j =>
    cases q with
    | equal =>
      exact congrArg₂ Formula.equal (h (Raw.parts (Raw.parts e).2).1)
        (h (Raw.parts (Raw.parts e).2).2)
    | _ => first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (sameTag e trivial)
  | member i j =>
    cases q with
    | member =>
      exact congrArg₂ Formula.member (h (Raw.parts (Raw.parts e).2).1)
        (h (Raw.parts (Raw.parts e).2).2)
    | _ => first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (sameTag e trivial)
  | and _ _ l r =>
    cases q with
    | and =>
      exact congrArg₂ Formula.and (l h _ (Raw.parts (Raw.parts e).2).1)
        (r h _ (Raw.parts (Raw.parts e).2).2)
    | _ => first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (sameTag e trivial)
  | or _ _ l r =>
    cases q with
    | or =>
      exact congrArg₂ Formula.or (l h _ (Raw.parts (Raw.parts e).2).1)
        (r h _ (Raw.parts (Raw.parts e).2).2)
    | _ => first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (sameTag e trivial)
  | imp _ _ l r =>
    cases q with
    | imp =>
      exact congrArg₂ Formula.imp (l h _ (Raw.parts (Raw.parts e).2).1)
        (r h _ (Raw.parts (Raw.parts e).2).2)
    | _ => first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (sameTag e trivial)
  | all _ l =>
    cases q with
    | all => exact congrArg Formula.all (l (deeper h) _ (Raw.parts e).2)
    | _ => first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (sameTag e trivial)
  | ex _ l =>
    cases q with
    | ex => exact congrArg Formula.ex (l (deeper h) _ (Raw.parts e).2)
    | _ => first | exact (Raw.apart _ _ e.symm).elim | exact False.elim (sameTag e trivial)

def address (p : Line) := (code p id).label

theorem separate {p q : Line} (e : address p = address q) : p = q :=
  distinct (f := id) (fun _ _ a => a) p q (Sign.exact_label _ _ e)

end Approximation

end ReasonProblem.Diagrams.Reflection
