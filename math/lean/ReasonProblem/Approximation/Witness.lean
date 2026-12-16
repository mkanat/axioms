import ReasonProblem.Approximation.Supremum

/-! Returning a counterexample when the smaller bound fails. Compare
an actual near maximizer with the weaker upper-bound test. -/
namespace ReasonProblem.Measure.Sequence
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
  Script Instructions Name
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Near (s : Sequence) (r : Code .num .num) :=
  ∀ n i, (s.term i).Within (s.term (eval r n)) (Ratio.eps n)

structure Witness (s : Sequence) where
  testAt : Locator (Bounds s.term)
  produce : Code Report .num
  above : ∀ a b, a <ᵣ b → testAt.check a b ≠ true →
    exactRatio a <ₘ s.term (eval produce (describe a,describe b))

variable {s : Sequence} {r : Code .num .num}

namespace Witness
variable (w : Witness s)

def indexAt (m n : Count) :=
  let d := Ratio.half n
  let i := prior (w.testAt.asWindow.hit m n)
  eval w.produce (describe (Ratio.grid d i),describe (Ratio.grid d (next i)))

def pick (m : Count) : Makes .num (w.indexAt m) :=
  let d := half (use .num)
  let i := previousNumber (w.testAt.asWindow.hitProgram m)
  (written w.produce).after ((grid d i).withOther (grid d (more i)))

theorem selected (m n : Count) :
    exactRatio (w.testAt.asWindow.bracket m n).low ≤ₘ s.term (w.indexAt m n) := by
  let t := w.testAt.asWindow
  let d := Ratio.half n
  let i := t.hit m n
  let value := fun j => s.term (eval w.produce
    (describe (Ratio.grid d j),describe (Ratio.grid d (next j))))
  change exactRatio (Ratio.grid d (prior i)) ≤ₘ value (prior i)
  rcases Arithmetic.split i with e|⟨j,e⟩
  · rw [e,prior_zero]
    exact ((exact_le _ _).mpr (Ratio.initial _).1).chain (bottom _)
  rw [e,prior_next]
  exact (w.above _ _ (Ratio.grid_next d j) (Window.previous_no e)).le

theorem optimizer {b : Ratio} (e : Bounds s.term b) : Near s (w.pick b.num).code := by
  intro n i
  let d := description s.term b e w.testAt
  rw [(w.pick b.num).ok]
  exact ((constructed b e w.testAt).1 i).chain ((d.name.high_bound n).chain
    (((exact_le _ _).mpr (d.name.narrow n)).chain ((exact_add _ _).2.chain
      ((w.selected _ _).add (refl _)))))

end Witness

namespace Near
variable (h : Near s r)

def ask (s : Sequence) (r : Code .num .num) (a b : Ratio) :=
  let n := Ratio.half (Ratio.between a b)
  Ratio.test ((s.term (eval r n)).lo n) a

def checker (s : Sequence) (r : Code .num .num) :
    Asks Report (fun x => ask s r (ratio x.1) (ratio x.2)) :=
  let a : Writes Report (fun x => ratio x.1) := previous Two Two
  let b : Writes Report (fun x => ratio x.2) := last Two Two
  let n := half (between a b)
  test (low (s.program.after (((written r).after n).withOther n))) a

include h in
theorem accepted {a b : Ratio} (e : a <ᵣ b) (hit : ask s r a b = true) : Bounds s.term b := by
  let n := Ratio.half (Ratio.between a b)
  let x := s.term (eval r n)
  have l : x.lo n ≤ᵣ a := (Ratio.test_iff _ _).mp hit
  intro i j _
  exact ((h n i).reply j n).chain ((((x.narrow n).chain
    (l.add (Ratio.refl _))).add (Ratio.refl _)).chain ((Ratio.assoc_add _ _ _).1.chain
      (((Ratio.refl _).add (Ratio.two_parts _).1).chain (Ratio.gap e).le)))

theorem rejected {a b : Ratio} (miss : ask s r a b ≠ true) :
    exactRatio a <ₘ s.term (eval r (Ratio.half (Ratio.between a b))) :=
  ⟨zero,_,Ratio.Lt.of_not_le (fun k => miss ((Ratio.test_iff _ _).mpr k))⟩

def atGap (r : Code .num .num) : Makes Report (fun x =>
    eval r (Ratio.half (Ratio.between (ratio x.1) (ratio x.2)))) :=
  (written r).after (half (between (previous Two Two) (last Two Two)))

def witness (h : Near s r) : Witness s :=
  ⟨⟨ask s r,checker s r,fun _ _ => h.accepted,fun _ _ _ miss g =>
    (rejected miss).not_le (g _)⟩,(atGap r).code,
    fun a b _ miss => by
      have e := (atGap r).ok (describe a,describe b)
      rw [e]
      exact rejected miss⟩

def boundFor (s : Sequence) (r : Code .num .num) :=
  (s.term (eval r zero)).hi zero +ᵣ Ratio.eps zero

include h in
theorem bound : Bounds s.term (boundFor s r) := fun i j _ => (h zero i).reply j zero

def supremum (h : Near s r) :=
  (description s.term (boundFor s r) h.bound h.witness.testAt).name

theorem least (h : Near s r) : Least s.term h.supremum :=
  constructed _ h.bound h.witness.testAt

end Near

theorem witness_iff (s : Sequence) : (∃ r, s.Near r) ↔
    (∃ b, Bounds s.term b) ∧ Nonempty (Witness s) :=
  ⟨fun ⟨_,h⟩ => ⟨⟨_,h.bound⟩,⟨h.witness⟩⟩,fun ⟨⟨_,k⟩,⟨w⟩⟩ => ⟨_,w.optimizer k⟩⟩

end ReasonProblem.Measure.Sequence

namespace ReasonProblem.Measure.Sequence
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax MeasureNotation Script Name

def Rising (s : Sequence) := ∀ i j, i ≤ₙ j → s.term i ≤ₘ s.term j
variable {s : Sequence}

theorem near_iff (h : s.Rising) (r : Code .num .num) : s.Near r ↔ s.CauchyAt r := by
  constructor
  · intro e n i j _ k
    exact Name.Le.chain (e n i) ((h _ _ k).add (refl _))
  intro e n i
  rcases split_order i (eval r n) with a|a
  · exact (h _ _ a.le).chain (grow _ _)
  exact e n i _ a (le_self _)

theorem rate_to_sup (h : s.Rising) {r : Code .num .num} (w : s.Near r) :
    s.ConvergesAt w.supremum r := by
  intro n i k
  exact ⟨(w.least.1 _).chain (grow _ _),
    w.least.2 _ (fun j => Name.Le.chain (w n j) ((h _ _ k).add (refl _)))⟩

theorem rising_iff (h : s.Rising) :
    (∃ r, s.CauchyAt r) ↔ (∃ b, Bounds s.term b) ∧ Nonempty (Witness s) :=
  (exists_congr fun r => (near_iff h r).symm).trans (witness_iff _)

end ReasonProblem.Measure.Sequence
