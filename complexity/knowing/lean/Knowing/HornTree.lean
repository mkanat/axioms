import Knowing.BinaryProof
import Mathlib.Data.Fintype.Card

/-!
# An acyclic Horn formula with one rule per port

To prove inconsistency every leaf of the conjunction tree has to be
forced. For each leaf we will have to pay for a rule, its private key
and the source unit that it shares with some of the other rules.
-/

noncomputable section
namespace Knowing.Horn
open Finset BinaryProof
open scoped Classical

inductive Tree (T : Type) where
  | leaf (tag : T)
  | fork (left right : Tree T)

variable {S K T : Type}

def Tree.tags : Tree T → Finset T
  | .leaf t => {t}
  | .fork l r => l.tags ∪ r.tags

def Tree.branches : Tree T → Finset (Tree T)
  | .leaf _ => ∅
  | .fork l r => insert (.fork l r) (l.branches ∪ r.branches)

theorem Tree.tags_subset {c x : Tree T} (h : c ∈ x.branches) : c.tags ⊆ x.tags := by
  induction x with
  | leaf _ => simp [branches] at h
  | fork l r il ir =>
    simp only [branches, mem_insert, mem_union] at h
    rcases h with rfl | hl | hr
    · exact Subset.refl _
    · exact (il hl).trans subset_union_left
    · exact (ir hr).trans subset_union_right

theorem Tree.for_tags (s : Finset T) (h : s.Nonempty) :
    ∃ c : Tree T, c.tags = s ∧ c.branches.card + 1 = s.card := by
  induction s using Finset.induction_on with
  | empty => simp at h
  | @insert i s hi ih =>
    by_cases hs : s.Nonempty
    · obtain ⟨c, hc, count⟩ := ih hs
      have fresh : fork (leaf i) c ∉ c.branches := by
        intro h'
        apply hi
        rw [← hc]
        exact tags_subset h' (by simp [tags])
      refine ⟨fork (leaf i) c, by simp [tags, hc], ?_⟩
      simp [branches, fresh, count, hi]
    rw [not_nonempty_iff_eq_empty.mp hs]
    exact ⟨leaf i,by simp [tags],by simp [branches]⟩

structure Layout (T : Type) [Fintype T] where
  tree : Tree T
  full : tree.tags = univ
  size : tree.branches.card + 1 = Fintype.card T

theorem has_layout (T : Type) [Fintype T] [Nonempty T] : Nonempty (Layout T) := by
  obtain ⟨c,full,size⟩ := Tree.for_tags (univ : Finset T) univ_nonempty
  exact ⟨c,full,by simpa using size⟩

inductive Line (S K T : Type) where
  | src : S → Line S K T
  | key : K → Line S K T
  | rule : K → Line S K T
  | branch : Tree T → Line S K T
  | stop : Line S K T

structure Val (S K T : Type) where
  source : S → Prop
  ready : K → Prop
  mark : Tree T → Prop

variable (a : K → S) (b : K → T) [Fintype T] (L : Layout T)

def combine (v : Tree T → Prop) : Tree T → Prop
  | .leaf _ => True
  | .fork l r => v l → v r → v (.fork l r)

/-- Branch indices outside the given tree are inert. -/
def holds : Line S K T → Val S K T → Prop
  | .src s, v => v.source s
  | .key k, v => v.ready k
  | .rule k, v => v.source (a k) → v.ready k → v.mark (.leaf (b k))
  | .branch c, v => c ∈ L.tree.branches → combine v.mark c
  | .stop, v => ¬v.mark L.tree

def loaded (active : K → Prop) : Line S K T → Prop
  | .key k => active k
  | _ => False

variable {a b L} {U : Finset (Line S K T)}

theorem stop_mem (h : Inconsistent (holds a b L) U) : .stop ∈ U := by
  by_contra hn
  apply h ⟨fun _ => True, fun _ => True, fun _ => True⟩
  rintro (_|_|_|c|⟨⟩) hi <;> simp [holds]
  · cases c <;> simp [combine]
  · exact hn hi

theorem branch_mem (h : Inconsistent (holds a b L) U)
    {c : Tree T} (hc : c ∈ L.tree.branches) : .branch c ∈ U := by
  by_contra hn
  apply h ⟨fun _ => True, fun _ => True, fun t => c ∉ t.branches⟩
  rintro (_|_|_|d|⟨⟩) hi <;> simp [holds, Tree.branches, hc]
  have ne : c ≠ d := by rintro rfl; contradiction
  cases d <;> simp [combine, Tree.branches, ne]
  grind

theorem ports (h : Inconsistent (holds a b L) U) (t : T) :
    ∃ k, b k = t ∧ .src (a k) ∈ U ∧ .key k ∈ U ∧ .rule k ∈ U := by
  by_contra hn
  apply h ⟨fun s => .src s ∈ U, fun k => .key k ∈ U, fun c => t ∉ c.tags⟩
  rintro (s|k|k|d|⟨⟩) hi
  · exact hi
  · exact hi
  · intro hs hk
    simp only [Tree.tags, mem_singleton]
    exact fun he => hn ⟨k, he.symm, hs, hk, hi⟩
  · intro _
    cases d <;> simp [combine, Tree.tags]
    grind
  · simp [holds, L.full]

/-- All selected inputs force the root by induction on the tree. -/
theorem contradiction (hs : Line.stop ∈ U)
    (hc : ∀ c ∈ L.tree.branches, .branch c ∈ U)
    (hp : ∀ t, ∃ k, b k = t ∧ .src (a k) ∈ U ∧ .key k ∈ U ∧ .rule k ∈ U) :
    Inconsistent (holds a b L) U := by
  intro v hv
  apply hv _ hs
  suffices all : ∀ c : Tree T, c.branches ⊆ L.tree.branches → v.mark c from
    all _ (Subset.refl _)
  intro c
  induction c with
  | leaf t =>
    intro _
    obtain ⟨k,rfl,us,uk,ur⟩ := hp t
    exact hv _ ur (hv _ us) (hv _ uk)
  | fork l r il ir =>
    intro sub
    have mem := sub (mem_insert_self _ _)
    apply hv _ (hc _ mem) mem
    · exact il (fun _ hi => sub (mem_insert_of_mem (mem_union_left _ hi)))
    · exact ir (fun _ hi => sub (mem_insert_of_mem (mem_union_right _ hi)))

end Knowing.Horn
