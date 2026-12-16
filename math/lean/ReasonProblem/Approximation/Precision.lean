import ReasonProblem.Approximation.Inequality

/-! A request n specifies tolerance one part in S n. All changes
of accuracy below are computed from the supplied numerals. -/
namespace ReasonProblem.Ratio
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
variable {a b c d : Ratio} {i j : Count}

theorem same_tail {x y t : Count} (h : x ≤ₙ y) : (⟨x,t⟩ : Ratio) ≤ᵣ ⟨y,t⟩ :=
  h.times_right (next t)

theorem same_tail_lt {x y t : Count} (h : x <ₙ y) : (⟨x,t⟩ : Ratio) <ᵣ ⟨y,t⟩ :=
  h.times_right t

theorem smaller (h : i ≤ₙ j) : eps j ≤ᵣ eps i := by
  unfold Le
  rw [n_eps,n_eps,d_eps,d_eps,one_times,one_times]
  exact h.raise

theorem finer (h : i <ₙ j) : eps j <ᵣ eps i := by
  unfold Lt
  rw [n_eps,n_eps,d_eps,d_eps,one_times,one_times]
  exact h.keep

theorem positive (a : Ratio) : none <ᵣ a ↔ zero <ₙ a.num := by
  change zero <ₙ a.num *ₙ next zero ↔ _
  rw [times_one]

theorem eps_pos (i : Count) : none <ᵣ eps i := (positive _).mpr (before _)

theorem eps_below (h : none <ᵣ a) : eps a.tail ≤ᵣ a :=
  same_tail ((positive a).mp h : next zero ≤ₙ a.num)

theorem sub_pos (h : a <ᵣ b) : none <ᵣ b -ᵣ a := by
  apply Lt.of_not_le
  intro e
  exact h.not_le ((restore b a).chain (((refl a).add e).chain (add_none a).1))

def between (a b : Ratio) := next (b -ᵣ a).tail

theorem gap (h : a <ᵣ b) : a +ᵣ eps (between a b) <ᵣ b := by
  have e : eps (between a b) <ᵣ b -ᵣ a :=
    (finer (before _)).then_le (eps_below (sub_pos h))
  exact ((refl a).add_lt e).then_le (restore_eq h.le).1

theorem close (h : ∀ n, a ≤ᵣ b +ᵣ eps n) : a ≤ᵣ b :=
  Le.of_not_lt fun g => (gap g).not_le (h _)

def scale (n r : Count) := productTail r n
def half (n : Count) := scale n (next zero)
def third (n : Count) := scale n (next (next zero))
def twice (x : Count) := next (next zero) *ₙ x

theorem scale_den (n r : Count) : next (scale n r) = next r *ₙ next n := rfl

theorem scale_exact (n r : Count) :
    whole (next r) *ᵣ eps (scale n r) ≃ᵣ eps n := by
  apply same_of_cross
  rw [n_mul,d_mul,n_whole,d_whole,n_eps,n_eps,d_eps,d_eps,times_one,one_times,one_times,scale_den]

theorem scale_safe (n r : Count) {x : Ratio} (h : x ≤ᵣ whole (next r)) :
    x *ᵣ eps (scale n r) ≤ᵣ eps n :=
  (h.mul (refl _)).chain (scale_exact n r).1

theorem two_parts (n : Count) : eps (half n) +ᵣ eps (half n) ≃ᵣ eps n := by
  let a := eps (half n)
  have step : one +ᵣ one ≃ᵣ whole (next (next zero)) := plus_whole _ _
  exact ((one_mul a).flip.add (one_mul a).flip).link
    ((left_mul _ _ _).flip.link ((step.mul (same _)).link (scale_exact _ _)))

theorem three_parts (n : Count) :
    eps (third n) +ᵣ eps (third n) +ᵣ eps (third n) ≃ᵣ eps n := by
  let a := eps (third n)
  have step : one +ᵣ one +ᵣ one ≃ᵣ whole (next (next (next zero))) :=
    ((plus_whole _ _).add (same one)).link (plus_whole _ _)
  have e : a +ᵣ a ≃ᵣ (one +ᵣ one) *ᵣ a :=
    ((one_mul a).flip.add (one_mul a).flip).link (left_mul _ _ _).flip
  exact (e.add (one_mul a).flip).link
    ((left_mul _ _ _).flip.link ((step.mul (same _)).link (scale_exact _ _)))

theorem halve_le (n : Count) : eps (half n) ≤ᵣ eps n :=
  (grow _ _).chain (two_parts n).1

theorem third_le (n : Count) : eps (third n) ≤ᵣ eps n :=
  (grow_right _ _).chain (three_parts n).1

theorem two_limits (h : ∀ n, a ≤ᵣ b +ᵣ eps n +ᵣ eps n) : a ≤ᵣ b :=
  close fun n => (h (half n)).chain
    ((assoc_add _ _ _).1.chain ((refl _).add (two_parts n).1))

end ReasonProblem.Ratio
