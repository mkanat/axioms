import ReasonProblem.Series.Certificates

/-! A single certified upper estimate to sufficient precision recovers
any prescribed finite initial row. It is enough for the last decision,
including when different requests require different certificates. -/
namespace ReasonProblem.Thirds
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

theorem length_mono {a b : Count} (e : a ≤ₙ b) : length a ≤ₙ length b := by
  obtain ⟨t,rfl⟩ := e
  suffices ∀ t, length a ≤ₙ length (a +ₙ t) from this t
  apply Attach.every (fun t => length a ≤ₙ length (a +ₙ t))
  · rw [end_plus]
    exact le_self _
  intro i h
  rw [move,next_length]
  exact h.chain (le_sum _ _)

theorem precision_mono {a b : Count} (e : a ≤ₙ b) : precision a ≤ₙ precision b := by
  have t := (length_mono e.raise).raise.times_left (next (next zero))
  exact Le.lower t

def fromEstimate (u : Ratio) (j : Count) (a : Ratio) := !(Ratio.test u (middle j a))
def recoverAt (u : Ratio) (i : Count) := fromEstimate u i (follow (fromEstimate u) i)

def digit {s : Kind} {u a : Value s → Ratio} {i : Value s → Count} (b : Writes s u)
    (n : Makes s i) (x : Writes s a) : Asks s (fun z => fromEstimate (u z) (i z) (a z)) :=
  negate (test b (center n x))

def recoverCode {s : Kind} {u : Value s → Ratio} {i : Value s → Count} (b : Writes s u)
    (n : Makes s i) : Asks s (fun z => recoverAt (u z) (i z)) :=
  let a : Writes (Loop s Two) (fun x => ratio x.2.2) := result _ _
  let w := make (s := s) (b := fun z => fromEstimate (u z)) n
    (digit (b.after (env _ _)) (index _ _) a)
  digit b n w

namespace Search.Estimates
variable {s : Search} (p : Estimates s) {i j k : Count}

def pick (i k : Count) := p.reply (precision i) k

theorem localAt (h : p.accept (precision i) k = true) (e : j ≤ₙ i)
    (a : Ratio) (g : s.Occurs j a) : s.Correct j (fromEstimate (p.pick i k) j a) := by
  constructor
  · intro t
    apply (negate_iff _).mpr
    intro v
    exact g.exceeds t
      (bounds_up _ _ _ ((Ratio.test_iff _ _).mp v) (p.bound _ _ h))
  intro t v
  have c := (p.near _ _ h _ (g.bound t)).chain
    ((Ratio.refl _).add (Ratio.smaller (precision_mono e)))
  exact (negate_iff _).mp v ((Ratio.test_iff _ _).mpr c)

theorem prefixAt (h : p.accept (precision i) k = true) :
    ∀ j, j ≤ₙ i → ¬¬s.Occurs j (follow (fromEstimate (p.pick i k)) j) := by
  apply Attach.every (fun j => j ≤ₙ i → ¬¬s.Occurs j (follow (fromEstimate (p.pick i k)) j))
  · exact fun _ t => t ⟨zero,fun _ _ => rfl⟩
  intro n ih a fail
  have e := (le_next n).chain a
  rw [follow_next] at fail
  exact ih e fun m => m.next_bit (p.localAt h e _ m) fail

theorem correct (h : p.accept (precision i) k = true) :
    s.Correct i (recoverAt (p.pick i k) i) := by
  have r := p.prefixAt h i (le_self i)
  constructor
  · intro t
    cases v : recoverAt (p.pick i k) i
    · exact (r (fun m => Bool.false_ne_true
        (v.symm.trans ((p.localAt h (le_self _) _ m).1 t)))).elim
    rfl
  exact fun t g => r (fun m => (p.localAt h (le_self _) _ m).2 t g)

def recover : Replies s :=
  let x := previous .num .num
  let pair := (fine x).withOther (last .num .num)
  ⟨fun i => p.accept (precision i),fun i k => recoverAt (p.pick i k) i,
    p.check.after pair,recoverCode (p.read.after pair) x,
    fun _ => p.total _,fun _ _ => p.correct⟩

end Search.Estimates

theorem no_estimates : ¬Nonempty full.Estimates := fun ⟨p⟩ => no_replies ⟨p.recover⟩

end ReasonProblem.Thirds
