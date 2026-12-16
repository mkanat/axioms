import Mathlib.Data.Nat.BitIndices
import Mathlib.Data.Finset.Sort
import Mathlib.Data.Finset.Union
import Mathlib.Data.Finset.Powerset
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import ReasonProblem.Counting

/-! Hereditarily finite sets on the ordinary numerical names of creation
counts. No infinite set is a code. A Finset here is used in the proof
to describe the finitely many positions of a code. -/
namespace ReasonProblem.HF

def members (a : ℕ) := a.bitIndices.toFinset
def pack (s : Finset ℕ) := ∑ x ∈ s, 2 ^ x
def Mem (x a : ℕ) := x ∈ members a
local infix:50 " ∈ₕ " => Mem

@[simp] theorem unpack (s : Finset ℕ) : members (pack s) = s := by
  have t := List.sum_toFinset (fun i : ℕ => (2 : ℕ) ^ i) (s.sort_nodup (· ≤ ·))
  rw [Finset.sort_toFinset] at t
  unfold members pack
  rw [t, Nat.bitIndices_sum_map_two_pow s.sortedLT_sort, Finset.sort_toFinset]

@[simp] theorem repack (a : ℕ) : pack (members a) = a := by
  unfold pack members
  rw [List.sum_toFinset _ Nat.bitIndices_nodup, Nat.sum_map_two_pow_bitIndices]

@[simp] theorem inside {x : ℕ} {s : Finset ℕ} : x ∈ₕ pack s ↔ x ∈ s := by simp [Mem]

theorem extensionality {a b : ℕ} : a = b ↔ ∀ x, x ∈ₕ a ↔ x ∈ₕ b := by
  refine ⟨by rintro rfl; simp, fun h => ?_⟩
  exact (repack a).symm.trans ((congrArg pack (Finset.ext h)).trans (repack b))

theorem smaller {x a : ℕ} (h : x ∈ₕ a) : x < a :=
  Nat.lt_two_pow_self.trans_le (Nat.two_pow_le_of_mem_bitIndices (List.mem_toFinset.mp h))

theorem set_induction (P : ℕ → Prop) (step : ∀ a, (∀ x, x ∈ₕ a → P x) → P a)
    (a : ℕ) : P a :=
  Nat.strong_induction_on a fun b ih => step b fun _ h => ih _ (smaller h)

theorem foundation (a : ℕ) (ne : ∃ b, b ∈ₕ a) :
    ∃ b, b ∈ₕ a ∧ ∀ x, x ∈ₕ b → ¬ x ∈ₕ a := by
  refine ⟨(members a).min' ne, Finset.min'_mem _ ne, fun x hx ha => ?_⟩
  exact (smaller hx).not_ge (Finset.min'_le _ _ ha)

@[simp] theorem empty (x : ℕ) : ¬ x ∈ₕ 0 := by simp [Mem, members]

def pair (a b : ℕ) := pack {a,b}
@[simp] theorem in_pair {a b x : ℕ} : x ∈ₕ pair a b ↔ x = a ∨ x = b := by simp [pair]

def join (a : ℕ) := pack ((members a).biUnion members)
theorem union (x a : ℕ) : x ∈ₕ join a ↔ ∃ b, b ∈ₕ a ∧ x ∈ₕ b := by
  simp [join, Mem]

def power (a : ℕ) := pack ((members a).powerset.image pack)
theorem powerset (b a : ℕ) : b ∈ₕ power a ↔ ∀ x, x ∈ₕ b → x ∈ₕ a := by
  simp only [power, inside, Finset.mem_image, Finset.mem_powerset]
  constructor
  · rintro ⟨s, le, rfl⟩ x hx
    exact le (inside.mp hx)
  exact fun h => ⟨members b, fun x hx => h x hx, repack b⟩

theorem separation (a : ℕ) (P : ℕ → Prop) :
    ∃ b, ∀ x, x ∈ₕ b ↔ x ∈ₕ a ∧ P x := by
  classical
  exact ⟨pack ((members a).filter P), fun _ => inside.trans Finset.mem_filter⟩

/-- Gather a finite family of values defined only on members. -/
def collect (a : ℕ) (f : ↥(members a) → ℕ) := pack ((members a).attach.image f)

theorem collected {a : ℕ} {f : ↥(members a) → ℕ} {y : ℕ} :
    y ∈ₕ collect a f ↔ ∃ x, ∃ hx : x ∈ₕ a, f ⟨x,hx⟩ = y := by
  simp [collect, Mem]

theorem replacement (a : ℕ) (R : ℕ → ℕ → Prop) (h : ∀ x, x ∈ₕ a → ∃! y, R x y) :
    ∃ b, ∀ y, y ∈ₕ b ↔ ∃ x, x ∈ₕ a ∧ R x y := by
  choose f hf using fun x : ↥(members a) => h x.val x.property
  refine ⟨collect a f, fun y => collected.trans ⟨?_, ?_⟩⟩
  · rintro ⟨x, hx, rfl⟩
    exact ⟨x, hx, (hf ⟨x,hx⟩).1⟩
  rintro ⟨x, hx, ok⟩
  exact ⟨x, hx, ((hf ⟨x,hx⟩).2 _ ok).symm⟩

def ordered (x y : ℕ) := pair (pair x x) (pair x y)

theorem pair_eq {x y z w : ℕ} (h : pair x y = pair z w) :
    (x = z ∧ y = w) ∨ (x = w ∧ y = z) := by
  have hx := extensionality.mp h x
  have hy := extensionality.mp h y
  have hz := extensionality.mp h z
  have hw := extensionality.mp h w
  simp only [in_pair] at *
  grind

theorem ordered_eq {x y z w : ℕ} : ordered x y = ordered z w ↔ x = z ∧ y = w := by
  refine ⟨fun h => ?_, by rintro ⟨rfl,rfl⟩; rfl⟩
  rcases pair_eq h with ⟨a,b⟩ | ⟨a,b⟩ <;> have := pair_eq a <;> have := pair_eq b <;> grind

/-- The graph includes exactly the displayed pairs, with no extraneous elements. -/
theorem graph (a : ℕ) (f : ↥(members a) → ℕ) :
    ∃ g, (∀ u, u ∈ₕ g ↔ ∃ x, ∃ hx : x ∈ₕ a, ordered x (f ⟨x,hx⟩) = u) ∧
      ∀ x y, ordered x y ∈ₕ g ↔ ∃ hx : x ∈ₕ a, f ⟨x,hx⟩ = y := by
  refine ⟨collect a (fun i => ordered i.val (f i)), fun _ => collected, ?_⟩
  intro x y
  rw [collected]
  constructor
  · rintro ⟨z,hz,h⟩
    obtain ⟨rfl,eq⟩ := ordered_eq.mp h
    exact ⟨hz,eq⟩
  rintro ⟨hx,rfl⟩
  exact ⟨x,hx,rfl⟩

theorem finite_choice (a : ℕ) (ne : ∀ x, x ∈ₕ a → ∃ y, y ∈ₕ x) :
    ∃ g, (∀ p, p ∈ₕ g → ∃ x y, x ∈ₕ a ∧ y ∈ₕ x ∧ p = ordered x y) ∧
      ∀ x, x ∈ₕ a → ∃! y, ordered x y ∈ₕ g := by
  let f := fun i : ↥(members a) => (members i.val).min' (ne i.val i.property)
  obtain ⟨g, all, val⟩ := graph a f
  refine ⟨g, ?_, ?_⟩
  · intro p hp
    obtain ⟨x, hx, rfl⟩ := (all p).mp hp
    exact ⟨x, _, hx, Finset.min'_mem _ _, rfl⟩
  intro x hx
  refine ⟨f ⟨x,hx⟩, (val _ _).mpr ⟨hx,rfl⟩, ?_⟩
  intro y hy
  obtain ⟨_, e⟩ := (val _ _).mp hy
  exact e.symm

def succ (a : ℕ) := pack (insert a (members a))
@[simp] theorem in_succ {x a : ℕ} : x ∈ₕ succ a ↔ x = a ∨ x ∈ₕ a := by
  simp [succ, Mem]

theorem no_infinity : ¬ ∃ a, 0 ∈ₕ a ∧ ∀ x, x ∈ₕ a → succ x ∈ₕ a := by
  rintro ⟨a, h, step⟩
  obtain ⟨x, hx, top⟩ := (members a).exists_max_image id ⟨0,h⟩
  exact (smaller (in_succ.mpr (Or.inl rfl) : x ∈ₕ succ x)).not_ge (top _ (step _ hx))

theorem no_universal : ¬ ∃ a, ∀ x, x ∈ₕ a := by
  rintro ⟨a, all⟩
  exact (smaller (all a)).false

end ReasonProblem.HF
