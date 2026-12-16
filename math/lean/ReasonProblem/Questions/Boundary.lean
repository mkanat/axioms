import ReasonProblem.Questions.Truth

/-! Existential and universal formulations of the same test
agree at *all* numerical inputs. The agreement is forced in any
interpretation realizing arithmetic comprehension. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Satisfaction
open Quantity CollectionOrderSyntax Numbering Arity

open Describe

def universal : Defines (fun m r d =>
    Correct m (d none) (next (here r)) → row m (d none) (here r) zero :
    Questions.Meaning (Option Empty) (Option Empty)) :=
  (requirements none Names.last.more).give
    (Defines.test none (Names.last.couple Names.base))

def allTables : Form (Option Empty) Empty := .every universal.text
def equivalence : Form Empty Empty := .all (truth.equiv allTables)
def conditional : Form Empty Empty := .give equivalence truth.comprehension

abbrev noneGiven (D : Type) : Empty → D := Empty.elim
variable {m : Mode} {D : Type} [Mode.View m D]

theorem inherits (g : m.Adequate D) (w : Writing) :
    ∃ z : D, ∀ i, m.atWord z i ↔ m.asks w i := by
  obtain ⟨z,h⟩ := g absent (noneGiven D) (includeClaim Empty (read w).2) (standard _ _)
  exact ⟨z,fun i => (h i).trans (m.included _ _ _)⟩

theorem hasTable (g : m.Adequate D) (n : Count) :
    ∃ z : D, Correct m (m.atWord z) n := by
  obtain ⟨z,h⟩ := inherits g (table n)
  have e : SameBelow m (m.atWord z) (m.asks (table n)) n := fun i _ j => h (key i j)
  exact ⟨z,fun c b t => (e c b t).trans
    (((built m n) c b t).trans (e.test b.le t).symm)⟩

theorem uniform (g : m.Adequate D) (c : Count) :
    m.holds truth (bind absent c) (noneGiven D) ↔ asked m c := by
  apply Iff.trans _ (supply m c).symm
  constructor
  · intro u
    apply m.stableAsk
    apply m.map _ u
    rintro ⟨w,e⟩
    have p := (request.correct m (bind absent c) (bind (noneGiven D) w)).mp e
    exact (forced p.1 (built m _) c (before _) zero).mp p.2
  intro y
  obtain ⟨w,p⟩ := hasTable g (next c)
  exact m.includeProof ⟨w,(request.correct m _ _).mpr
    ⟨p,(forced p (built m _) c (before _) zero).mpr y⟩⟩

theorem universal_iff (g : m.Adequate D) (c : Count) :
    m.holds allTables (bind absent c) (noneGiven D) ↔ asked m c := by
  apply Iff.trans _ (supply m c).symm
  constructor
  · intro u
    obtain ⟨w,p⟩ := hasTable g (next c)
    have k := (universal.correct m (bind absent c) (bind (noneGiven D) w)).mp (u w)
    exact (forced p (built m _) c (before _) zero).mp (k p)
  intro y w
  apply (universal.correct m (bind absent c) (bind (noneGiven D) w)).mpr
  intro p
  exact (forced p (built m _) c (before _) zero).mpr y

theorem coincide (g : m.Adequate D) :
    m.holds equivalence absent (noneGiven D) :=
  fun c => (m.equivalence _ _ _ _).mpr ((uniform g c).trans (universal_iff g c).symm)

theorem fails_universal (m : Mode) :
    ¬m.holds allTables.comprehension absent (noneGiven Writing) := by
  intro h
  have u := (m.means_comprehension _ _ allTables).mp h
  apply m.refuted
  apply m.map _ u
  rintro ⟨w,v⟩
  exact omitted m w fun i => (v i).trans (universal_iff m.basic_adequate i)

theorem detachment {a b : Form Empty Empty} {m : Mode}
    (p : Proof m .yes (.give a b)) (e : m.holds a absent (noneGiven Writing)) :
    m.holds b absent (noneGiven Writing) :=
  p.proven absent (noneGiven Writing) e

theorem no_conditional (m : Mode) : ¬Nonempty (Proof m .yes conditional) :=
  fun ⟨p⟩ => fails m (detachment (a := equivalence) (b := truth.comprehension) p (coincide m.basic_adequate))

theorem no_universal (m : Mode) : ¬Nonempty (Proof m .yes allTables.comprehension) :=
  fun ⟨p⟩ => fails_universal m (p.proven absent (noneGiven Writing))

end Satisfaction
end ReasonProblem.Questions
