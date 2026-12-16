import ReasonProblem.Ground.Convention
import ReasonProblem.Ground.Overlap

/-! Examples of a legal change of spelling, a harmless identification
of two questions, and a forbidden identification. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

def tagged (a b : I) (q : Clause) := spell a b (true :: marks q)

theorem legal_tag (ab : a ≠ b) (q : Clause) : Legal (tagged a b q) :=
  Formation.written ab _

theorem disjoint (ab : a ≠ b) {x : Term I} (g : Number a b x) :
    ¬Printed (tagged a b) x := by
  rintro ⟨q,_,e⟩
  obtain ⟨n,h⟩ := g.read
  have k := Formation.test ab (Formation.reads a b (true :: marks q)) (Formation.rates a b n)
    (e.symm.trans h.2)
  exact no_B _ _ k (.inl rfl)

theorem untag (ab : a ≠ b) {p q : Clause} (e : Regroup (tagged a b p) (tagged a b q)) :
    p = q := by
  have g : Questions.write p = Questions.write q :=
    Subtype.ext (List.cons.inj ((Formation.same_writing ab _ _).mp e)).2
  exact (Questions.read_write p).symm.trans
    ((congrArg Questions.read g).trans (Questions.read_write q))

theorem separate (ab : a ≠ b) (m : Mode) : Preserves a b m (tagged a b) :=
  sufficient ab (legal_tag ab) fun _ _ e _ => by cases untag ab e; exact Iff.rfl

def twice : Clause := ⟨_,.both .empty .empty⟩
def always : Clause := ⟨_,.eq .base .base⟩

def aliasOf : {t : Script.Kind} → Claim Closed (Option Empty) t → Clause
  | _,.empty => twice
  | t,p => ⟨t,p⟩

def shared (a b : I) (q : Clause) := tagged a b (aliasOf q.2)

def single : Script.Kind → Prop
  | .unit => True
  | _ => False

theorem distinct : never ≠ twice := by
  intro h
  have e := congrArg Sigma.fst h
  change Script.Kind.unit = Script.Kind.both .unit .unit at e
  exact Eq.mp (congrArg single e) trivial

theorem merged (a b : I) : Regroup (shared a b never) (shared a b twice) := .refl _

theorem alias_asks (m : Mode) (p : Clause) (n : Count) :
    m.asks (Questions.write p) n ↔ m.asks (Questions.write (aliasOf p.2)) n := by
  obtain ⟨s,p⟩ := p
  cases p with
  | empty =>
    have h := m.asks_write never n
    have g := m.asks_write twice n
    refine h.trans (Iff.trans ?_ g.symm)
    have k : m.wrap False ↔ m.wrap (m.wrap False ∧ m.wrap False) :=
      ⟨fun y => m.includeProof ⟨y,y⟩,fun y => m.double.mp (m.distribute.mp y).1⟩
    cases m <;> exact k
  | test | eq | both | either | give | all | witness => exact Iff.rfl

theorem harmless (ab : a ≠ b) (m : Mode) : Preserves a b m (shared a b) := by
  apply sufficient ab (fun _ => legal_tag ab _)
  intro p q e n
  have k := alias_asks m p n
  rw [untag ab e] at k
  exact k.trans (alias_asks m q n).symm

end ReasonProblem.Ground
