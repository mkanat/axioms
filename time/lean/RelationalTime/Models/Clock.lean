import RelationalTime.Observer
import ReasonSpace.Consequences.Constructions.Creation

/-! A finite apparatus at both stops. Its drawing certifies consistency.
Index zero is C, index one is A, and only the hand changes position. -/

noncomputable section
namespace RelationalTime.Clock
open ReasonSpace ReasonSpace.Paper

inductive Phase where
  | home | away
  deriving DecidableEq

def Phase.position : Phase → ℝ
  | .home => 3
  | .away => 2

structure Stage (n : ℕ) where
  Label : Type
  finite : Fintype Label
  hand : Label
  row : Fin (n+2) → Label
  draw : Phase → Label → ℝ
  atHand : ∀ f, draw f hand = f.position
  atRow : ∀ f i, draw f (row i) = 6 * (i.val : ℝ)
  covers : ∀ p, p = hand ∨ ∃ i, p = row i

attribute [instance] Stage.finite

def setup : Stage 0 where
  Label := Option (Fin 2)
  finite := inferInstance
  hand := none
  row := some
  draw f := System.insert (fun i : Fin 2 => 6 * (i.val : ℝ)) f.position
  atHand _ := rfl
  atRow _ _ := rfl
  covers
    | none => .inl rfl
    | some i => .inr ⟨i,rfl⟩

namespace Stage
variable {n : ℕ} (s : Stage n)

abbrev c := s.row 0
abbrev a := s.row 1
abbrev tip := s.row (Fin.last (n+1))
abbrev prev := s.row (Fin.last n).castSucc

theorem row_inj : Function.Injective s.row := by
  intro i j eq
  have h := congrArg (s.draw .home) eq
  rw [s.atRow, s.atRow] at h
  exact Fin.ext (by exact_mod_cast (mul_left_cancel₀ (by norm_num : (6:ℝ) ≠ 0) h))

theorem clear (f : Phase) (i : Fin (n+2)) : s.draw f s.hand ≠ s.draw f (s.row i) := by
  rw [s.atHand, s.atRow]
  rcases Nat.eq_zero_or_pos i.val with h|h
  · cases f <;> norm_num [Phase.position,h]
  have hi : (1:ℝ) ≤ i.val := by exact_mod_cast h
  cases f <;> simp only [Phase.position] <;> linarith

theorem offRow (i) : s.hand ≠ s.row i := fun h => s.clear .home i (congrArg _ h)

theorem injective (f : Phase) : Function.Injective (s.draw f) := by
  intro p q
  rcases s.covers p with rfl|⟨i,rfl⟩ <;> rcases s.covers q with rfl|⟨j,rfl⟩
  · exact fun _ => rfl
  · exact fun h => (s.clear f j h).elim
  · exact fun h => (s.clear f i h.symm).elim
  rw [s.atRow,s.atRow]
  intro h
  exact congrArg s.row (Fin.ext (by exact_mod_cast (mul_left_cancel₀ (by norm_num : (6:ℝ) ≠ 0) h)))

def laws (f) := ofDrawing (s.draw f) (s.injective f)

theorem represents (f) : RepresentsAll (s.draw f) (s.laws f) := converse _ _

def answers (f) := (s.laws f).answers

theorem rules (f) : Rules (s.answers f) := by
  rw [answers,(s.represents f).answers]
  exact rules_of_drawing _ (s.injective f)

theorem anchors : s.c ≠ s.a := s.row_inj.ne (by simp)

@[simp] theorem origin (f) : s.draw f s.c = 0 := by simp [c,atRow]
@[simp] theorem unit (f) : s.draw f s.a = 6 := by simp [a,atRow]

theorem stops :
    home (s.answers .home) s.c s.hand s.a ∧ away (s.answers .away) s.c s.hand s.a := by
  change (s.laws .home).M (atom s.c) (atom s.hand) (atom s.a) ∧
    (s.laws .away).M (atom s.c) (atom s.hand) (two s.hand s.a)
  rw [(s.represents _).midpoint_test (s.offRow _).symm s.anchors (s.offRow _),
      (s.represents _).third (s.offRow _).symm s.anchors (s.offRow _)]
  norm_num [atHand, Phase.position, midpoint_eq_smul_add]

theorem tie_iff (f) : tied (s.answers f) s.c s.hand s.a ↔ f = .home := by
  change (s.laws f).tie (atom s.hand) (atom s.c) (atom s.a) ↔ _
  rw [(s.represents _).tie (ask_atoms (s.offRow _) (s.offRow _) s.anchors)]
  cases f <;> norm_num [mark_atom, atHand, Phase.position, Real.dist_eq]

theorem entry (f g) :
    onReturn (s.answers f) (s.answers g) s.c s.hand s.a ↔ f = .away ∧ g = .home := by
  rw [onReturn, s.tie_iff, s.tie_iff]
  cases f <;> simp

/-- Even questions about nested Collections of fixed points are unchanged. -/
theorem fixed (f g) {x y z : W s.Label} (hx : x s.hand = 0) (hy : y s.hand = 0)
    (hz : z s.hand = 0) :
    (s.laws f).r x y z ↔ (s.laws g).r x y z := by
  have same (t : W s.Label) (ht : t s.hand = 0) :
      mark (s.draw f) t = mark (s.draw g) t := by
    apply Finset.sum_congr rfl
    intro p _
    rcases s.covers p with rfl|⟨i,rfl⟩
    · simp [ht]
    rw [s.atRow,s.atRow]
  rw [(s.represents f).2,(s.represents g).2,Paper.read,Paper.read,Predict,Predict,same x hx,same y hy,same z hz]

def nextPosition (n : ℕ) : ℝ := 6 * ((n:ℝ)+2)

theorem fresh (f) : nextPosition n ∉ Set.range (s.draw f) := by
  rintro ⟨p,e⟩
  unfold nextPosition at e
  rcases s.covers p with rfl|⟨i,rfl⟩
  · rw [s.atHand] at e
    cases f <;> simp only [Phase.position] at e <;> linarith [Nat.cast_nonneg (α := ℝ) n]
  rw [s.atRow] at e
  have h : (i.val : ℝ) < n+2 := by exact_mod_cast i.isLt
  linarith

def extend : Stage (n+1) where
  Label := Option s.Label
  finite := inferInstance
  hand := some s.hand
  row := Fin.lastCases none (fun i => some (s.row i))
  draw f := System.insert (s.draw f) (nextPosition n)
  atHand := s.atHand
  atRow := by
    intro f i
    refine Fin.lastCases ?_ (fun j => ?_) i
    · simp [System.insert,nextPosition]
    simp [System.insert,atRow]
  covers := by
    rintro (_|p)
    · exact .inr ⟨Fin.last _,by simp⟩
    rcases s.covers p with rfl|⟨i,rfl⟩
    · exact .inl rfl
    exact .inr ⟨i.castSucc,by simp⟩

theorem retains (i) : s.extend.row i.castSucc = some (s.row i) := by
  simp [extend]

theorem added : s.extend.tip = none := by simp [tip,extend]

/-- The chosen extension, with both orientations of every old question. -/
theorem preserves (f) : Extends (s.laws f) (s.extend.laws f) := by
  obtain ⟨next,h,r⟩ := (s.represents f).create (s.fresh f)
  intro x y z
  have k := h x y z
  rw [r.2] at k
  exact k

/-- The two decisions force the same continuation in every dimension. -/
theorem forced_extension {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    {p : Option s.Label → V} {next : Laws (Option s.Label)} (r : RepresentsAll p next) :
    place next.answers (s.prev,s.tip) ↔
      p none = (2:ℝ) • p (some s.tip) - p (some s.prev) := by
  have ne : s.prev ≠ s.tip := s.row_inj.ne (by simp)
  change next.M (atom (some s.prev)) (atom (some s.tip)) (atom none) ↔ _
  rw [r.midpoint_test (by simp [ne]) (by simp) (by simp),extend_iff]

theorem placement_iff {v : ℝ} {next : Laws (Option s.Label)}
    (r : RepresentsAll (System.insert (s.draw .home) v) next) :
    place next.answers (s.prev,s.tip) ↔ v = nextPosition n := by
  rw [s.forced_extension r]
  simp [System.insert,prev,tip,atRow,nextPosition]
  ring_nf

theorem placed : place (s.extend.answers .home) (s.prev,s.tip) :=
  (s.placement_iff (s.extend.represents .home)).mpr rfl

end Stage

def after : (n : ℕ) → Stage n
  | 0 => setup
  | n+1 => (after n).extend

/-- Exactly the two anchors, the hand, and one label per completed return. -/
theorem size (n : ℕ) : Fintype.card (after n).Label = n+3 := by
  induction n with
  | zero => decide +kernel
  | succ n ih =>
    change Fintype.card (Option (after n).Label) = _
    rw [Fintype.card_option,ih]

end RelationalTime.Clock
