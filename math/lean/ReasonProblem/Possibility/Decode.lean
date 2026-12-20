import ReasonProblem.Possibility.Legal
import ReasonProblem.Current

/-! Interpret the one comparison operation, then prove that every
requested sequence is read correctly from a single complete system. -/
namespace ReasonProblem.Possibility
open ReasonSpace ReasonSpace.Paper StabilitySearch Filter Reader
noncomputable section
open Classical

def turn (s : World) (a : Term I) : Bool :=
  if s.answers (.point 0) (.point 2) a then false else true

def look (s : World) (n : Current.Count) := Reader.read (turn s) 0 1 (Current.useAt (0:I) 1 n)

theorem cost (s : World) (n : Current.Count) :
    let trace := (walk (turn s) (Current.useAt (0:I) 1 n) (beginAt 0 1)).2
    trace.length = 2*Current.standard n+1 ∧ ∀ a ∈ trace, Permitted a := by
  have e := ready (turn s) (Current.useAt (0:I) 1 n) start_ok
  rw [(Current.placed (0:I) 1 n).2] at e
  exact e

variable {w : PairOf I} {u : Band} (p : Replies)
theorem threshold (h : Describes w u) (n : ℕ) :
    (sample p n).r A X (weights (middle w)) ↔ trial p n ≤ u.middle half := by
  have m : place p n (weights (middle w)) = (↑(u.middle half):ℝ) := by
    simp [place,mark,Fin.sum_univ_succ,draw,h.mid.atB,h.mid.atX]
  have a : place p n A = 0 := by simp [place,A,draw]
  have x : place p n X = -↑(trial p n) := by simp [place,X,draw,pointAt]
  have pos : 0 < (↑(trial p n):ℝ) := (pointAt p n).property.1
  have q : 0 < (↑(u.middle half):ℝ) := by exact_mod_cast h.positive
  rw [reads p n h.question,gap,gap,a,x,m,Real.dist_eq,Real.dist_eq,zero_sub,zero_sub,
    neg_neg,abs_neg,abs_of_pos pos,abs_of_pos q,Rat.cast_le]

theorem selects (h : Describes w u) (b : Bool)
    (k : ∀ᶠ n in atTop, (u.side half b).left < trial p n ∧
      trial p n < (u.side half b).right) : turn (system p) (middle w) = b := by
  cases b
  · have yes : (system p).r A X (weights (middle w)) :=
      k.mono fun n d => (threshold p h n).mpr (le_of_lt d.2)
    exact ite_eq_left yes
  have no : ¬(system p).r A X (weights (middle w)) := by
    apply (all_questions p).missing.mpr
    exact k.mono fun n e => mt (threshold p h n).mp (not_le.mpr e.1)
  exact ite_eq_right no

theorem block (i : ℕ) (h : Describes w (band p i)) :
    let b := turn (system p) (middle w)
    let c := turn (system p) (middle (side w b))
    b = p i ∧ Describes (step w b c) (band p (i+1)) := by
  let u := band p i
  let c := guardBit u (p i) (test i)
  obtain ⟨_,s,t,_⟩ := step_ok (ordered p i) (p i) c
  have late : ∀ᶠ n in atTop, has (u.step half (p i) c) (trial p n) :=
    (eventually_ge_atTop (i+1)).mono fun _ g => within p g
  have x := selects p h (p i) (late.mono fun _ e => t.strict e)
  have y := selects p (h.sub (p i)) c (late.mono fun _ e => s.strict e)
  dsimp only
  rw [x,y]
  exact ⟨rfl,h.block _ _⟩

theorem walks {K : Type} (n : Term K) (i : ℕ) (h : Describes w (band p i)) :
    (walk (turn (system p)) n w).1 = p (i+Numerals.number n) := by
  induction n generalizing i w with
  | point => exact (block p i h).1
  | joint _ n _ ih =>
    have e := ih (i+1) (block p i h).2
    rw [show i + 1 + Numerals.number n = i + (Numerals.number n + 1) by omega] at e
    exact e

theorem retrieve (n : Current.Count) : look (system p) n = p (Current.standard n) := by
  have t := walks p (Current.useAt (0:I) 1 n) 0 start_ok
  rw [zero_add,(Current.placed (0:I) 1 n).2] at t
  exact t

def decode (s : World) : Replies := fun i => look s (Current.standard.symm i)

theorem recovered : decode (system p) = p := by
  funext i
  simp only [decode,retrieve,Equiv.apply_symm_apply]

theorem injective : Function.Injective system := Function.LeftInverse.injective recovered

end
end ReasonProblem.Possibility
