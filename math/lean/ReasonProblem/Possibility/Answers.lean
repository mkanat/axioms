import ReasonProblem.Possibility.Signs
import ReasonProblem.FiniteRule

/-! Assign a weak direction on the full domain of permitted questions.
The first algorithm is finite given a prefix of the prescribed pattern.
The proof compares its results with ordinary *rational* samples, using
only the converse of the space theorem. -/
namespace ReasonProblem.Possibility
open ReasonSpace ReasonSpace.Paper StabilitySearch Filter
open LineTests (codes)
open Completions (Question answer)

/-- A calculation for written participants. No real parameter, limiting
operation or test of equality of complete systems is involved. -/
def check (p : Replies) (f g : Linear) : Bool :=
  let r := trial p (depth g f)
  decide (|value f r| ≤ |value g r|)

def predict (p : Replies) (a x y : Term I) :=
  check p (diff (FiniteRule.coeff a) (FiniteRule.coeff x))
    (diff (FiniteRule.coeff a) (FiniteRule.coeff y))

theorem check_prefix {p q : Replies} (f g : Linear) {n : ℕ} (same : Prefix p q n)
    (bound : depth g f ≤ n) : check p f g = check q f g := by
  simp only [check,trial,same_band (show Prefix p q (depth g f) from
    fun i h => same i (h.trans_le bound))]
  rfl

noncomputable section
variable (p : Replies) {a x y : W I} {u v w : Linear}

def pointAt (n : ℕ) : Parameter := ⟨trial p n, by
  obtain ⟨l,r⟩ := bounds p (within p (le_refl n))
  constructor
  · exact_mod_cast lt_of_lt_of_le (by norm_num : (0:ℚ) < 1/4) l
  exact_mod_cast lt_of_le_of_lt r (by norm_num : (3:ℚ)/4 < 1)⟩

def sample (n : ℕ) := world (pointAt p n)
def place (n : ℕ) := mark (draw (pointAt p n))
def gap (n : ℕ) (a b : W I) := dist (place p n a) (place p n b)

theorem gap_at (n : ℕ) (ca : codes u a) (cx : codes v x) :
    gap p n a x = (↑|value (diff u v) (trial p n)| : ℝ) := by
  rw [diff_at]
  simp only [gap,place,LineTests.coordinate ca,LineTests.coordinate cx,Real.dist_eq,
    LineTests.eval,value,pointAt]
  push_cast
  rfl

theorem reads (n : ℕ) (ok : Ask a x y) :
    (sample p n).r a x y ↔ gap p n a x ≤ gap p n a y :=
  (represents (pointAt p n)).weak ok

theorem later (ok : Ask a x y) (ca : codes u a) (cx : codes v x) (cy : codes w y)
    {n : ℕ} (h : depth (diff u w) (diff u v) ≤ n) :
    (sample p n).r a x y ↔ check p (diff u v) (diff u w) = true := by
  rw [reads p n ok,gap_at p n ca cx,gap_at p n ca cy,Rat.cast_le,check,decide_eq_true_eq]
  exact settles p le_rfl (within p h) (within p le_rfl)

/-- The predicate ranges over all finite questions. -/
def reply : Weak I := fun a x y => ∀ᶠ n in atTop, (sample p n).r a x y

theorem permitted (h : reply p a x y) : Ask a x y := by
  obtain ⟨n,t⟩ := h.exists
  exact (sample p n).domain t

theorem decided (ok : Ask a x y) (ca : codes u a) (cx : codes v x) (cy : codes w y) :
    reply p a x y ↔ check p (diff u v) (diff u w) = true := by
  have E := eventually_ge_atTop (depth (diff u w) (diff u v))
  constructor
  · intro h
    obtain ⟨n,r,t⟩ := (h.and E).exists
    exact (later p ok ca cx cy t).mp r
  intro h
  exact E.mono (fun _ t => (later p ok ca cx cy t).mpr h)

theorem predict_ok (a x y : Term I) (ok : Ask (weights a) (weights x) (weights y)) :
    predict p a x y = true ↔ reply p (weights a) (weights x) (weights y) :=
  (decided p ok (FiniteRule.coeff_ok a) (FiniteRule.coeff_ok x) (FiniteRule.coeff_ok y)).symm

theorem settled (a x y : W I) :
    ∀ᶠ n in atTop, (sample p n).r a x y ↔ reply p a x y := by
  by_cases ok : Ask a x y
  · obtain ⟨u,r⟩ := LineTests.encode ok.subject
    obtain ⟨v,s⟩ := LineTests.encode ok.first
    obtain ⟨w,t⟩ := LineTests.encode ok.second
    exact (eventually_ge_atTop _).mono fun _ h =>
      (later p ok r s t h).trans (decided p ok r s t).symm
  exact Eventually.of_forall fun n => iff_of_false (fun h => ok ((sample p n).domain h))
    fun h => ok (permitted p h)

theorem strict (ok : Ask a x y) (h : ¬reply p a y x) :
    ∃ d : ℝ, 0 < d ∧ ∀ᶠ n in atTop, gap p n a x + d ≤ gap p n a y := by
  obtain ⟨u,r⟩ := LineTests.encode ok.subject
  obtain ⟨v,s⟩ := LineTests.encode ok.first
  obtain ⟨w,t⟩ := LineTests.encode ok.second
  rw [decided p ok.rev r t s,check,decide_eq_true_eq,not_le] at h
  let i := depth (diff u v) (diff u w)
  obtain ⟨d,pos,e⟩ := margin p (le_refl i) (within p le_rfl) h
  refine ⟨↑d,by exact_mod_cast pos,?_⟩
  filter_upwards [eventually_ge_atTop i] with n le
  rw [gap_at p n r s,gap_at p n r t]
  exact_mod_cast e _ (within p le)

end
end ReasonProblem.Possibility
