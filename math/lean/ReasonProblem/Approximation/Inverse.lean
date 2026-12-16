import ReasonProblem.Approximation.Precision

/-! Reciprocal identities only for a certified positive argument. -/
namespace ReasonProblem.Ratio
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
variable {a b c d q : Ratio}

def swap (a : Ratio) : Ratio := ⟨a.den,prior a.num⟩

theorem swap_pos (a : Ratio) : none <ᵣ swap a :=
  (positive _).mpr ((first _).raise : next zero ≤ₙ next a.tail)

theorem swap_den (h : none <ᵣ a) : (swap a).den = a.num := by
  change next (prior a.num) = _
  rcases split a.num with e|⟨i,e⟩
  · exact (Quantity.Lt.ne ((positive _).mp h) e.symm).elim
  rw [e,prior_next]

theorem inverse (h : none <ᵣ a) : a *ᵣ swap a ≃ᵣ one := by
  apply same_of_cross
  unfold one
  rw [n_mul,d_mul,n_whole,d_whole,one_times,times_one,swap_den h]
  exact commute_times _ _

theorem swap_reverses (h : none <ᵣ a) (k : a ≤ᵣ b) : swap b ≤ᵣ swap a := by
  unfold Le
  rw [swap_den h,swap_den (h.then_le k)]
  change b.den *ₙ a.num ≤ₙ a.den *ₙ b.num
  rw [commute_times b.den,commute_times a.den]
  exact k

theorem mul_cancel (c : Ratio) (h : none <ᵣ c) (e : a *ᵣ c ≤ᵣ b *ᵣ c) : a ≤ᵣ b := by
  have id (x : Ratio) : x *ᵣ c *ᵣ swap c ≃ᵣ x :=
    (assoc_mul _ _ _).link (((same x).mul (inverse h)).link (mul_one _))
  exact (id a).2.chain ((e.mul (refl _)).chain (id b).1)

theorem positive_mul (h : none <ᵣ a) (k : none <ᵣ b) : none <ᵣ a *ᵣ b :=
  Lt.of_not_le fun e => h.not_le (mul_cancel _ k (e.chain (none_mul _).2))

theorem square_order (h : a *ᵣ a ≤ᵣ b *ᵣ b) : a ≤ᵣ b := by
  apply Le.of_not_lt
  intro k
  have pos := (bottom b).then_lt k
  exact k.not_le (mul_cancel a pos (h.chain ((refl b).mul k.le)))

theorem swap_scale (q : Ratio) : swap q ≤ᵣ whole q.den := upper _

theorem cancel_mid (x : Ratio) (h : none <ᵣ a) :
    a *ᵣ (swap a *ᵣ x) ≃ᵣ x :=
  (assoc_mul _ _ _).flip.link (((inverse h).mul (same x)).link (one_mul x))

theorem swap_gap (n : Count) (pos : none <ᵣ q) (l : q ≤ᵣ a)
    (r : a ≤ᵣ b) (e : b ≤ᵣ a +ᵣ eps (scale n (q.den *ₙ q.den))) :
    swap a ≤ᵣ swap b +ᵣ eps n := by
  let z := swap a *ᵣ swap b
  have eq : b *ᵣ z ≃ᵣ swap a :=
    ((same b).mul (flip_mul _ _)).link (cancel_mid _ (pos.then_le (l.chain r)))
  have left : a *ᵣ z ≃ᵣ swap b := cancel_mid _ (pos.then_le l)
  have ub : z ≤ᵣ whole (next (q.den *ₙ q.den)) :=
    (((swap_reverses pos l).mul (swap_reverses pos (l.chain r))).chain
      (((swap_scale q).mul (swap_scale q)).chain (times_whole _ _).1)).chain
        ((whole_le _ _).mpr (le_next _))
  have low : eps (scale n (q.den *ₙ q.den)) *ᵣ z ≤ᵣ eps n :=
    (flip_mul _ _).1.chain (scale_safe n _ ub)
  exact eq.2.chain ((e.mul (refl z)).chain ((left_mul _ _ _).1.chain (left.1.add low)))

end ReasonProblem.Ratio
