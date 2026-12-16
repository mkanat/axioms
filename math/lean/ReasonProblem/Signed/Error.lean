import ReasonProblem.Signed.Parts

/-! Error inequalities for balances, including the two nonnegative parts. -/
namespace ReasonProblem.Measure.Balance
open Current CollectionRatioSyntax MeasureNotation BalanceNotation
variable {x y z u v : Balance} {p q a b : Name} {r t : Ratio} {n : Count}

def Within (x y : Balance) (r : Ratio) := x ≤ₛ y +ₛ embed (Name.exactRatio r)
def Close (x y : Balance) (n : Count) := x.Within y (Ratio.eps n) ∧ y.Within x (Ratio.eps n)

theorem Within.negative (e : x.Within y r) : y.neg.Within x.neg r := transfer e

theorem Within.part (e : x.Within y r) : x.part.Within y.part r :=
  (part_le _ _).mpr (Le.chain e (((bound_self _).add (refl _)).chain (embed_add _ _).1))

theorem Within.pair (e : p.Within q r) (g : b.Within a t) :
    (⟨p,a⟩ : Balance).Within ⟨q,b⟩ (r +ᵣ t) :=
  ((Name.refl p).add (Name.zero_right b).1).chain
    ((Name.Le.add e g).chain ((Name.four q _ a _).1.chain
      ((Name.flip_last q a _).1.chain (((Name.refl _).add (Name.exact_add _ _).1).add (Name.refl _)))))

theorem Within.relax (e : x.Within y r) (h : r ≤ᵣ t) : x.Within y t :=
  Le.chain e ((refl _).add ((embed_le _ _).mpr ((Name.exact_le _ _).mpr h)))

theorem Within.compose (e : x.Within y r) (h : y.Within z t) : x.Within z (t +ᵣ r) :=
  Le.chain e ((Le.add h (refl _)).chain ((assoc_add _ _ _).1.chain
    ((refl _).add (((embed_add _ _).link ((embed_same _ _).mpr (Name.exact_add _ _))).1))))

theorem Within.twice (e : x.Within y (Ratio.eps (Ratio.half n)))
    (h : y.Within z (Ratio.eps (Ratio.half n))) : x.Within z (Ratio.eps n) :=
  (e.compose h).relax (Ratio.two_parts _).1

theorem Within.crossed (h : x.Within y r) :
    (x.credit +ₘ y.debit).Within (y.credit +ₘ x.debit) r :=
  ((Name.refl _).add (Name.zero_right _).2).chain
    (Name.Le.chain h (Name.flip_last _ _ _).1)

theorem from_errors (h : ∀ n, x.Within y (Ratio.eps n)) : x ≤ₛ y :=
  Name.from_errors (fun n => (h n).crossed)

theorem Close.flip (h : x.Close y n) : y.Close x n := ⟨h.2,h.1⟩
theorem Close.negative (h : x.Close y n) : x.neg.Close y.neg n :=
  ⟨h.2.negative,h.1.negative⟩
theorem Close.part (h : x.Close y n) : x.part.Close y.part n :=
  ⟨h.1.part,h.2.part⟩

theorem Close.assemble (e : p.Close q (Ratio.half n)) (g : a.Close b (Ratio.half n)) :
    (⟨p,a⟩ : Balance).Close ⟨q,b⟩ n :=
  ⟨(Within.pair e.1 g.2).relax (Ratio.two_parts _).1,
    (Within.pair e.2 g.1).relax (Ratio.two_parts _).1⟩

theorem Close.twice (e : x.Close y (Ratio.half n)) (h : y.Close z (Ratio.half n)) :
    x.Close z n := ⟨Within.twice (n := n) e.1 h.1,Within.twice (n := n) h.2 e.2⟩

theorem exact_of_close (h : ∀ n, x.Close y n) : x ≃ₛ y :=
  ⟨from_errors (fun n => (h n).1),from_errors (fun n => (h n).2)⟩

theorem canonical (x : Balance) : x ≃ₛ ⟨x.part,x.neg.part⟩ :=
  (Name.either_order x.credit x.debit).link (Name.flip_add _ _)

theorem Close.replace (e : x.Close y n) (h : u ≃ₛ x) (k : v ≃ₛ y) : u.Close v n :=
  ⟨h.1.chain (Le.chain e.1 (k.2.add (refl _))),k.1.chain (Le.chain e.2 (h.2.add (refl _)))⟩

end ReasonProblem.Measure.Balance
