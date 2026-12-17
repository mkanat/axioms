import ReasonProblem.Diagrams.ParticipantGrammar

/-! The accepted marks are exactly the finite inferences in the paper's
arithmetic-free description language. No correspondence with real-valued
weights is used. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

inductive Listed : Sign → Sign → Prop where
  | here (i s) : Listed (fork i s) i
  | more (j) {s i} : Listed s i → Listed (fork j s) i

inductive Form (s : Sign) : Sign → Prop where
  | single {i} : Listed s i → Form s (point i)
  | joint {x y} : Form s x → Form s y → Form s (bracket x y)

inductive Uses : Sign → Sign → Prop where
  | one (i) : Uses (point i) i
  | left {x i} (y) : Uses x i → Uses (bracket x y) i
  | right (x) {y i} : Uses y i → Uses (bracket x y) i

inductive Same (s : Sign) : Sign → Sign → Prop where
  | self {x} : Form s x → Same s x x
  | rev {x y} : Same s x y → Same s y x
  | chain {x y z} : Same s x y → Same s y z → Same s x z
  | joint {x y u v} : Same s x u → Same s y v → Same s (bracket x y) (bracket u v)
  | swap {x y} : Form s x → Form s y → Same s (bracket x y) (bracket y x)
  | exchange {x y u v} : Form s x → Form s y → Form s u → Form s v →
    Same s (bracket (bracket x y) (bracket u v)) (bracket (bracket x u) (bracket y v))
  | repeatAt {x} : Form s x → Same s (bracket x x) x

inductive Later (p y : Sign) : Sign → Prop where
  | once : Later p y (bracket p y)
  | next {t} : Later p y t → Later p y (bracket t y)

def accepts : Sign → Prop
  | .fork Ink.name (.fork s i) => Listed s i
  | .fork Ink.literal (.fork s p) => Form s p
  | .fork Ink.pair (.fork p i) => Uses p i
  | .fork Ink.same (.fork s (.fork p q)) => Same s p q
  | .fork Ink.asks (.fork p (.fork y t)) => Later p y t
  | _ => False

theorem closed : Closed signs grammar accepts :=
  ⟨⟨Listed.here,fun j _ _ => Listed.more j⟩,
    ⟨fun _ _ => Form.single,fun _ _ _ => Form.joint⟩,
    ⟨Uses.one,fun _ y _ => Uses.left y,fun x _ _ => Uses.right x⟩,
    ⟨fun _ _ => Same.self,fun _ _ _ => Same.rev,fun _ _ _ _ => Same.chain,
      fun _ _ _ _ _ => Same.joint⟩,
    ⟨fun _ _ _ => Same.swap,fun _ _ _ _ _ => Same.exchange,fun _ _ => Same.repeatAt⟩,
    fun _ _ => Later.once,fun _ _ _ => Later.next⟩

theorem read {z} (h : Written grammar z) : accepts z :=
  (actual _).mp h accepts trivial closed

private theorem start : Closed signs grammar (Written grammar) := written_closed _

variable {s i p q y t : Sign}

theorem listed_iff : Written grammar (listed s i) ↔ Listed s i := by
  refine ⟨read,?_⟩
  intro h
  induction h with
  | here => exact start.1.1 _ _
  | more _ _ ih => exact start.1.2 _ _ _ ih

theorem form_iff : Written grammar (form s p) ↔ Form s p := by
  refine ⟨read,?_⟩
  intro h
  induction h with
  | single z => exact start.2.1.1 _ _ (listed_iff.mpr z)
  | joint _ _ l r => exact start.2.1.2 _ _ _ l r

theorem uses_iff : Written grammar (uses p i) ↔ Uses p i := by
  refine ⟨read,?_⟩
  intro h
  induction h with
  | one => exact start.2.2.1.1 _
  | left _ _ k => exact start.2.2.1.2.1 _ _ _ k
  | right _ _ k => exact start.2.2.1.2.2 _ _ _ k

theorem same_iff : Written grammar (same s p q) ↔ Same s p q := by
  refine ⟨read,?_⟩
  intro h
  have e : Closed signs equivalence (Written grammar) := start.2.2.2.1
  have g : Closed signs regroup (Written grammar) := start.2.2.2.2.1
  induction h with
  | self z => exact e.1 _ _ (form_iff.mpr z)
  | rev _ j => exact e.2.1 _ _ _ j
  | chain _ _ a b => exact e.2.2.1 _ _ _ _ a b
  | joint _ _ a b => exact e.2.2.2 _ _ _ _ _ a b
  | swap a b => exact g.1 _ _ _ (form_iff.mpr a) (form_iff.mpr b)
  | exchange a b c d =>
    exact g.2.1 _ _ _ _ _ (form_iff.mpr a) (form_iff.mpr b)
      (form_iff.mpr c) (form_iff.mpr d)
  | repeatAt a => exact g.2.2 _ _ (form_iff.mpr a)

theorem later_iff : Written grammar (later p y t) ↔ Later p y t := by
  refine ⟨read,?_⟩
  intro h
  induction h with
  | once => exact start.2.2.2.2.2.1 _ _
  | next _ k => exact start.2.2.2.2.2.2 _ _ _ k

end Space

end ReasonProblem.Diagrams.Reflection
