import ReasonProblem.Approximation.Names

/-! A finite correction for arbitrary proposed replies. Keep a
reply if it meets its own error bound and is consistent with the
earlier retained replies. Otherwise use a point already in their
common interval. -/
namespace ReasonProblem.Measure.Repair
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Good (x : Band) (i : Count) :=
  x.low ≤ᵣ x.high ∧ x.high ≤ᵣ x.low +ᵣ Ratio.eps i

def Fits (x y : Band) := x.low ≤ᵣ y.high ∧ y.low ≤ᵣ x.high

def meets (x y : Band) := Ratio.test x.low y.high && Ratio.test y.low x.high

theorem fits (x y : Band) : meets x y = true ↔ Fits x y :=
  (both_iff _ _).trans (and_congr (Ratio.test_iff _ _) (Ratio.test_iff _ _))

theorem good (x : Band) (i : Count) : Measure.inspect x x i = true ↔ Good x i :=
  (both_iff _ _).trans (and_congr (Ratio.test_iff _ _) (Ratio.test_iff _ _))

def initial (x : Band) :=
  if Measure.inspect x x zero then x else ⟨Ratio.none,Ratio.none⟩

def pick (b x : Band) (i : Count) :=
  if Measure.inspect x x i && meets b x then x else ⟨b.low,b.low⟩

def cut (b x : Band) : Band := ⟨Ratio.max b.low x.low,Ratio.min b.high x.high⟩

theorem begins (x : Band) : Good (initial x) zero := by
  unfold initial
  split
  · exact (good _ _).mp ‹_›
  exact ⟨Ratio.refl _,Ratio.grow _ _⟩

theorem picked {b : Band} (e : b.low ≤ᵣ b.high) (x : Band) (i : Count) :
    Good (pick b x i) i ∧ Fits b (pick b x i) := by
  unfold pick
  split
  · rename_i t
    obtain ⟨r,k⟩ := (both_iff _ _).mp t
    exact ⟨(good _ _).mp r,(fits _ _).mp k⟩
  exact ⟨⟨Ratio.refl _,Ratio.grow _ _⟩,Ratio.refl _,e⟩

theorem nonempty {b x : Band} (e : b.low ≤ᵣ b.high) (h : x.low ≤ᵣ x.high)
    (k : Fits b x) : (cut b x).low ≤ᵣ (cut b x).high :=
  Ratio.max_le (Ratio.le_min e k.1) (Ratio.le_min k.2 h)

variable (f : Count → Band)

def advance (i : Count) (y : Value Report) :=
  showBand (cut (band y) (pick (band y) (f (next i)) (next i)))

def state := Attach.recOn (showBand (initial (f zero))) (advance f)
def room (i : Count) := band (state f i)

def answer (n : Count) :=
  if isFirst n then initial (f zero)
  else pick (room f (prior n)) (f n) n

theorem start : answer f zero = initial (f zero) := rfl

theorem advance_at (n : Count) : answer f (next n) =
    pick (room f n) (f (next n)) (next n) :=
  congrArg (fun i => pick (room f i) (f (next n)) (next n)) (prior_next n)

theorem intersection (n : Count) : room f (next n) = cut (room f n) (answer f (next n)) := by
  rw [advance_at]
  exact congrArg band (Attach.continue_at (P := fun _ => Value Report)
    (showBand (initial (f zero))) (advance f) n)

theorem safe : ∀ n, Good (answer f n) n ∧ (room f n).low ≤ᵣ (room f n).high := by
  apply Attach.every
  · exact ⟨begins _,(begins _).1⟩
  intro n h
  rw [intersection,advance_at]
  have k := picked h.2 (f (next n)) (next n)
  exact ⟨k.1,nonempty h.2 k.1.1 k.2⟩

theorem retained : ∀ n i, i ≤ₙ n →
    (answer f i).low ≤ᵣ (room f n).low ∧ (room f n).high ≤ᵣ (answer f i).high := by
  apply Attach.every
  · intro i e
    rw [zero_iff e]
    exact ⟨Ratio.refl _,Ratio.refl _⟩
  intro n h i e
  rw [intersection]
  rcases e.cases with rfl|l
  · exact ⟨Ratio.max_hi _ _,Ratio.min_hi _ _⟩
  obtain ⟨a,b⟩ := h i (lt_next.mp l)
  exact ⟨a.chain (Ratio.max_lo _ _),(Ratio.min_lo _ _).chain b⟩

theorem valid : Valid (answer f) := by
  refine ⟨?_,fun i => (safe f i).1.2⟩
  intro i j
  exact (retained f _ i (le_sum _ j)).1.chain
    ((safe f _).2.chain (retained f _ j (le_sum_right i _)).2)

end ReasonProblem.Measure.Repair

namespace ReasonProblem.Measure.Repair
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax

/-- The checks need only have succeeded on a finite prefix. -/
def Through (f : Count → Band) (m : Count) :=
  ∀ i, i ≤ₙ m → ∀ j, j ≤ₙ m → Measure.inspect (f i) (f j) i = true

variable {f : Count → Band} {m : Count}

theorem keep (e : Through f m) : ∀ n, n ≤ₙ m →
    answer f n = f n ∧ ∀ j, j ≤ₙ m → Fits (room f n) (f j) := by
  have pairs (i j : Count) (hi : i ≤ₙ m) (hj : j ≤ₙ m) : Fits (f i) (f j) :=
    ⟨(Ratio.test_iff _ _).mp ((both_iff _ _).mp (e i hi j hj)).1,
     (Ratio.test_iff _ _).mp ((both_iff _ _).mp (e j hj i hi)).1⟩
  apply Attach.every
  · intro u
    have g : answer f zero = f zero := ite_eq_left (e zero u zero u)
    refine ⟨g,fun j hj => ?_⟩
    change Fits (answer f zero) (f j)
    rw [g]
    exact pairs _ _ u hj
  intro n ih h
  have old := (ih ((le_next _).chain h)).2
  have g : answer f (next n) = f (next n) :=
    (advance_at _ _).trans (ite_eq_left ((both_iff _ _).mpr
      ⟨e _ h _ h,(fits _ _).mpr (old _ h)⟩))
  refine ⟨g,fun j hj => ?_⟩
  rw [intersection,g]
  have a := old j hj
  have b := pairs _ _ h hj
  exact ⟨Ratio.max_le a.1 b.1,Ratio.le_min a.2 b.2⟩

theorem unchanged (h : Valid f) (i : Count) : answer f i = f i :=
  (keep (m := i) (fun _ _ _ _ => (valid_iff _).mp h _ _) i (le_self _)).1

theorem fixed_iff (f : Count → Band) : (∀ i, answer f i = f i) ↔ Valid f := by
  refine ⟨?_,unchanged⟩
  intro h
  apply (valid_iff _).mpr
  intro i j
  rw [← h i,← h j]
  exact (valid_iff _).mp (valid f) i j

theorem idempotent (f : Count → Band) (i : Count) :
    answer (answer f) i = answer f i :=
  unchanged (valid f) i

end ReasonProblem.Measure.Repair
