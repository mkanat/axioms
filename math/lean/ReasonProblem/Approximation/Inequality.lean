import ReasonProblem.Approximation.Algebra

/-! Comparing sums, products, positive parts of differences,
and the larger and smaller of two replies. -/
namespace ReasonProblem.Quantity
open Current Arithmetic CollectionOrderSyntax

theorem cut_times (x y z : Count) : cut x y *ₙ z = cut (x *ₙ z) (y *ₙ z) := by
  rcases split_order x y with e|⟨r,rfl⟩
  · rw [(cut_zero _ _).mpr e.le,(cut_zero _ _).mpr (e.le.times_right _)]
    rfl
  rw [cut_sum,distribute,cut_sum]

end ReasonProblem.Quantity

namespace ReasonProblem.Ratio
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
variable {a b c d : Ratio}

theorem combine (a b c d : Ratio) :
    (a +ᵣ b).num *ₙ (c +ᵣ d).den =
    a.num *ₙ c.den *ₙ (b.den *ₙ d.den) +ₙ b.num *ₙ d.den *ₙ (a.den *ₙ c.den) := by
  rw [n_add,d_add,distribute]
  products
  rfl

theorem Le.add (h : a ≤ᵣ b) (k : c ≤ᵣ d) : a +ᵣ c ≤ᵣ b +ᵣ d := by
  unfold Le
  rw [combine,combine,commute_times d.den c.den,commute_times b.den a.den]
  exact (Quantity.Le.times_right h _).add (Quantity.Le.times_right k _)

theorem Le.remove (h : a +ᵣ c ≤ᵣ b +ᵣ c) : a ≤ᵣ b := by
  unfold Le at h
  rw [combine,combine,commute_times b.den a.den] at h
  exact Quantity.Le.cancel_right (z := productTail c.tail c.tail) h.drop_right

theorem Le.remove_left (h : c +ᵣ a ≤ᵣ c +ᵣ b) : a ≤ᵣ b :=
  ((flip_add a c).1.chain (h.chain (flip_add c b).1)).remove

theorem Lt.add (h : a <ᵣ b) (k : c ≤ᵣ d) : a +ᵣ c <ᵣ b +ᵣ d :=
  Lt.of_not_le fun e => h.not_le (((refl _).add k).chain e).remove

theorem Le.add_lt (h : a ≤ᵣ b) (k : c <ᵣ d) : a +ᵣ c <ᵣ b +ᵣ d :=
  Lt.of_not_le fun e => k.not_le ((h.add (refl _)).chain e).remove_left

theorem Le.mul (h : a ≤ᵣ b) (k : c ≤ᵣ d) : a *ᵣ c ≤ᵣ b *ᵣ d := by
  unfold Le
  rw [n_mul,n_mul,d_mul,d_mul,shuffle,shuffle b.num]
  exact Quantity.Le.multiply h k

theorem Same.add (h : a ≃ᵣ b) (k : c ≃ᵣ d) : a +ᵣ c ≃ᵣ b +ᵣ d :=
  ⟨h.1.add k.1,h.2.add k.2⟩

theorem Same.mul (h : a ≃ᵣ b) (k : c ≃ᵣ d) : a *ᵣ c ≃ᵣ b *ᵣ d :=
  ⟨h.1.mul k.1,h.2.mul k.2⟩

theorem grow (a b : Ratio) : a ≤ᵣ a +ᵣ b := (add_none a).2.chain ((refl a).add (bottom b))
theorem grow_right (a b : Ratio) : b ≤ᵣ a +ᵣ b := (grow _ _).chain (flip_add _ _).1

theorem sub_iff (a b c : Ratio) : a -ᵣ b ≤ᵣ c ↔ a ≤ᵣ b +ᵣ c := by
  unfold Le
  rw [n_sub,d_sub,n_add,d_add,distribute,cut_times]
  have u : a.num *ₙ (b.den *ₙ c.den) = a.num *ₙ b.den *ₙ c.den := (regroup_times _ _ _).symm
  have v : b.num *ₙ c.den *ₙ a.den = b.num *ₙ a.den *ₙ c.den := by products; rfl
  have w : c.num *ₙ b.den *ₙ a.den = c.num *ₙ (a.den *ₙ b.den) := by products; rfl
  rw [u,v,w]
  exact cut_iff _ _ _

theorem sub_low (a b : Ratio) : a -ᵣ b ≤ᵣ a := (sub_iff _ _ _).mpr (grow_right _ _)
theorem restore (a b : Ratio) : a ≤ᵣ b +ᵣ (a -ᵣ b) := (sub_iff _ _ _).mp (refl _)

theorem Le.sub (h : a ≤ᵣ b) (k : c ≤ᵣ d) : a -ᵣ d ≤ᵣ b -ᵣ c :=
  (sub_iff _ _ _).mpr (h.chain ((restore b c).chain (k.add (refl _))))

theorem restore_eq (h : b ≤ᵣ a) : b +ᵣ (a -ᵣ b) ≃ᵣ a := by
  refine ⟨?_,restore _ _⟩
  obtain ⟨r,e⟩ := h
  have h₁ : (a -ᵣ b).num = r := by rw [n_sub,← e,cut_sum]
  unfold Le
  rw [n_add,d_add,h₁,d_sub,distribute]
  have m := congrArg (fun x => x *ₙ a.den) e
  rw [distribute] at m
  have t : b.num *ₙ (a.den *ₙ b.den) *ₙ a.den +ₙ r *ₙ b.den *ₙ a.den =
      (b.num *ₙ a.den *ₙ a.den +ₙ r *ₙ a.den) *ₙ b.den := by rw [distribute]; products; rfl
  rw [t,m]
  have w : a.num *ₙ b.den *ₙ a.den *ₙ b.den =
      a.num *ₙ (b.den *ₙ (a.den *ₙ b.den)) := by products; rfl
  rw [w]
  exact le_self _

theorem max_lo (a b : Ratio) : a ≤ᵣ max a b := by
  unfold max
  cases e : test a b
  · exact refl _
  exact (test_iff _ _).mp e

theorem max_hi (a b : Ratio) : b ≤ᵣ max a b := by
  unfold max
  cases e : test a b
  · exact Le.of_not_lt fun k => Bool.false_ne_true (e.symm.trans ((test_iff _ _).mpr k.le))
  exact refl _

theorem max_le (h : a ≤ᵣ c) (k : b ≤ᵣ c) : max a b ≤ᵣ c := by
  unfold max
  cases test a b
  · exact h
  exact k

theorem min_lo (a b : Ratio) : min a b ≤ᵣ a := by
  unfold min
  cases e : test a b
  · exact Le.of_not_lt fun k => Bool.false_ne_true (e.symm.trans ((test_iff _ _).mpr k.le))
  exact refl _

theorem min_hi (a b : Ratio) : min a b ≤ᵣ b := by
  unfold min
  cases e : test a b
  · exact refl _
  exact (test_iff _ _).mp e

theorem le_min (h : c ≤ᵣ a) (k : c ≤ᵣ b) : c ≤ᵣ min a b := by
  unfold min
  cases test a b
  · exact k
  exact h

end ReasonProblem.Ratio
