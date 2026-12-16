import ReasonProblem.Series.Candidates
import ReasonProblem.Finite.Choice

/-! Conversely, combine finitely many individual certificates for
the desired initial row. No simultaneous infinite choice is needed. -/
namespace ReasonProblem.Thirds.Search
open Current Quantity Selection CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

theorem before_le (a b : Pattern) : ∀ n, (∀ i, i <ₙ n → a i = true → b i = true) →
    start a n ≤ᵣ start b n := by
  apply Attach.every (fun n => (∀ i, i <ₙ n → a i = true → b i = true) →
    start a n ≤ᵣ start b n)
  · exact fun _ => Ratio.refl _
  intro n ih e
  rw [extend,extend]
  exact step_le _ (ih (fun i h => e i (h.then_le (le_next _)))) (e _ (before _))

namespace Replies
variable {s : Search} (d : Replies s) {n r : Count}

def fitsRow (r i : Count) := d.accept i (Selection.read r i)
def verified (n r : Count) := allBefore n (d.fitsRow r)
def row (r i : Count) := d.answerAt i (Selection.read r i)

theorem exists_row (n : Count) : ∃ r, d.verified n r = true := by
  obtain ⟨r,e⟩ := choose_values (indices n) (fun i k => d.accept i k = true)
    (fun _ _ => d.total _)
  exact ⟨r,(all_iff _ _).mpr fun i h => e i ((selected _ _ _).mpr ⟨h,rfl⟩)⟩

theorem holds (e : d.verified n r = true) {i : Count} (h : i <ₙ n) :
    s.Correct i (d.row r i) := d.correct _ _ ((all_iff _ _).mp e i h)

theorem occurs : ∀ n, d.verified n r = true → ¬¬s.Occurs n (start (d.row r) n) := by
  apply Attach.every (fun n => d.verified n r = true → ¬¬s.Occurs n (start (d.row r) n))
  · exact fun _ e => e ⟨zero,fun _ _ => rfl⟩
  intro i ih e k
  have prior : d.verified i r = true := (all_iff _ _).mpr fun j h =>
    (all_iff _ _).mp e j (h.then_le (le_next _))
  rw [extend] at k
  exact ih prior fun a => a.next_bit (d.holds e (before i)) k

theorem high (e : d.verified n r = true) : Bounds s.items (finish (d.row r) n) := by
  intro k
  have h := before_le (s.flag k) (d.row r) n (fun _ t a => (d.holds e t).1 (s.found a))
  exact (Name.exact_le _ _).mpr ((covered _ k n).chain (h.add (Ratio.refl _)))

theorem low (e : d.verified n r = true) {q : Ratio} (g : Bounds s.items q) :
    finish (d.row r) n ≤ᵣ q +ᵣ Ratio.eps n := by
  apply Ratio.Le.add _ (fits _)
  apply Ratio.Le.of_not_lt
  intro fail
  apply d.occurs n e
  rintro ⟨k,a⟩
  have b := (contain (s.flag (plus k n)) (le_sum_right k n)).1
  rw [a _ (le_sum _ _)] at b
  exact fail.not_le (b.chain (g _ zero zero))

def acceptRow : CheckedAt .num d.verified :=
  let i := last Two .num
  let r := (last .num .num).extend .num
  everyBefore (s := Two) (p := fun z => d.fitsRow z.2) (previous .num .num)
    (d.check.after (i.withOther (fetch r i)))

def giveAnswer : Writes Two (fun x => finish (d.row x.2) x.1) :=
  let i := last Two .num
  let r := (last .num .num).extend .num
  let t := d.read.after (i.withOther (fetch r i))
  let n := previous .num .num
  Measure.plus (compile (s := Two) (b := fun z => d.row z.2) n t) (small n)

def estimates : Estimates s :=
  ⟨d.verified,fun n r => finish (d.row r) n,d.acceptRow,d.giveAnswer,d.exists_row,
    fun _ _ => d.high,fun _ _ e _ => d.low e⟩

end Replies

theorem certificates (s : Search) : Nonempty s.Estimates ↔ Nonempty s.Replies :=
  ⟨fun ⟨e⟩ => ⟨e.recover⟩,fun ⟨r⟩ => ⟨r.estimates⟩⟩

end ReasonProblem.Thirds.Search
