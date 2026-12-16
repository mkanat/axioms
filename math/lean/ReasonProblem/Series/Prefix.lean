import ReasonProblem.Series.Search

/-! A proposed prefix cannot be ruled out. This is the exact negative
fact used below. No choice of a simultaneous stabilization time and
no decision about an unbounded search enters the program. -/
namespace ReasonProblem.Thirds.Search
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {s : Search} {i : Count} {a : Ratio}
abbrev Prediction := Count → Ratio → Bool

def Occurs (s : Search) (i : Count) (a : Ratio) :=
  ∃ k, ∀ j, k ≤ₙ j → start (s.flag j) i = a

def Correct (s : Search) (i : Count) (b : Bool) :=
  (s.Appears i → b = true) ∧ (¬s.Appears i → b ≠ true)

def Local (s : Search) (q : Prediction) :=
  ∀ i a, s.Occurs i a → s.Correct i (q i a)

theorem Occurs.later (e : s.Occurs i a) {j : Count} (t : s.check i j = true) :
    s.Occurs (next i) (step i a true) := by
  obtain ⟨k,h⟩ := e
  refine ⟨plus k (next j),?_⟩
  intro n u
  have f := (s.early n i).mpr ⟨j,(le_sum_right _ _).chain u,t⟩
  rw [extend,h n ((le_sum _ _).chain u),f]

theorem Occurs.absent (e : s.Occurs i a) (t : ¬s.Appears i) :
    s.Occurs (next i) (step i a false) := by
  obtain ⟨k,h⟩ := e
  refine ⟨k,?_⟩
  intro j u
  rw [extend,h j u,s.never t]

theorem Occurs.next_bit (e : s.Occurs i a) {b : Bool} (h : s.Correct i b) :
    ¬¬s.Occurs (next i) (step i a b) := by
  intro fail
  have missing : ¬s.Appears i := by
    rintro ⟨j,t⟩
    rw [h.1 ⟨j,t⟩] at fail
    exact fail (e.later t)
  cases b
  · exact fail (e.absent missing)
  exact h.2 missing rfl

theorem local_prefix {q : Prediction} (h : s.Local q) :
    ∀ i, ¬¬s.Occurs i (follow q i) := by
  apply Attach.every (fun i => ¬¬s.Occurs i (follow q i))
  · exact fun k => k ⟨zero,fun _ _ => rfl⟩
  intro n ih k
  rw [follow_next] at k
  exact ih fun e => e.next_bit (h n _ e) k

theorem local_answer {q : Prediction} (h : s.Local q) (n : Count) :
    s.Correct n (q n (follow q n)) := by
  have k := local_prefix h n
  constructor
  · intro t
    cases v : q n (follow q n)
    · exact (k (fun e => Bool.false_ne_true (v.symm.trans ((h n _ e).1 t)))).elim
    rfl
  exact fun t u => k (fun e => (h n _ e).2 t u)

namespace Decision
variable (d : Decision s)

theorem occurs (n : Count) : ¬¬s.Occurs n (start d.answer n) :=
  local_prefix (s := s) (q := fun i _ => d.answer i)
    (fun i _ _ => ⟨d.yes i,d.no i⟩) n

theorem least : Least s.items (names d.program) := by
  constructor
  · intro k _ n
    exact (compare (a := s.flag k) (b := d.answer)
      (fun i t => d.yes _ (s.found t)) k).chain (covered _ _ n)
  intro x h i j
  apply Ratio.Le.of_not_lt
  intro g
  apply d.occurs i
  rintro ⟨k,e⟩
  let m := plus k i
  have u : start d.answer i ≤ᵣ s.current m := by
    rw [← e m (le_sum _ _)]
    exact (contain _ (le_sum_right _ _)).1
  exact g.not_le (u.chain (h m zero j))

end Decision
end ReasonProblem.Thirds.Search

namespace ReasonProblem.Thirds.Search
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions

variable {s : Search} {i : Count} {a : Ratio}

theorem Occurs.bound (e : s.Occurs i a) (h : ¬s.Appears i) :
    Bounds s.items (left i a) := by
  obtain ⟨j,u⟩ := e
  intro k
  apply (Name.exact_le _ _).mpr
  let m := plus j k
  rw [← u m (le_sum _ _)]
  exact (s.grows (le_sum_right _ _)).chain (s.below (s.never h m))

theorem Occurs.exceeds (e : s.Occurs i a) (h : s.Appears i) :
    ¬Bounds s.items (middle i a) := by
  obtain ⟨j,u⟩ := e
  obtain ⟨k,t⟩ := h
  let m := plus j (plus (next k) (next i))
  have m₁ : j ≤ₙ m := le_sum _ _
  have m₂ : k <ₙ m := (le_sum _ _).chain (le_sum_right _ _)
  have m₃ : i <ₙ m := (le_sum_right _ _).chain (le_sum_right _ _)
  have b := s.above m₃ ((s.early _ _).mpr ⟨k,m₂,t⟩)
  rw [u m m₁] at b
  exact fun g => (gap_right i a).not_le (b.chain (g m zero zero))

def predict (l : Locator (Bounds s.items)) : Prediction :=
  fun i a => !(l.check (left i a) (middle i a))

theorem sound (l : Locator (Bounds s.items)) : s.Local (predict l) := by
  intro i a e
  constructor
  · exact fun h => (negate_iff _).mpr fun k => e.exceeds h (l.yes _ _ (gap i a) k)
  exact fun h k => l.no _ _ (gap i a) ((negate_iff _).mp k) (e.bound h)

def guess (l : Locator (Bounds s.items)) {t : Kind} {n : Value t → Count} {r : Value t → Ratio}
    (j : Makes t n) (a : Writes t r) : Asks t (fun x => predict l (n x) (r x)) :=
  negate (l.program.after ((lower j a).withOther (center j a)))

def readPrefix (l : Locator (Bounds s.items)) : Writes .num (follow (predict l)) :=
  let a : Writes (Loop .num Two) (fun x => ratio x.2.2) := result _ _
  make (s := .num) (b := fun _ => predict l) (use .num) (guess l (index _ _) a)

def recover (l : Locator (Bounds s.items)) : Decision s :=
  ⟨fun i => predict l i (follow (predict l) i),guess l (use .num) (readPrefix l),
    fun i => (local_answer (sound l) i).1,fun i => (local_answer (sound l) i).2⟩

theorem name_iff (s : Search) : (∃ x, Least s.items x) ↔ Nonempty s.Decision :=
  ⟨fun ⟨_,h⟩ => ⟨recover h.locator⟩,fun ⟨d⟩ => ⟨_,d.least⟩⟩

end ReasonProblem.Thirds.Search
