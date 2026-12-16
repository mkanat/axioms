import ReasonProblem.Questions.Least

/-! The form using two existential formulas. Put the negative literal
first so that the antecedent also holds in direct reasoning. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Satisfaction
open Quantity CollectionOrderSyntax Numbering Arity

open Describe Extension
def negative : Defines (fun m r d =>
    Correct m (d none) (next (here r)) ∧ ¬row m (d none) (here r) zero :
    Questions.Meaning (Option Empty) (Option Empty)) :=
  (requirements none Names.last.more).both
    (Defines.test none (Names.last.couple Names.base)).deny

def counter : Form (Option Empty) Empty := .someQ negative.text
def opposite : Form Empty Empty := .all (counter.equiv truth.deny)
def delta : Form Empty Empty := .give opposite counter.comprehension

variable {m : Mode} {D : Type} [Mode.View m D]

theorem negative_iff (g : m.Adequate D) (c : Count) :
    m.holds counter (bind absent c) (noneGiven D) ↔ ¬asked m c := by
  constructor
  · intro h e
    apply m.refuted
    apply m.map _ h
    rintro ⟨w,f⟩
    have u := (negative.correct m _ _).mp f
    exact u.2 ((forced u.1 (built m _) c (before _) zero).mpr ((supply m c).mp e))
  intro h
  obtain ⟨w,p⟩ := hasTable g (next c)
  exact m.includeProof ⟨w,(negative.correct m _ _).mpr
    ⟨p,fun k => h ((supply m c).mpr ((forced p (built m _) c (before _) zero).mp k))⟩⟩

theorem opposite_holds (g : m.Adequate D) : m.holds opposite absent (noneGiven D) :=
  fun c => (m.equivalence _ _ _ _).mpr ((negative_iff g c).trans
    ((m.denial _ _ _).trans (not_congr (uniform g c))).symm)

variable (m : Mode)

theorem not_represented (w : Writing) :
    ¬m.represents absent (noneGiven Writing) counter w := by
  intro h
  have e {s : Kind} (q : Claim Closed Empty s) :
      m.asks w (claim empty q) ↔ ¬m.interprets q absent :=
    (h _).trans ((negative_iff m.basic_adequate _).trans (not_congr (sentence m q)))
  let p := (read w).2
  cases m
  · exact Truth.no_truth (Claim.deny p)
      (fun q k b => (e q).mp b k)
      (fun q k b => b ((e q).mpr k))
  exact Truth.no_negative_truth (Claim.deny p) fun q =>
    ⟨fun k b => Mode.translated.includeProof ((e q).mp b k),
     fun u => Mode.translated.stableRead q absent fun g =>
       Mode.translated.refuted (u ((e q).mpr g))⟩

theorem misses : ¬m.holds counter.comprehension absent (noneGiven Writing) := by
  intro h
  exact m.refuted (m.map (fun ⟨w,e⟩ => not_represented m w e)
    ((m.means_comprehension _ _ counter).mp h))

def denies (z : Letter) : Page z := ⟨page (Form.test none (.var none)).deny⟩

theorem denies_iff (z : Letter) (i : Count) :
    m.atWord (denies z) i ↔ ¬z.meaning m i :=
  (denotes (z := z) (a := (Form.test none (.var none)).deny) ⟨trivial,trivial⟩ m i).trans
    (m.denial (bind absent i) (setting z) (.test none (.var none)))

theorem represents_negative :
    m.represents absent (noneGiven Extended) counter (denies letter) :=
  fun i => (denies_iff m letter i).trans (negative_iff (adequate m letter) i).symm

theorem has_negative : m.holds counter.comprehension absent (noneGiven Extended) :=
  (m.means_comprehension absent (noneGiven Extended) counter).mpr
    (m.includeProof ⟨_,represents_negative m⟩)

theorem independent_delta : Independent m delta :=
  ⟨fun ⟨p⟩ => misses m
    (detachment (a := opposite) (b := counter.comprehension) p (opposite_holds m.basic_adequate)),
   cannot_deny m (fun _ => has_negative m)⟩

end Satisfaction
end ReasonProblem.Questions
