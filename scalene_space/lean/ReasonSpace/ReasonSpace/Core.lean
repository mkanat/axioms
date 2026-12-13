import Mathlib.Analysis.InnerProductSpace.Convex

/-! The qualitative language. No field, coordinates or metric on the effects. -/
namespace ReasonSpace

/-- A term can only mention the supplied point labels. -/
inductive Term (P : Type*) where
  | point : P → Term P
  | joint : Term P → Term P → Term P

def Term.eval (j : E → E → E) (p : P → E) : Term P → E
  | .point a => p a
  | .joint t u => j (t.eval j p) (u.eval j p)

def Term.rename (f : P → Q) : Term P → Term Q :=
  Term.eval .joint (Term.point ∘ f)

theorem Term.eval_rename (t : Term P) (f : P → Q) (j : E → E → E) (p : Q → E) :
    (t.rename f).eval j p = t.eval j (p ∘ f) := by
  induction t <;> simp_all [rename, eval]

/-- Each input has equal influence. A redundant fork just keeps its input. -/
structure Grouping (E : Type*) where
  j : E → E → E
  idem : ∀ x, j x x = x
  comm : ∀ x y, j x y = j y x
  medial : ∀ a b c d, j (j a b) (j c d) = j (j a c) (j b d)

/-- The bottom entry marks an absent pair in the proof. A judgment is only
asked on distinct roles. D contains ordered degrees, without addition. -/
structure System (E D : Type*) [LinearOrder D] [OrderBot D] extends Grouping E where
  d : E → E → D
  same : ∀ x y, d x y = ⊥ ↔ x = y
  symm : ∀ x y, d x y = d y x
  third : ∀ {x y : E}, x ≠ y → ∃ z, z ≠ x ∧ z ≠ y
  shrink : D → D
  bottom : shrink ⊥ = ⊥
  mono : StrictMono shrink
  smaller : ∀ {a b}, a ≠ b → shrink (d a b) < d a b
  context : ∀ {a b c}, c ≠ a → c ≠ b → a ≠ b →
    d (j a c) (j b c) = shrink (d a b)
  agree : ∀ {p q x y}, p ≠ q → x ≠ y → p ≠ x → p ≠ y → q ≠ x → q ≠ y →
    j p q ≠ x → j p q ≠ y →
    d p x ≤ d p y → d q x ≤ d q y →
    d (j p q) x ≤ d (j p q) y ∧
    (d p x < d p y ∨ d q x < d q y → d (j p q) x < d (j p q) y)
  stable : ∀ {p x y}, p ≠ x → d p x < d p y →
    ∃ k : ℕ, 0 < k ∧ d p x < d p ((fun z => j z y)^[k] p)

namespace System
variable {E D : Type*} [LinearOrder D] [OrderBot D] (s : System E D)
variable {a b c d : E}

theorem pos (h : a ≠ b) : ⊥ < s.d a b :=
  bot_lt_iff_ne_bot.mpr (mt (s.same a b).mp h)

theorem sep (ha : c ≠ a) (hb : c ≠ b) (h : a ≠ b) : s.j a c ≠ s.j b c := by
  intro e
  have k := s.mono (s.pos h)
  rw [s.bottom, ← s.context ha hb h, (s.same _ _).mpr e] at k
  exact lt_irrefl _ k

theorem split (a b c : E) : s.j a (s.j b c) = s.j (s.j a b) (s.j a c) := by
  rw [← s.medial, s.idem]

/-- Lemma 1. A shared context cannot absorb one of its inputs. -/
theorem left_ne (h : a ≠ b) : s.j a b ≠ a := by
  intro e
  obtain ⟨c, ca, cb⟩ := s.third h
  have pq := s.sep ca cb h
  have dec : s.d (s.j a c) (s.j b c) < s.d a b := by
    rw [s.context ca cb h]; exact s.smaller h
  have eq : s.j (s.j b c) a = s.j (s.j a c) a := by
    rw [s.comm _ a, s.split, e, s.comm a]
  have aux : ∀ z, z ≠ a → s.j z a = a → z = b := by
    intro z za ez
    by_contra zb
    exact s.sep za.symm h zb (ez.trans (by rw [s.comm b a, e]))
  by_cases pa : s.j a c = a
  · have qa : s.j b c ≠ a := pa ▸ pq.symm
    have qb := aux _ qa (by rw [eq, pa, s.idem])
    rw [pa, qb] at dec
    exact lt_irrefl _ dec
  · have qa : s.j b c = a := by
      by_contra f
      exact s.sep (Ne.symm f) (Ne.symm pa) pq.symm eq
    have pb := aux _ pa (by rw [← eq, qa, s.idem])
    rw [pb, qa, s.symm b a] at dec
    exact lt_irrefl _ dec

theorem right_ne (h : a ≠ b) : s.j a b ≠ b :=
  by rw [s.comm]; exact s.left_ne h.symm

theorem cancel (c : E) : Function.Injective (fun x => s.j x c) := by
  intro x y h
  change s.j x c = s.j y c at h
  by_contra n
  by_cases xc : x = c
  · subst x
    rw [s.idem] at h
    exact s.right_ne (Ne.symm n) h.symm
  by_cases yc : y = c
  · subst y
    rw [s.idem] at h
    exact s.right_ne n h
  exact s.sep (Ne.symm xc) (Ne.symm yc) n h

/-- Lemma 2. The ordinal change from A to its joint effect with B. -/
theorem arm (a b : E) : s.d a (s.j a b) = s.shrink (s.d a b) := by
  by_cases ab : a = b
  · subst b
    rw [s.idem, (s.same a a).mpr rfl, s.bottom]
  let m := s.j a b
  let p := s.j a m
  let q := s.j b m
  have ma : m ≠ a := s.left_ne ab
  have mb : m ≠ b := s.right_ne ab
  have pm : p ≠ m := s.right_ne ma.symm
  have qm : q ≠ m := s.right_ne mb.symm
  have pq : p ≠ q := s.sep ma mb ab
  have u : s.j a q = s.j p m := (s.split a b m).trans (s.comm m p)
  have v : s.j b p = s.j q m := by
    rw [s.split b a m, s.comm b a]; exact s.comm m q
  have qa : q ≠ a := by
    intro eq
    have h : s.j b p = p := by rw [v, eq]
    have pb : p = b := by
      by_contra n
      exact s.right_ne (Ne.symm n) h
    exact (s.smaller ab).ne (by
      rw [← s.context ma mb ab]
      change s.d p q = _
      rw [pb, eq, s.symm])
  apply s.mono.injective
  change s.shrink (s.d a m) = _
  rw [← s.context qa qm ma.symm, u, s.comm m q, s.context pm.symm qm.symm pq]
  exact congrArg s.shrink (s.context ma mb ab)

theorem balance (a b : E) : s.d (s.j a b) a = s.d (s.j a b) b := by
  rw [s.symm _ a, s.arm, s.comm a b, s.symm (s.j b a) b, s.arm, s.symm a b]

theorem closer (ab : a ≠ b) : s.d a (s.j a b) < s.d a b := by
  rw [s.arm]; exact s.smaller ab

/-- Common Context now extends to leaving an unchanged role alone. -/
theorem halve (a b c : E) : s.d (s.j a c) (s.j b c) = s.shrink (s.d a b) := by
  by_cases ab : a = b
  · subst b; rw [(s.same _ _).mpr rfl, (s.same _ _).mpr rfl, s.bottom]
  by_cases ca : c = a
  · subst c; rw [s.idem, s.comm b a, s.arm]
  by_cases cb : c = b
  · subst c; rw [s.idem, s.symm _ b, s.comm a b, s.arm, s.symm b a]
  exact s.context ca cb ab

theorem disjoint (a b c d : E) :
    s.d (s.j a c) (s.j b c) ≤ s.d (s.j a c) (s.j a d) ↔ s.d a b ≤ s.d c d := by
  rw [s.halve, s.comm a c, s.comm a d, s.halve, s.mono.le_iff_le]

theorem swap_available (cd : c ≠ d) (a b : E) :
    s.j b c ≠ s.j a d ∨ s.j b d ≠ s.j a c := by
  by_contra! h
  apply cd
  apply s.cancel (s.j a b)
  change s.j c _ = s.j d _
  rw [s.split, s.split d, s.comm c a, s.comm c b, s.comm d a, s.comm d b,
    h.1, h.2, s.comm]

end System
end ReasonSpace
