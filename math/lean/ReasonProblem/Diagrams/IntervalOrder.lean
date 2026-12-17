import ReasonProblem.Diagrams.IntervalEvidence

/-! Classify a single position and then compare two paths by passing the second
path through reflection. A common outside instruction contributes only a tie
and preserves each strict comparison. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Axis

variable {s : Sign} (F : Axis s) {x y z : Sign}

theorem distribute (a : Form s x) (b : Form s y) (c : Form s z) :
    Space.Same s (bracket x (bracket y z)) (bracket (bracket x y) (bracket x z)) :=
  .chain (.joint (.rev (.repeatAt a)) (.self (.joint b c))) (.exchange a a b c)

def leftWins : (p : Path) → F.Evidence (F.mark (.left p)) .left
  | .center => .withTie false (F.onA.group F.onM) .first .middle
  | .left p => .together false (F.onA.group (F.onMark _)) .first (leftWins p)
  | .right p =>
    .move (distribute F.formA F.formB (F.formMark p)).rev
      (Evidence.addMiddle (d := false) (leftWins p) (F.onMark (.left p)))

def rightWins : (p : Path) → F.Evidence (F.mark (.right p)) .right
  | .center => .withTie true (F.onB.group F.onM) .second .middle
  | .right p => .together true (F.onB.group (F.onMark _)) .second (rightWins p)
  | .left p =>
    .move ((distribute F.formB F.formA (F.formMark p)).chain
      (.joint (.swap F.formB F.formA) (.self (F.formMark (.right p))))).rev
      (Evidence.addMiddle (d := true) (rightWins p) (F.onMark (.right p)))

def joint (p q : Path) := bracket (F.mark p) (F.mark q.mirror)

theorem onJoint (p q : Path) : F.On (F.joint p q) :=
  (F.onMark _).group (F.onMark _)

theorem matchedLeft (p q : Path) :
    Space.Same s (F.joint (.left p) (.left q)) (bracket F.M (F.joint p q)) :=
  .exchange F.formA (F.formMark p) F.formB (F.formMark q.mirror)

theorem matchedRight (p q : Path) :
    Space.Same s (F.joint (.right p) (.right q)) (bracket F.M (F.joint p q)) :=
  .chain (.exchange F.formB (F.formMark p) F.formA (F.formMark q.mirror))
    (.joint (.swap F.formB F.formA) (.self (F.onJoint p q).form))

def towardCenter {t : Response} {x : Sign} (g : F.Evidence x t) (h : F.On x)
    (m : t = .tie → Space.Same s x F.M) :
    F.Evidence (bracket F.M x) t := by
  cases t with
  | left => exact Evidence.addMiddle (d := false) g h
  | right => exact Evidence.addMiddle (d := true) g h
  | tie =>
    have k : Space.Same s (bracket F.M x) F.M :=
      .chain (.joint (.self F.formM) (m rfl)) (.repeatAt F.formM)
    exact .move k.rev .middle

def compare : Path → Path → Response
  | .center,.center => .tie
  | .center,.left _ => .right
  | .center,.right _ => .left
  | .left _,.center => .left
  | .right _,.center => .right
  | .left p,.left q => compare p q
  | .right p,.right q => compare p q
  | .left _,.right _ => .left
  | .right _,.left _ => .right

def isTie : Response → Prop
  | .tie => True
  | .left | .right => False

theorem equalPaths (p q : Path) (e : compare p q = .tie) : p = q := by
  have u : isTie (compare p q) := (congrArg isTie e).mpr trivial
  clear e
  induction p generalizing q with
  | center =>
    cases q with
    | center => rfl
    | left | right => exact False.elim u
  | left _ l =>
    cases q with
    | left => exact congrArg Path.left (l _ u)
    | center | right => exact False.elim u
  | right _ l =>
    cases q with
    | right => exact congrArg Path.right (l _ u)
    | center | left => exact False.elim u

theorem equalTie (p : Path) : compare p p = .tie := by
  induction p with
  | center => rfl
  | left _ l | right _ l => exact l

theorem atTie (p q : Path) (g : compare p q = .tie) : Space.Same s (F.joint p q) F.M := by
  cases equalPaths p q g
  exact Path.reflected F.formA F.formB p

def readPair : (p q : Path) → F.Evidence (F.joint p q) (compare p q)
  | .center,.center => .move (.rev (.repeatAt F.formM)) .middle
  | .center,.left q =>
    Evidence.addMiddle (d := true) (F.rightWins q.mirror) (F.onMark (.right q.mirror))
  | .center,.right q =>
    Evidence.addMiddle (d := false) (F.leftWins q.mirror) (F.onMark (.left q.mirror))
  | .left p,.center => .withTie false (F.onJoint _ _) (F.leftWins p) .middle
  | .right p,.center => .withTie true (F.onJoint _ _) (F.rightWins p) .middle
  | .left p,.left q =>
    .move (F.matchedLeft p q).rev (F.towardCenter (readPair p q) (F.onJoint p q) (F.atTie p q))
  | .right p,.right q =>
    .move (F.matchedRight p q).rev (F.towardCenter (readPair p q) (F.onJoint p q) (F.atTie p q))
  | .left p,.right q => .together false (F.onJoint _ _) (F.leftWins p) (F.leftWins q.mirror)
  | .right p,.left q => .together true (F.onJoint _ _) (F.rightWins p) (F.rightWins q.mirror)

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
