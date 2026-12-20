import ReasonProblem.FiniteRecord.Uniform
import ReasonProblem.FiniteRecord.Limits

/-! Simulate the actual reader of Possible Answers on one completion,
including both adaptive choices per block and the final comparison. -/
namespace ReasonProblem.FiniteRecord.Walking
open ReasonSpace ReasonSpace.Paper StabilitySearch Possibility Reader
open Current Classical
noncomputable section

abbrev State := Shares 3 × Shares 3
def store (w : PairOf I) : State := (spell w.left,spell w.right)
def mid (u : State) := join u.1 u.2
def sub (u : State) (b : Bool) : State := if b then (mid u,u.2) else (u.1,mid u)
def trim (u : State) : State := (join u.1 (mid u),join (mid u) u.2)

theorem storing (w : PairOf I) (b : Bool) :
    store (side w b) = sub (store w) b := by cases b <;> rfl

theorem stored (w : PairOf I) (b c : Bool) :
    store (step w b c) = trim (sub (sub (store w) b) c) := by cases b <;> cases c <;> rfl

variable (ask : Shares 3 → Bool)
def bit (u : State) := ask (mid u)
def pick (u : State) := sub u (bit ask u)
def advance (u : State) := trim (pick ask (pick ask u))

theorem mid_ok : Computable mid := join_computable.to_comp.comp Computable.fst Computable.snd

theorem pick_ok (c : Computable ask) : Computable (pick ask) := by
  apply (Computable.cond (c.comp mid_ok) (mid_ok.pair Computable.snd)
    (Computable.fst.pair mid_ok)).of_eq
  intro u
  simp only [pick,sub,bit]
  by_cases e : ask (mid u) = true
  · simp [e]
  simp [Bool.eq_false_iff.mpr e]

theorem advance_ok (c : Computable ask) : Computable (advance ask) := by
  have t : Computable trim :=
    (join_computable.to_comp.comp Computable.fst mid_ok).pair
      (join_computable.to_comp.comp mid_ok Computable.snd)
  exact t.comp ((pick_ok ask c).comp (pick_ok ask c))

variable {ask} {s : World}

theorem simulate (test : ∀ a, Permitted a → ask (spell a) = turn s a)
    {K : Type} (n : Term K) {w : PairOf I} {u : Band} (h : Describes w u) :
    (walk (turn s) n w).1 = bit ask ((advance ask)^[Numerals.number n] (store w)) := by
  have agree {v : PairOf I} {t : Band} (d : Describes v t) :
      bit ask (store v) = turn s (middle v) :=
    test _ d.permitted
  induction n generalizing w u with
  | point => exact (agree h).symm
  | joint _ n _ ih =>
    let b := turn s (middle w)
    let c := turn s (middle (side w b))
    have a : advance ask (store w) = store (step w b c) := by
      unfold advance pick
      rw [agree h,← storing,agree (h.sub b),storing,stored]
    rw [show Numerals.number (.joint _ n) = Numerals.number n + 1 from rfl,
      Function.iterate_succ_apply,a]
    exact ih (h.block b c)

theorem actual_reader (h : Answerable s) : Computable (decode s) := by
  obtain ⟨yes,c,d⟩ := h.uniform (n := 3) id
  let a := spell (.point (0:I))
  let x := spell (.point (2:I))
  let ask (v) := !(yes (a,x,v))
  have ca : Computable ask := Primrec.not.to_comp.comp (c.comp
    ((Computable.const a).pair ((Computable.const x).pair Computable.id)))
  have test (t) (p : Permitted t) : ask (spell t) = turn s t := by
    have eq : yes (a,x,spell t) = true ↔ s.r A X (weights t) := by
      have e : unpack id a = A := spell_ok _
      have f : unpack id x = X := spell_ok _
      rw [← e,← f,← spell_ok t]
      exact d _ _ _ (by rw [e,f,spell_ok]; exact (permitted_iff ..).mp p.2)
    change yes (a,x,spell t) = true ↔ s.answers (.point 0) (.point 2) t at eq
    rw [turn,← eq]
    simp only [ask]
    cases yes (a,x,spell t) <;> simp
  let v := store (beginAt (0:I) 1)
  have u := repeated (advance_ok ask ca) (Computable.const v) (Computable.id (α := ℕ))
  apply ((ca.comp mid_ok).comp u).of_eq
  intro i
  have z := simulate test (useAt (0:I) 1 (standard.symm i)) start_ok
  rw [(placed _ _ _).2,standard.apply_symm_apply] at z
  exact z.symm

end
end ReasonProblem.FiniteRecord.Walking
