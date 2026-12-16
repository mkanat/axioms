import ReasonProblem.Series.Prefix

/-! A convergence rate locates actual witnesses of every successful
search. Conversely, sum sufficient search bounds over the requested
positions to get a rate. -/
namespace ReasonProblem.Thirds.Search
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {s : Search} {r : Code .num .num} {i j k : Count}

theorem late (h : s.Appears i) (m : Count) : ∃ j, m ≤ₙ j ∧ i <ₙ j ∧ s.flag j i = true := by
  obtain ⟨k,t⟩ := h
  exact ⟨m +ₙ (next i +ₙ next k),le_sum _ _,
    (le_sum _ _).chain (le_sum_right _ _),
    (s.early _ _).mpr ⟨k,(le_sum_right _ _).chain (le_sum_right _ _),t⟩⟩

theorem missed (e : s.flag k i = false) (h : s.Appears i) :
    ∃ m, k ≤ₙ m ∧ s.current k +ᵣ Ratio.eps (precision i) <ᵣ s.current m := by
  obtain ⟨m,b,c,t⟩ := late h k
  have u := right_le i (compare (s.stays b) i)
  exact ⟨m,b,((s.below e).add (Ratio.refl _)).then_lt
    ((gap_right _ _).then_le (u.chain (s.above c t)))⟩

def stage (r : Code .num .num) : Makes .num (fun i => eval r (precision i)) :=
  (written r).after (fine (use .num))

theorem bounds_search (h : s.sequence.CauchyAt r) : s.Bound (stage r).code := by
  intro i u
  rw [(stage r).ok i]
  let k := eval r (precision i)
  cases e : s.flag k i
  · obtain ⟨m,b,t⟩ := missed e u
    have v : (s.items m).Within (s.items k) (Ratio.eps (precision i)) :=
      h _ _ _ b (le_self _)
    exact (t.not_le (v.reply zero zero)).elim
  rfl

def combined (r : Code .num .num) :=
  Attach.recOn zero (fun n j => next (j +ₙ eval r n))

theorem more_at (r : Code .num .num) (n : Count) :
    combined r (next n) = next (combined r n +ₙ eval r n) :=
  Attach.continue_at (P := fun _ => Count) _ _ n

theorem sufficient (r : Code .num .num) :
    ∀ n, n ≤ₙ combined r n ∧ ∀ i, i <ₙ n → eval r i ≤ₙ combined r n := by
  apply Attach.every (fun n => n ≤ₙ combined r n ∧ ∀ i, i <ₙ n → eval r i ≤ₙ combined r n)
  · exact ⟨le_self _,fun i h => (not_lt_zero i h).elim⟩
  intro n h
  rw [more_at]
  refine ⟨(h.1.chain (le_sum _ _)).raise,?_⟩
  intro i k
  rcases (lt_next.mp k).cases with e|e
  · rw [e]
    exact (le_sum_right _ _).chain (le_next _)
  exact (h.2 _ e).chain ((le_sum _ _).chain (le_next _))

def combine (r : Code .num .num) : Makes .num (combined r) :=
  repeatFor (s := .num) (t := .num) (step := fun _ n j => next (j +ₙ eval r n))
    (use .num) (value _ zero)
    (more (add (result _ _) ((written r).after (index _ _))))

theorem Bound.agrees (h : s.Bound r) {n : Count} (a : combined r n ≤ₙ i)
    (b : combined r n ≤ₙ j) : start (s.flag i) n = start (s.flag j) n := by
  apply same_start
  intro k e
  have v := (sufficient r n).2 k e
  exact same_answer ⟨fun t =>
    s.stays (v.chain b) _ (h k (s.found t)),
    fun t => s.stays (v.chain a) _ (h k (s.found t))⟩

theorem Bound.cauchy (h : s.Bound r) : s.sequence.CauchyAt (combine r).code := by
  intro n i j a b
  rw [(combine r).ok n] at a b
  have k := covered (s.flag i) i n
  change s.current i ≤ᵣ start (s.flag i) n +ᵣ width n at k
  rw [h.agrees a b] at k
  have t : s.current i ≤ᵣ s.current j +ᵣ Ratio.eps n :=
    k.chain (((contain _ ((sufficient _ _).1.chain b)).1).add (fits _))
  exact Name.within (fun _ _ => t)

theorem rate_iff (s : Search) : (∃ r, s.sequence.CauchyAt r) ↔ ∃ r, s.Bound r :=
  ⟨fun ⟨_,h⟩ => ⟨_,bounds_search h⟩,fun ⟨_,h⟩ => ⟨_,h.cauchy⟩⟩

theorem witness_iff (s : Search) :
    Nonempty (Sequence.Witness s.sequence) ↔ ∃ r, s.Bound r :=
  (Iff.intro (fun h => (Sequence.rising_iff s.rising).mpr ⟨⟨Ratio.one,s.cap⟩,h⟩)
    (fun h => ((Sequence.rising_iff s.rising).mp h).2)).trans s.rate_iff

end ReasonProblem.Thirds.Search
