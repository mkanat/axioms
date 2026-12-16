import ReasonProblem.Approximation.Witness

/-! Leave the middle third unused. One strict gap distinguishes the
two possible answers at each position, regardless of later answers. -/
namespace ReasonProblem.Thirds
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def length := Attach.iterate zero Ratio.third
def width (i : Count) := Ratio.eps (length i)
def precision (i : Count) := Ratio.half (length (next i))
def left (i : Count) (a : Ratio) := a +ᵣ width (next i)
def right (i : Count) (a : Ratio) := left i a +ᵣ width (next i)
def middle (i : Count) (a : Ratio) := left i a +ᵣ Ratio.eps (precision i)

def step (i : Count) (a : Ratio) (b : Bool) := if b then right i a else a

theorem next_length (i : Count) : length (next i) = Ratio.third (length i) := rfl

theorem enough : ∀ i, i ≤ₙ length i := by
  apply Attach.every (fun i => i ≤ₙ length i) (le_self _)
  intro i ih
  have e : next (length i) ≤ₙ Ratio.third (length i) :=
    (Quantity.Le.grow_left (next (length i)) (next zero)).chain (le_sum_right (length i) _)
  exact ih.raise.chain e

theorem fits (i : Count) : width i ≤ᵣ Ratio.eps i := Ratio.smaller (enough _)

theorem narrower (i : Count) : length (next i) <ₙ precision i := by
  let n := length (next i)
  exact (Quantity.Le.grow_left (next n) zero).chain (le_sum_right n _)

theorem gap (i : Count) (a : Ratio) : left i a <ᵣ middle i a :=
  (Ratio.add_none _).2.then_lt ((Ratio.refl _).add_lt (Ratio.eps_pos _))

theorem gap_right (i : Count) (a : Ratio) : middle i a <ᵣ right i a :=
  (Ratio.refl _).add_lt (Ratio.finer (narrower i))

theorem lo_step (i : Count) (a : Ratio) (b : Bool) : a ≤ᵣ step i a b := by
  cases b
  · exact Ratio.refl _
  exact (Ratio.grow _ _).chain (Ratio.grow _ _)

theorem hi_step (i : Count) (a : Ratio) (b : Bool) :
    step i a b +ᵣ width (next i) ≤ᵣ a +ᵣ width i := by
  cases b
  · exact (Ratio.refl _).add (Ratio.third_le _)
  let d := width (next i)
  exact (((Ratio.assoc_add a d d).add (Ratio.same d)).link
    ((Ratio.assoc_add _ _ _).link ((Ratio.same a).add (Ratio.three_parts _)))).1

theorem left_le (i : Count) {a b : Ratio} (e : a ≤ᵣ b) : left i a ≤ᵣ left i b :=
  e.add (Ratio.refl _)
theorem right_le (i : Count) {a b : Ratio} (e : a ≤ᵣ b) : right i a ≤ᵣ right i b :=
  (left_le _ e).add (Ratio.refl _)

theorem step_le (i : Count) {a b : Ratio} {u v : Bool} (e : a ≤ᵣ b)
    (h : u = true → v = true) : step i a u ≤ᵣ step i b v := by
  cases u
  · exact e.chain (lo_step i b v)
  rw [h rfl]
  exact right_le _ e

end ReasonProblem.Thirds

namespace ReasonProblem.Thirds
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions

abbrev Pattern := Count → Bool
def start (b : Pattern) := Attach.recOn Ratio.none (fun i a => step i a (b i))
def finish (b : Pattern) (i : Count) := start b i +ᵣ width i

theorem extend (b : Pattern) (n : Count) : start b (next n) = step n (start b n) (b n) :=
  Attach.continue_at (P := fun _ => Ratio) _ _ n

theorem contain (b : Pattern) {m n : Count} (e : m ≤ₙ n) :
    start b m ≤ᵣ start b n ∧ finish b n ≤ᵣ finish b m := by
  obtain ⟨t,rfl⟩ := e
  suffices ∀ t, start b m ≤ᵣ start b (m +ₙ t) ∧ finish b (m +ₙ t) ≤ᵣ finish b m from this t
  apply Attach.every (fun t => start b m ≤ᵣ start b (m +ₙ t) ∧ finish b (m +ₙ t) ≤ᵣ finish b m)
  · rw [end_plus]
    exact ⟨Ratio.refl _,Ratio.refl _⟩
  intro i h
  rw [move,extend,finish,extend]
  exact ⟨h.1.chain (lo_step _ _ _),(hi_step _ _ _).chain h.2⟩

theorem compare {a b : Pattern} (h : ∀ i, a i = true → b i = true) :
    ∀ n, start a n ≤ᵣ start b n := by
  apply Attach.every (fun i => start a i ≤ᵣ start b i) (Ratio.refl _)
  intro i ih
  rw [extend,extend]
  exact step_le _ ih (h i)

theorem same_start (a b : Pattern) : ∀ n, (∀ i, i <ₙ n → a i = b i) →
    start a n = start b n := by
  apply Attach.every (fun n => (∀ i, i <ₙ n → a i = b i) → start a n = start b n)
  · exact fun _ => rfl
  intro n ih h
  rw [extend,extend,h n (before _),ih (fun i e => h i (e.then_le (le_next _)))]

theorem covered (b : Pattern) (m n : Count) : start b m ≤ᵣ finish b n := by
  rcases split_order m n with e|e
  · exact (contain b e.le).1.chain (Ratio.grow _ _)
  exact (Ratio.grow _ _).chain (contain b e).2

theorem bounded (b : Pattern) (m : Count) : start b m ≤ᵣ Ratio.one :=
  (covered b m zero).chain (Ratio.none_add Ratio.one).1

end ReasonProblem.Thirds
