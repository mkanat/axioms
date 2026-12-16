import ReasonProblem.Questions.Comprehension

/-! Finite deductions in two sorts with arithmetic comprehension.
The induction rule permits a formula of the whole language. The
only classical rule is explicitly restricted to the translated mode. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Form

inductive Proof (m : Mode) : {V W : Type} → Form V W → Form V W → Type 1 where
  | given : Proof m h h
  | pass : Proof m h a → Proof m a b → Proof m h b
  | impossible : Proof m h .empty → Proof m h a
  | pair : Proof m h a → Proof m h b → Proof m h (.both a b)
  | left : Proof m h (.both a b) → Proof m h a
  | right : Proof m h (.both a b) → Proof m h b
  | first : Proof m h a → Proof m h (.either a b)
  | second : Proof m h b → Proof m h (.either a b)
  | divide : Proof m h (.either a b) →
      Proof m (.both h a) c → Proof m (.both h b) c → Proof m h c
  | assumeThat : Proof m (.both h a) b → Proof m h (.give a b)
  | applyTo : Proof m h (.give a b) → Proof m h a → Proof m h b
  | generalize : Proof m (weaken h) p → Proof m h (.all p)
  | specialize (x : Expr V) {p : Form (Option V) W} :
      Proof m h (.all p) → Proof m h (put p x)
  | exhibit (x : Expr V) {p : Form (Option V) W} :
      Proof m h (put p x) → Proof m h (.witness p)
  | openWitness : Proof m h (.witness p) →
      Proof m (.both (weaken h) p) (weaken c) → Proof m h c
  | arbitrary : Proof m (raise h) p → Proof m h (.every p)
  | ask (j : W) {p : Form V (Option W)} : Proof m h (.every p) → Proof m h (supply p j)
  | propose (j : W) {p : Form V (Option W)} : Proof m h (supply p j) → Proof m h (.someQ p)
  | openQuestion : Proof m h (.someQ p) →
      Proof m (.both (raise h) p) (raise c) → Proof m h c
  | same (x : Expr V) : Proof m h (.eq x x)
  | replace (p : Form (Option V) W) {x y : Expr V} :
      Proof m h (.eq x y) → Proof m h (put p x) → Proof m h (put p y)
  | compute : Equation x y → Proof m h (.eq x y)
  | apart : Proof m h (.eq (.step x) .base) → Proof m h .empty
  | cancel : Proof m h (.eq (.step x) (.step y)) → Proof m h (.eq x y)
  | induct {p : Form (Option V) W} : Proof m h (put p .base) →
      Proof m (.both (weaken h) p) (following p) → Proof m h (.all p)
  | comprehend (a : Form (Option V) W) : a.numerical → Proof m h (comprehension a)
  | remove : m = .translated → Proof m h (deny (deny a)) → Proof m h a

namespace Proof
variable {V W : Type} {m : Mode} {h a : Form V W}

theorem sound {D : Type} [Mode.View m D] (p : Proof m h a) (g : m.Adequate D)
    (r : V → Count) (d : W → D)
    (given : m.holds h r d) : m.holds a r d := by
  induction p with
  | given => exact given
  | pass _ _ s t => exact t r d (s r d given)
  | impossible _ u => exact (m.refuted (u r d given)).elim
  | pair _ _ u v => exact m.includeProof ⟨u r d given,v r d given⟩
  | left _ u => exact ((m.pair r d _ _).mp (u r d given)).1
  | right _ u => exact ((m.pair r d _ _).mp (u r d given)).2
  | first _ u => exact m.includeProof (.inl (u r d given))
  | second _ u => exact m.includeProof (.inr (u r d given))
  | divide _ _ _ u x y =>
    apply m.stable
    exact m.map (fun k => Or.elim k (fun e => x r d (m.includeProof ⟨given,e⟩))
      (fun e => y r d (m.includeProof ⟨given,e⟩))) (u r d given)
  | assumeThat _ u => exact fun k => u r d (m.includeProof ⟨given,k⟩)
  | applyTo _ _ u v => exact u r d given (v r d given)
  | generalize _ u =>
    exact fun i => u (bind r i) d ((m.weaken r d _ _).mpr given)
  | specialize x _ u => exact (m.put r d _ x).mpr (u r d given _)
  | exhibit x _ u => exact m.includeProof ⟨_,(m.put r d _ x).mp (u r d given)⟩
  | openWitness _ _ u v =>
    apply m.stable
    apply m.map _ (u r d given)
    rintro ⟨i,e⟩
    exact (m.weaken r d _ i).mp (v (bind r i) d
      (m.includeProof ⟨(m.weaken r d _ i).mpr given,e⟩))
  | arbitrary _ u =>
    exact fun w => u r (bind d w) ((m.raise r d _ _).mpr given)
  | ask j _ u => exact (m.supply r d _ j).mpr (u r d given _)
  | propose j _ u => exact m.includeProof ⟨_,(m.supply r d _ j).mp (u r d given)⟩
  | openQuestion _ _ u v =>
    apply m.stable
    apply m.map _ (u r d given)
    rintro ⟨w,e⟩
    exact (m.raise r d _ w).mp (v r (bind d w)
      (m.includeProof ⟨(m.raise r d _ w).mpr given,e⟩))
  | same => exact m.includeProof rfl
  | replace p _ _ e v =>
    have k := (m.eq r d _ _).mp (e r d given)
    exact (m.put r d p _).mpr (k ▸ (m.put r d p _).mp (v r d given))
  | compute e => exact m.includeProof (e.read r)
  | apart _ u => exact (Arithmetic.no_zero _ ((m.eq r d _ _).mp (u r d given))).elim
  | cancel _ u => exact m.includeProof (Arithmetic.cancel ((m.eq r d _ _).mp (u r d given)))
  | induct _ _ z f =>
    exact Attach.every (fun i => m.holds _ (bind r i) d)
      ((m.put r d _ .base).mp (z r d given))
      fun i ih => (m.following r d _ i).mp
        (f (bind r i) d (m.includeProof ⟨(m.weaken r d _ i).mpr given,ih⟩))
  | comprehend a h => exact m.comprehension r g d a h
  | remove e _ u =>
    subst m
    apply Mode.translated.stable
    exact fun k => Mode.translated.refuted (u r d given (fun v => (k v).elim))

theorem holds_in {D : Type} [Mode.View m D] (p : Proof m .yes a) (g : m.Adequate D)
    (r : V → Count) (d : W → D) : m.holds a r d :=
  p.sound g r d (m.includeProof rfl)

theorem proven (p : Proof m .yes a) (r : V → Count) (d : W → Writing) : m.holds a r d :=
  p.sound m.basic_adequate r d (m.includeProof rfl)

theorem consistent (m : Mode) : ¬Nonempty (Proof m Form.yes (.empty : Form Empty Empty)) :=
  fun ⟨p⟩ => m.refuted (proven p absent Empty.elim)

end Proof
end ReasonProblem.Questions
