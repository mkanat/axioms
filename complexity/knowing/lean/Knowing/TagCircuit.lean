import Knowing.TagPrefixes

/-! # One circuit serving all prefix experiments

A tag selects one source per witness block. For each prefix we can
force exactly those tags that have the prefix by making the unused
sources empty. This includes both one block per bit and one block
selected by the whole tag.
-/

noncomputable section
namespace Knowing.Isolation
open Finset Inversions
open scoped Classical

abbrev Table (m : ℕ) (X : Type) := Fin m → X
abbrev Output (d m : ℕ) (B X W R : Type) :=
  Table m X → R → Tag d → (B → W) → Prop

variable {d m : ℕ} {B X W R : Type}

/-- Positions live in a cylinder if some tag in it uses them. -/
def Live (addr : Tag d → B → Fin m) (u : Tag d) (k : ℕ) (e : Fin m) :=
  ∃ t i, Agrees u k t ∧ addr t i = e

structure Layout (d m : ℕ) (B : Type) where
  addr : Tag d → B → Fin m
  recover : ∀ (u : Tag d) (k : ℕ) (t : Tag d),
    (∀ i, Live addr u k (addr t i)) → Agrees u k t

variable (L : Layout d m B)

/-- On full input (t,b) the big circuit runs one source per block. -/
def passes (P : X → W → Prop) (E : Table m X) (t : Tag d) (b : B → W) :=
  ∀ i, P (E (L.addr t i)) (b i)

def block (v : Table m W) (t : Tag d) : B → W := fun i => v (L.addr t i)

def switched (u : Tag d) (k h : ℕ) (yes no : Table m X) : Table m X :=
  fun e => if e.val < h ∧ ¬Live L.addr u k e then no e else yes e

theorem switch_zero (u : Tag d) (k : ℕ) (yes no : Table m X) :
    switched L u k 0 yes no = yes := by
  funext e
  simp [switched]

theorem switch_next (u : Tag d) (k : ℕ) (i : Fin m) (yes no : Table m X) :
    switched L u k (i.val+1) yes no =
      Function.update (switched L u k i.val yes no) i
        (if Live L.addr u k i then yes i else no i) := by
  funext e
  by_cases he : e = i
  · subst e
    by_cases live : Live L.addr u k i <;> simp [switched,live]
  have ne : e.val ≠ i.val := fun p => he (Fin.ext p)
  have lt : e.val < i.val + 1 ↔ e.val < i.val := by omega
  simp only [switched,lt,Function.update_of_ne he]

theorem switch_eq {P : X → W → Prop} {yes no : Table m X} {v : Table m W}
    (sat : ∀ e w, P (yes e) w ↔ w = v e) (empty : ∀ e w, ¬P (no e) w)
    (u : Tag d) (k : ℕ) (t : Tag d) (b : B → W) :
    passes L P (switched L u k m yes no) t b ↔ Agrees u k t ∧ b = block L v t := by
  constructor
  · intro h
    have a : Agrees u k t := by
      apply L.recover
      intro i
      by_contra ne
      have r := h i
      simp [switched,ne,empty] at r
    refine ⟨a,?_⟩
    funext i
    have live : Live L.addr u k (L.addr t i) := ⟨t,i,a,rfl⟩
    have r := h i
    simpa [switched,live,sat,block] using r
  · rintro ⟨a,rfl⟩ i
    have live : Live L.addr u k (L.addr t i) := ⟨t,i,a,rfl⟩
    simp [switched,live,sat,block]

/-- Intersect with the input even if the filter has extra accepting points. -/
def isolates (P : X → W → Prop) (F : Output d m B X W R) (E : Table m X) (r : R) :=
  ∃! a : Tag d × (B → W), passes L P E a.1 a.2 ∧ F E r a.1 a.2

def trial (F : Output d m B X W R) (v : Table m W) (u : Tag d) (k : ℕ)
    (E : Table m X) (r : R) :=
  singletonAt (fun t => F E r t (block L v t)) k u

theorem trial_iff {P : X → W → Prop} {yes no : Table m X} {v : Table m W}
    (sat : ∀ e w, P (yes e) w ↔ w = v e) (empty : ∀ e w, ¬P (no e) w)
    (u : Tag d) (k : ℕ) (F : Output d m B X W R) (r : R) :
    isolates L P F (switched L u k m yes no) r ↔
      trial L F v u k (switched L u k m yes no) r := by
  constructor
  · rintro ⟨⟨t,b⟩,⟨h,o⟩,uniq⟩
    change passes L P (switched L u k m yes no) t b at h
    obtain ⟨a,rfl⟩ := (switch_eq L sat empty u k t b).mp h
    refine ⟨t,⟨a,o⟩,?_⟩
    rintro t' ⟨a',o'⟩
    exact congrArg Prod.fst (uniq (t',block L v t') ⟨(switch_eq L sat empty u k t' _).mpr
      ⟨a',rfl⟩,o'⟩)
  · rintro ⟨t,⟨h,o⟩,uniq⟩
    refine ⟨(t,block L v t),⟨(switch_eq L sat empty u k t _).mpr ⟨h,rfl⟩,o⟩,?_⟩
    rintro ⟨t',b'⟩ ⟨h',o'⟩
    obtain ⟨a',rfl⟩ := (switch_eq L sat empty u k t' b').mp h'
    have eq := uniq t' ⟨a',o'⟩
    cases eq
    rfl

/-- A vote can hardwire everything except one input description. Its
tag test ranges over at most d bits, regardless of the filter size. -/
def Probe (F : Output d m B X W R) (f : Signal X) :=
  ∃ (v : Table m W) (u : Tag d) (k : ℕ) (E : Table m X) (r : R) (i : Fin m),
    1 ≤ k ∧ k ≤ d ∧ ¬Live L.addr u k i ∧
      f = fun x => trial L F v u k (Function.update E i x) r

/-- No contents from the unknown slot are used in the completions. -/
theorem hidden {i : Fin m} {u t : Tag d} {k : ℕ}
    (a : Agrees u k t) (off : ¬Live L.addr u k i)
    (v : Table m W) (w : W) : block L (Function.update v i w) t = block L v t := by
  funext j
  have diff : L.addr t j ≠ i := fun e => off ⟨t,j,a,e⟩
  exact Function.update_of_ne diff _ _

end Knowing.Isolation
