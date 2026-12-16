import ReasonProblem.Finite.Order
import ReasonProblem.Logic.Examples

/-! Read a sequence of two answers from one numeral description by
running a proved halving program. Everything after the last yes says no. -/
namespace ReasonProblem.Selection
open Current Quantity CollectionOrderSyntax Arithmetic Script Written
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def twice (x : Count) := plus x x

def front (b : Bool) (x : Count) : Count :=
  if b then next (twice x) else twice x

def rest (n : Count) : Count := eval Examples.halve n

def head (n : Count) : Bool :=
  Sum.elim (fun _ => false) (fun _ => true) (eval (instanceCode Examples.halfProof) n).2

theorem rebuild (n : Count) : front (head n) (rest n) = n := by
  let q := eval (instanceCode Examples.halfProof) n
  have h : Sum.elim (fun _ => n = twice (rest n)) (fun _ => n = next (twice (rest n)))
      q.2 := instance_ok Examples.halfProof n
  unfold head
  change front (Sum.elim (fun _ => false) (fun _ => true) q.2) (rest n) = n
  cases e : q.2 with
  | inl u => rw [e] at h; exact Eq.symm h
  | inr u => rw [e] at h; exact Eq.symm h

theorem twice_next (x : Count) : twice (next x) = next (next (twice x)) :=
  congrArg next (move x x)

theorem front_min (b : Bool) (x : Count) : twice x ≤ₙ front b x := by
  cases b
  · exact le_self _
  · exact le_next _

theorem front_max (b : Bool) (x : Count) : front b x ≤ₙ next (twice x) := by
  cases b
  · exact le_next _
  · exact le_self _

theorem front_lt {x y : Count} (h : x <ₙ y) (a b : Bool) : front a x <ₙ front b y := by
  apply (front_max a x).then_lt
  change next (next (twice x)) ≤ₙ front b y
  rw [← twice_next]
  exact (Le.add h h).chain (front_min b y)

theorem front_eq {x y : Count} {a b : Bool} (e : front a x = front b y) :
    a = b ∧ x = y := by
  have xy : x = y :=
    ((split_order x y).resolve_left (fun h => (front_lt h a b).ne e)).same
      ((split_order y x).resolve_left (fun h => (front_lt h b a).ne e.symm)) |>.symm
  cases xy
  refine ⟨?_,rfl⟩
  cases a <;> cases b
  · rfl
  · exact ((before (twice x)).ne e).elim
  · exact ((before (twice x)).ne e.symm).elim
  · rfl

theorem head_front (b : Bool) (x : Count) : head (front b x) = b :=
  (front_eq (rebuild _)).1

theorem rest_front (b : Bool) (x : Count) : rest (front b x) = x :=
  (front_eq (rebuild _)).2

theorem head_zero : head zero = false := head_front false zero
theorem rest_zero : rest zero = zero := rest_front false zero

theorem rest_smaller (x : Count) : rest (next x) ≤ₙ x := by
  have h := front_min (head (next x)) (rest (next x))
  rw [rebuild] at h
  rcases split (rest (next x)) with e|⟨r,e⟩
  · rw [e]; exact first _
  rw [e] at h ⊢
  rw [twice_next] at h
  exact ((le_sum r r).raise).chain h.lower

def skipTo (i a : Count) := Attach.iterate a rest i
def member (i a : Count) := head (skipTo i a)

theorem skip_more (a : Count) : ∀ i, skipTo (next i) a = skipTo i (rest a) :=
  Attach.every (fun i => skipTo (next i) a = skipTo i (rest a)) rfl
    (fun _ h => congrArg rest h)

theorem start (a : Count) : member zero a = head a := rfl

theorem later (i a : Count) : member (next i) a = member i (rest a) :=
  congrArg head (skip_more a i)

theorem exhausted : ∀ i a, a ≤ₙ i → skipTo i a = zero := by
  apply Attach.every (fun i => ∀ a, a ≤ₙ i → skipTo i a = zero)
  · exact fun _ h => zero_iff h
  intro i ih a h
  rw [skip_more]
  apply ih
  rcases split a with rfl|⟨x,rfl⟩
  · rw [rest_zero]; exact first _
  exact (rest_smaller x).chain h.lower

theorem past {a i : Count} (h : a ≤ₙ i) : member i a = false :=
  (congrArg head (exhausted i a h)).trans head_zero

theorem smaller {a i : Count} (h : member i a = true) : i <ₙ a :=
  (split_order i a).resolve_right (fun e => Bool.false_ne_true ((past e).symm.trans h))

theorem empty (i : Count) : member i zero = false := past (first i)

theorem exact_answers {a b : Count} (h : ∀ i, member i a = member i b) : a = b := by
  have both : ∀ k x y, skipTo k x = zero → skipTo k y = zero →
      (∀ i, member i x = member i y) → x = y := by
    apply Attach.every (fun k => ∀ x y, skipTo k x = zero → skipTo k y = zero →
      (∀ i, member i x = member i y) → x = y)
    · exact fun _ _ u v _ => u.trans v.symm
    intro k ih x y u v e
    rw [skip_more] at u v
    have t := ih _ _ u v (fun i => (later i x).symm.trans ((e (next i)).trans (later i y)))
    have q : head x = head y := e zero
    exact (rebuild x).symm.trans ((congrArg₂ front q t).trans (rebuild y))
  exact both (plus a b) a b (exhausted _ _ (le_sum _ _))
    (exhausted _ _ (le_sum_right _ _)) h

theorem induction (P : Count → Prop)
    (step : ∀ a, (∀ i, member i a = true → P i) → P a) : ∀ a, P a :=
  descend P (fun a ih => step a (fun i h => ih i (smaller h)))

theorem no_all (a : Count) (h : ∀ i, member i a = true) : False :=
  no_loop a (smaller (h a))

end ReasonProblem.Selection
