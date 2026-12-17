import ReasonProblem.Quantifiers.Witness

/-! A countable construction and its denial both admit the same
kind of witness. Finding such a witness is a different request. -/
namespace ReasonProblem.Quantifiers
open Possibility

def Unsettled (P : Replies → Prop) (n : ℕ) (p : Replies) :=
  ¬∀ q, Prefix p q n → P q

theorem unsettled (P : Replies → Prop) (n : ℕ) : Open (Unsettled P n) :=
  fun _ h => ⟨n,fun _ e t => h (fun q k => t q (link (reverse e) k))⟩

theorem Witness.change {P R : Replies → Prop} (h : Witness P) (e : ∀ x, P x ↔ R x) :
    Witness R := (show P = R from funext fun x => propext (e x)) ▸ h

theorem both_sides {P : Replies → Prop} (h : Built P) :
    Witness P ∧ Witness (fun x => ¬P x) := by
  induction h with
  | evidence P e =>
    have g : Open P := e
    refine ⟨g.witness,(Witness.every fun i => (unsettled P i).witness).change ?_⟩
    intro x
    constructor
    · intro k t
      obtain ⟨n,r⟩ := g x t
      exact k n r
    exact fun t _ k => t (k _ (fun _ _ => rfl))
  | deny _ ih => exact ⟨ih.2,ih.1.change fun _ => not_not.symm⟩
  | any D _ ih =>
    exact ⟨Witness.any fun i => (ih i).1,
      (Witness.every fun i => (ih i).2).change fun _ => not_exists.symm⟩

theorem Witness.recode {f : Replies → Replies} {P : Replies → Prop}
    (a : Continuous f) (h : Witness P) : Witness (fun x => P (f x)) := by
  obtain ⟨O,t,k⟩ := h
  refine ⟨fun n x => O n (Higher.join (f (left x)) (right x)),
    fun i => (t i).pull ((a.comp fst).pair snd),fun x => ?_⟩
  simp only [take_left,take_right,k]

/-- The outer projection and the certificate for the underlying
predicate can be supplied together by one sequence. -/
theorem Witness.project {P : Replies → Prop} (h : Witness P) :
    Witness (fun x => ∃ y, P (Higher.join x y)) := by
  obtain ⟨O,t,k⟩ := h
  refine ⟨fun n x => O n (Higher.join (Higher.join (left x) (left (right x))) (right (right x))),
    fun i => (t i).pull ((fst.pair (fst.comp snd)).pair (snd.comp snd)),fun x => ?_⟩
  simp only [take_left,take_right,k]
  exact ⟨fun ⟨y,z,a⟩ => ⟨Higher.join y z,by simpa using a⟩,
    fun ⟨v,a⟩ => ⟨left v,right v,a⟩⟩

end ReasonProblem.Quantifiers
