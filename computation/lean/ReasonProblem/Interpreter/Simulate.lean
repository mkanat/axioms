import ReasonProblem.Interpreter.Decode

/-! Simulate an arbitrary finite derivation of execution. Both
unfinished and finished computations are accounted for. -/
namespace ReasonProblem.Simulate
open Current Selection Arity Quantity Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Evaluates

variable {p q f b w x y z a i : Count}

theorem take (x : Count) : Evaluates (key Tag.take zero) x x :=
  Decode.take (Returns.output _)

theorem base (x : Count) : Evaluates (key Tag.base zero) x zero :=
  Decode.base (Returns.output _)

theorem step (h : Evaluates p x y) : Evaluates (key Tag.step p) x (next y) :=
  Decode.step (Returns.after h (fun _ j => next (next j)) (Returns.output _))

theorem skip (x : Count) : Evaluates (key Tag.skip zero) x zero :=
  Decode.skip (Returns.output _)

theorem thenDo (h : Evaluates p x y) (e : Evaluates q y z) :
    Evaluates (key Tag.thenDo (key p q)) x z := by
  apply Decode.thenDo
  unfold Handles Op.thenDo
  rw [firstPart_key,secondPart_key]
  exact Returns.after h (fun n j => trial n q j) e

theorem pair (h : Evaluates p x y) (e : Evaluates q x z) :
    Evaluates (key Tag.pair (key p q)) x (key y z) := by
  apply Decode.pair
  unfold Handles Op.pair
  rw [firstPart_key,secondPart_key]
  exact Returns.after h (fun n j => waitFor (trial n q x) (fun k => next (key j k)))
    (Returns.after e (fun _ k => next (key y k)) (Returns.output _))

theorem left (x y : Count) : Evaluates (key Tag.left zero) (key x y) x := by
  apply Decode.left
  unfold Handles Op.left
  rw [firstPart_key]
  exact Returns.output _

theorem right (x y : Count) : Evaluates (key Tag.right zero) (key x y) y := by
  apply Decode.right
  unfold Handles Op.right
  rw [secondPart_key]
  exact Returns.output _

theorem first (h : Evaluates p x y) : Evaluates (key Tag.first p) x (front false y) :=
  Decode.first (Returns.after h (fun _ j => next (front false j)) (Returns.output _))

theorem second (h : Evaluates p x y) : Evaluates (key Tag.second p) x (front true y) :=
  Decode.second (Returns.after h (fun _ j => next (front true j)) (Returns.output _))

theorem branch (q f : Count) (u : Bool) (h : Evaluates p x (front u a))
    (e : Evaluates (if u then f else q) (key x a) y) :
    Evaluates (key Tag.branch (triple p q f)) x y := by
  apply Decode.branch
  unfold Handles Op.branch triple
  rw [firstPart_key,secondPart_key,firstPart_key,secondPart_key]
  apply Returns.after h (fun n j => trial n (if head j then f else q) (key x (rest j)))
  rw [head_front,rest_front]
  exact e

theorem keep (p x : Count) : Evaluates (key Tag.keep p) x (key p x) :=
  Decode.keep (Returns.output _)

theorem fill (h : Evaluates p x (key b w)) (e : Evaluates q x a)
    (t : Evaluates b (key w a) y) : Evaluates (key Tag.fill (key p q)) x y := by
  apply Decode.fill
  unfold Handles Op.fill
  rw [firstPart_key,secondPart_key]
  apply Returns.after h (fun n c => waitFor (trial n q x) (fun j =>
    trial n (firstPart c) (key (secondPart c) j)))
  rw [firstPart_key,secondPart_key]
  exact Returns.after e (fun n j => trial n b (key w j)) t

end Evaluates
end ReasonProblem.Simulate

namespace ReasonProblem.Simulate
open Current Selection Arity Quantity Script
namespace Evaluates
variable {p q f x y z i : Count}

def resume (x q f n i : Count) :=
  if isFirst i then trial n q x
  else waitFor (trial n (key Tag.repeatOn (triple (literal (prior i)) q f)) x) fun a =>
    trial n f (triple x (prior i) a)

theorem repeatAt (e : Evaluates p x i) (h : Returns (fun n => resume x q f n i) y) :
    Evaluates (key Tag.repeatOn (triple p q f)) x y := by
  apply Decode.repeatOn
  unfold Handles Op.repeatOn triple
  rw [firstPart_key,secondPart_key]
  dsimp only
  rw [firstPart_key,secondPart_key]
  exact Returns.after e (resume x q f) h

theorem start (f : Count) (e : Evaluates p x zero) (h : Evaluates q x y) :
    Evaluates (key Tag.repeatOn (triple p q f)) x y :=
  repeatAt e h

theorem next_step (e : Evaluates p x (next i))
    (h : Evaluates (key Tag.repeatOn (triple (literal i) q f)) x z)
    (t : Evaluates f (triple x i z) y) :
    Evaluates (key Tag.repeatOn (triple p q f)) x y := by
  apply repeatAt e
  unfold resume
  rw [prior_next]
  exact Returns.after h (fun n j => trial n f (triple x i j)) t

end Evaluates

theorem run_ok {s t : Kind} {p : Code s t} {x : Data s} {y : Data t} (d : Run p x y) :
    Evaluates (write p) (data x) (data y) := by
  induction d with
  | use => exact Evaluates.take _
  | base => exact Evaluates.base _
  | step _ h => exact h.step
  | skip => exact Evaluates.skip _
  | thenDo _ _ h k => exact h.thenDo k
  | pair _ _ h k => exact h.pair k
  | left => exact Evaluates.left _ _
  | right => exact Evaluates.right _ _
  | first _ h => exact h.first
  | second _ h => exact h.second
  | @branchL _ _ _ _ _ _ _ p _ q _ _ h k =>
    exact Evaluates.branch (write p) (write q) false h k
  | @branchR _ _ _ _ _ _ _ q _ p _ _ h k =>
    exact Evaluates.branch (write p) (write q) true h k
  | keep => exact Evaluates.keep _ _
  | fill _ _ _ h k g => exact h.fill k g
  | @start _ _ _ _ _ _ f _ _ h k => exact Evaluates.start (write f) h k
  | @more s _ _ _ i z f _ _ _ _ _ h k g =>
    rw [write,write_literal] at k
    exact Evaluates.next_step h k g

theorem all_runs (p : Code .num .num) (x : Count) :
    Evaluates (write p) x (eval p x) := by
  obtain ⟨v,r,m⟩ := execution p (.num x) x ⟨rfl⟩
  have e : v = .num (eval p x) := m.down
  exact run_ok (e ▸ r : Run p (.num x) (.num (eval p x)))

end ReasonProblem.Simulate
