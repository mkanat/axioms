module
public import ScaleneSpace.Frame
public import ScaleneSpace.Strips

/-! §§9–10, external Euclidean interpretation only. Orthogonal-axis diagrams
are certificates for the stated interpretation; the spatial axioms never use
these diagrams. Compare squared separations by tiling with copies of the same
unit step. The signed-volume test compares the two sides of the determinant
expansion, so neither signed numbers nor square roots are needed. -/

@[expose] public section
namespace ScaleneSpace.Euclidean
open Strip

def tiles : Record → Record → Record
  | [], _ => []
  | _ :: a, b => b ++ tiles a b

structure Offset where
  x : Record
  y : Record
  z : Record

def square (s : Record) := tiles s s

def squared (p q : Offset) : Record :=
  square (gap p.x q.x) ++ square (gap p.y q.y) ++ square (gap p.z q.z)

def compareSides (chart : Four → Offset) (p q r s : Four) :=
  read (squared (chart p) (chart q)) (squared (chart r) (chart s))

/-- The three displacements from the origin are coplanar iff their determinant
vanishes. The two records collect the positive and negative determinant terms. -/
def coplanarAtOrigin (p q r : Offset) : Prop :=
  let volume a b c := tiles a (tiles b c)
  read (volume p.x q.y r.z ++ volume p.y q.z r.x ++ volume p.z q.x r.y)
    (volume p.z q.y r.x ++ volume p.y q.x r.z ++ volume p.x q.z r.y) = .eq

/-- Two equilateral triangles share AC. B is the origin in both diagrams. -/
def diagram (lifted : Bool) : Four → Offset
  | .a => ⟨[()],[],[()]⟩
  | .b => ⟨[],[],[]⟩
  | .c => ⟨[],[()],[()]⟩
  | .d => if lifted then ⟨[],[],[(),()]⟩ else ⟨[()],[()],[(),()]⟩

/-- The five short sides tie and BD alone exceeds them. -/
theorem diamond_ordering (lifted : Bool) :
    let cmp := compareSides (diagram lifted)
    cmp .a .b .b .c = .eq ∧ cmp .a .b .a .c = .eq ∧
    cmp .a .b .a .d = .eq ∧ cmp .a .b .c .d = .eq ∧ cmp .a .b .b .d = .lt := by
  cases lifted <;> exact ⟨rfl,rfl,rfl,rfl,rfl⟩

theorem identical_rankings (e f : Side Four) :
    compareSides (diagram false) e.first e.second f.first f.second =
    compareSides (diagram true) e.first e.second f.first f.second := by
  obtain ⟨p,q,_⟩ := e
  obtain ⟨r,s,_⟩ := f
  cases p <;> cases q <;> cases r <;> cases s <;> rfl

theorem different_spans :
    coplanarAtOrigin (diagram false .a) (diagram false .c) (diagram false .d) ∧
    ¬ coplanarAtOrigin (diagram true .a) (diagram true .c) (diagram true .d) :=
  ⟨rfl,differentOutcomes id⟩

/-- Every three distinct collinear points have their strictly longest side
between the outer points. This necessary condition alone rules out a line. -/
def HasLineOrder (chart : Four → Offset) : Prop :=
  ∃ order : Chain Four, ∀ p q r, order.before p q → order.before q r →
    compareSides chart p q p r = .lt ∧ compareSides chart q r p r = .lt

def distinguish : Four → Ordering
  | .a => .lt | .b => .eq | .c => .gt | .d => .gt

theorem excludes_line (lifted : Bool) : ¬ HasLineOrder (diagram lifted) := by
  rintro ⟨o,far⟩
  have ab : Four.a ≠ .b := fun e => differentOutcomes id (congrArg distinguish e)
  have ac : Four.a ≠ .c := fun e => differentOutcomes id (congrArg distinguish e)
  have bc : Four.b ≠ .c := fun e => differentOutcomes id (congrArg distinguish e)
  rcases o.total ab with ab | ba <;> rcases o.total bc with bc | cb
  · have h := (far _ _ _ ab bc).2; separate_outcomes
  · rcases o.total ac with ac | ca
    · have h := (far _ _ _ ac cb).1; separate_outcomes
    · have h := (far _ _ _ ca ab).1; separate_outcomes
  · rcases o.total ac with ac | ca
    · have h := (far _ _ _ ba ac).2; separate_outcomes
    · have h := (far _ _ _ bc ca).1; separate_outcomes
  · have h := (far _ _ _ cb ba).1; separate_outcomes

end ScaleneSpace.Euclidean
