import ReasonProof.Reuse
import ReasonSpace.Consequences.Constructions.Steps

/-! The line example in section 11 of Proof From Reason Alone.
Each use of Reached refers only to individuals and decisions in one system. -/
namespace ReasonProof.Line
open ReasonSpace ReasonSpace.Paper Reuse
variable {I : Type} [Fintype I] {s : Laws I} {o a x y : I}

abbrev Prefers (s : Laws I) (o a x : I) := s.favors (atom o) (atom a) (atom x)
abbrev Jump (s : Laws I) (o x y : I) := s.M (atom o) (atom x) (atom y)
abbrev Beyond (s : Laws I) (o a : I) := Reached (Jump s o a) (Jump s o)

theorem read (oa : o ≠ a) (ox : o ≠ x) (ax : a ≠ x) :
    Prefers s o a x ↔ s.length o a < s.length o x := by
  simpa only [Laws.length, mark_atom] using s.model.represents.favors (ask_atoms oa ox ax)

theorem facts (p : Prefers s o a x) :
    o ≠ a ∧ o ≠ x ∧ a ≠ x ∧ s.length o a < s.length o x := by
  have q := s.domain p.1
  have oa := mt (congrArg atom) q.px
  have ox := mt (congrArg atom) q.py
  have ax := mt (congrArg atom) q.xy
  exact ⟨oa, ox, ax, (read oa ox ax).mp p⟩

theorem compare (oa : o ≠ a) (h : s.length o a < s.length o x) :
    Prefers s o a x := by
  have ox : o ≠ x := (s.distances.2.1 _ _).mp (((s.distances.2.1 _ _).mpr oa).trans h)
  exact (read oa ox (fun g => h.ne (congrArg (s.length o) g))).mpr h

/-- First of the two local checks. -/
theorem first (m : Jump s o a x) : Prefers s o a x := by
  have q := s.domain m.1.1
  have oa : o ≠ a := Ne.symm (mt (congrArg atom) q.px)
  have ox : o ≠ x := mt (congrArg atom) q.xy
  have ax : a ≠ x := mt (congrArg atom) q.py
  have k := (s.model.represents.midpoint_test oa ox ax).mp m
  have half : s.length o x / 2 = s.length o a := ((eq_midpoint_iff_dist ..).mpr k).2
  exact compare oa (half ▸ half_lt_self ((s.distances.2.1 _ _).mpr ox))

/-- Second check. The premise guarantees all the required distinctions. -/
theorem again (p : Prefers s o a x) (m : Jump s o x y) : Prefers s o a y :=
  compare (facts p).1 ((facts p).2.2.2.trans (facts (first m)).2.2.2)

/-- All stages of the line argument, using just the two local checks. -/
theorem all_steps : ∀ x, Beyond s o a x → Prefers s o a x :=
  reuse _ _ (fun _ => first) (fun _ _ => again)

theorem carried {next : Laws (Option I)} (ext : Extends s next) :
    ∀ i, Beyond s o a i → Beyond next (some o) (some a) (some i) :=
  reuse (Jump s o a) (Jump s o) (P := fun i => Beyond next (some o) (some a) (some i))
    (fun _ m => beginAt _ _ (ext.mid m))
    (fun _ _ p m => continueAt _ _ p (ext.mid m))

/-- Starting anywhere, the next endpoint can be used or created. -/
theorem available (p : Beyond s o a x) :
    (∃ y, Jump s o x y ∧ Beyond s o a y ∧ Prefers s o a y) ∨
    (∃ next : Laws (Option I), Extends s next ∧ Jump next (some o) (some x) none ∧
       Beyond next (some o) (some a) none ∧ Prefers next (some o) (some a) none) := by
  have current := all_steps _ p
  rcases s.place (facts current).2.1 .extend with ⟨y, m⟩|⟨next, e, m⟩
  · exact .inl ⟨y, m, continueAt _ _ p m, again current m⟩
  · have new : Beyond next (some o) (some a) none :=
      continueAt _ _ (carried e _ p) m
    exact .inr ⟨next, e, m, new, all_steps _ new⟩

/-- A purely qualitative condition ensuring a genuinely fresh next point. -/
def Outer (s : Laws I) (o x : I) :=
  o ≠ x ∧ ∀ i, i ≠ o → i ≠ x → Prefers s o i x

theorem initial (ox : o ≠ x) (only : ∀ i, i = o ∨ i = x) : Outer s o x :=
  ⟨ox, fun i a b => ((only i).elim (fun g => (a g).elim) (fun g => (b g).elim))⟩

theorem retain {next : Laws (Option I)} (e : Extends s next)
    (p : Prefers s o a x) : Prefers next (some o) (some a) (some x) := by
  simpa only [keep_atom] using
    (show next.favors (keep (atom o)) (keep (atom a)) (keep (atom x)) from
      ⟨(e _ _ _).mpr p.1, fun h => p.2 ((e _ _ _).mp h)⟩)

theorem farther {next : Laws (Option I)} (e : Extends s next) (h : Outer s o x)
    (m : Jump next (some o) (some x) none) : Outer next (some o) none := by
  refine ⟨Option.some_ne_none _, ?_⟩
  rintro (_|i) io inew
  · exact (inew rfl).elim
  by_cases ix : i = x
  · subst i; exact first m
  exact again (retain e (h.2 i (mt (congrArg some) io) ix)) m

theorem fresh (h : Outer s o x) :
    ∃ next : Laws (Option I), Extends s next ∧
      Jump next (some o) (some x) none ∧ Outer next (some o) none := by
  rcases s.place h.1 .extend with ⟨y, m⟩|⟨next, e, m⟩
  · have k := facts (first m)
    have g := facts (h.2 y k.2.1.symm k.2.2.1.symm)
    exact (lt_asymm k.2.2.2 g.2.2.2).elim
  exact ⟨next, e, m, farther e h m⟩

/-- The endpoint is unique even though multiple spellings of Collections are
possible. These are individual labels in one lawful system. -/
theorem endpoint {z : I} (u : Jump s o x y) (v : Jump s o x z) : y = z := by
  have locate (j : I) (m : Jump s o x j) :
      s.point j = (2 : ℝ) • s.point x - s.point o := by
    have h := (s.midpoint (s.domain m.1.1) (s.domain m.2.1)).mp m
    apply (extend_iff ..).mp
    simpa only [mark_atom] using h
  exact s.model.represents.1 ((locate y u).trans (locate z v).symm)

theorem new_iff (ox : o ≠ x) :
    (∃ next : Laws (Option I), Extends s next ∧ Jump next (some o) (some x) none) ↔
       ¬ ∃ y, Jump s o x y := by
  constructor
  · rintro ⟨next, e, m⟩ ⟨y, k⟩
    exact Option.some_ne_none _ (endpoint (e.mid k) m)
  intro absent
  rcases s.place ox .extend with ⟨y, m⟩|⟨next, e, m⟩
  · exact (absent ⟨y, m⟩).elim
  exact ⟨next, e, m⟩

/-- The initial condition and the first two uses can be realized. -/
theorem realized :
    ∃ (s : Laws Bool) (t : Laws (Option Bool)) (v : Laws (Option (Option Bool))),
      Extends s t ∧ Extends t v ∧
      Beyond t (some false) (some true) none ∧
      Beyond v (some (some false)) (some (some true)) none ∧
      Prefers v (some (some false)) (some (some true)) none ∧
      Outer v (some (some false)) none := by
  let p := fun b : Bool => if b then (1 : ℝ) else 0
  have inj : Function.Injective p := by
    intro i j h
    cases i <;> cases j <;> simp [p] at *
  let s := ofDrawing p inj
  have h : Outer s false true :=
    initial Bool.false_ne_true (fun b => by cases b <;> simp)
  obtain ⟨t, e, m, g⟩ := fresh h
  obtain ⟨v, f, k, n⟩ := fresh g
  have firstDone : Beyond t (some false) (some true) none := beginAt _ _ m
  have nextDone := continueAt _ _ (carried f _ firstDone) k
  exact ⟨s, t, v, e, f, firstDone, nextDone, all_steps _ nextDone, n⟩

end ReasonProof.Line
