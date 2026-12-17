import ReasonProblem.Diagrams.Extension

/-! The initial language need not include any numerical relations at all. Add
just the tests derived from Collection writings and carry the two given
formulas along unchanged in meaning. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {O V D N : Type} {E M : D → D → Prop} {r : Law O}

abbrev Extra (O : Type) := Option (Option (Option (Option O)))

def includeSymbol (o : O) : Extra O := some (some (some (some o)))

def supplement (r : Law O) : Law (Extra O)
  | none,i,_,_ => i = zero
  | some none,i,j,_ => j = next i
  | some (some none),i,j,_ => Quantity.Lt i j
  | some (some (some none)),i,j,k => k = Selection.key i j
  | some (some (some (some o))),i,j,k => r o i j k

def spellingTests (r : Law O) : Numerals (supplement r) :=
  ⟨none,some none,some (some none),some (some (some none)),
   fun _ => Iff.rfl,fun _ _ => Iff.rfl,fun _ _ => Iff.rfl,fun _ _ _ => Iff.rfl⟩

def includeTests : {N V : Type} → Query O N V → Query (Extra O) N V
  | _,_,.atom o i j k => .atom (includeSymbol o) i j k
  | _,_,.bit u i => .bit u i
  | _,_,.bot => .bot
  | _,_,.and p q => .and (includeTests p) (includeTests q)
  | _,_,.or p q => .or (includeTests p) (includeTests q)
  | _,_,.imp p q => .imp (includeTests p) (includeTests q)
  | _,_,.exN p => .exN (includeTests p)
  | _,_,.allN p => .allN (includeTests p)
  | _,_,.exP p => .exP (includeTests p)
  | _,_,.allP p => .allP (includeTests p)

theorem unchanged (q : Query O N V) (n : N → Count) (v : V → Bit) :
    Eval (supplement r) (includeTests q) n v ↔ Eval r q n v := by
  induction q with
  | atom => exact Iff.rfl
  | bit => exact Iff.rfl
  | bot => exact Iff.rfl
  | and _ _ h k => exact and_congr (h _ _) (k _ _)
  | or _ _ h k => exact or_congr (h _ _) (k _ _)
  | imp _ _ h k => exact imp_congr (h _ _) (k _ _)
  | allN _ ih | allP _ ih => exact forall_congr' fun _ => ih _ _
  | exN _ ih | exP _ ih => exact exists_congr fun _ => ih _ _

namespace Scheme
variable (A : Scheme M r V) (B : OldPart E M)

def includeNumerals : Scheme M (supplement r) V where
  names := A.names
  onto := A.onto
  congruent := A.congruent
  agrees := A.agrees
  bits := A.bits
  params := A.params
  domain := includeTests A.domain
  incidence := includeTests A.incidence
  valid := fun s => (unchanged _ _ _).trans (A.valid s)
  incident := fun s c y h => (unchanged _ _ _).trans (A.incident s c y h)

include A in
theorem incompatibility (op : Context O) (args : Context V) (ex : Extensional M)
    {w p : D} (h : B.copy omega w) (k : HasPower M w p) : ¬LimitedSeparation E M :=
  A.includeNumerals.obstruction B (.add (.add (.add (.add op)))) args (spellingTests r) ex h k

include A B in
theorem no_joint_interpretation (op : Context O) (args : Context V)
    (ex : Extensional M) (sep : LimitedSeparation E M) :
    ¬∀ a, ∃ b, HasPower M a b := by
  intro all
  obtain ⟨w,h⟩ := B.total omega
  obtain ⟨p,k⟩ := all w
  exact A.incompatibility B op args ex h k sep

end Scheme

end ReasonProblem.Diagrams.Coding
