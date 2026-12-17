import Knowing.LocalInference
import Knowing.Exposure
import Mathlib.Tactic.NormNum

/-! # One active copy per cell reduces every short proof to bounded support -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

open RowSearch

abbrev Setting := Bool × Bool
abbrev Clause (V : Type) := Finset (V × Bool)

def TrueAt {V : Type} (a : V → Bool) (c : Clause V) :=
  ∃ l ∈ c, a l.1 = l.2

/-- Ordinary resolution is one allowed step. Count distinct non-input lines,
even when the same clause is derived many times. -/
inductive ByTwo {V : Type} (F pool : Finset (Clause V)) : Clause V → Prop
  | input {c} : c ∈ F → ByTwo F pool c
  | step {a b c} : ByTwo F pool a → ByTwo F pool b → c ∈ pool →
      (∀ v, TrueAt v a → TrueAt v b → TrueAt v c) → ByTwo F pool c

variable {X L V : Type} [DecidableEq X]

def seen (owner : V → X) (c : Clause V) : Finset X :=
  c.image (fun l => owner l.1)

/-- Any one non-root cell has a local setting that satisfies a given literal.
In the application, an inactive copy has a random common bit. -/
structure Test (R : Layout X L) (V : Type) where
  owner : V → X
  root : X
  inside : ∀ v, owner v ∈ R.rows
  value : (X → Setting) → (X → Row X L) → V → Bool
  reads : ∀ f (s t : X → Row X L) v, t (owner v) = s (owner v) → value f t v = value f s v
  hit : ∀ v, owner v ≠ root → ∀ b, ∃ a : Setting,
    ∀ f s, f (owner v) = a → value f s v = b

variable {R : Layout X L} (m : Test R V)

def Hard (c : Clause V) (f : X → Setting) :=
  ¬ Local R (fun s => TrueAt (m.value f s) c)

theorem wide {c : Clause V} {f : X → Setting} (h : Hard m c f) :
    R.w ≤ ((seen m.owner c).erase m.root).card := by
  by_contra! few
  apply h
  refine ⟨seen m.owner c,?_,?_,?_⟩
  · intro x hx
    obtain ⟨l,_,rfl⟩ := mem_image.mp hx
    exact m.inside _
  · have bd := card_insert_le m.root ((seen m.owner c).erase m.root)
    have sub : seen m.owner c ⊆ insert m.root ((seen m.owner c).erase m.root) := by
      intro x hx
      by_cases e : x = m.root
      · exact mem_insert.mpr (.inl e)
      exact mem_insert.mpr (.inr (mem_erase.mpr ⟨e,hx⟩))
    have := card_le_card sub
    omega
  · rintro s t agree ⟨l,hl,ok⟩
    exact ⟨l,hl,(m.reads f s t _ (agree _ (mem_image.mpr ⟨l,hl,rfl⟩))).symm.trans ok⟩

theorem wishes (c : Clause V) :
    ∃ pick : X → Setting, ∀ f, Hard m c f →
      ∀ x ∈ (seen m.owner c).erase m.root, f x ≠ pick x := by
  let S := (seen m.owner c).erase m.root
  have one (x : X) : ∃ a : Setting, ∀ f, Hard m c f → x ∈ S → f x ≠ a := by
    by_cases hx : x ∈ S
    · obtain ⟨ne,member⟩ := mem_erase.mp hx
      obtain ⟨l,hl,rfl⟩ := mem_image.mp member
      obtain ⟨a,good⟩ := m.hit _ ne l.2
      refine ⟨a,?_⟩
      intro f bad _ e
      exact bad ⟨∅,empty_subset _,by simp,fun s _ _ _ => ⟨l,hl,good f s e⟩⟩
    exact ⟨(false,false),fun _ _ h => (hx h).elim⟩
  choose pick ok using one
  exact ⟨pick,fun f h x hx => ok x f h hx⟩

private theorem miss (a : Setting) : chance (fun b => b ≠ a) = 3/4 := by
  have eq : (univ.filter fun b => b ≠ a) = univ.erase a := by ext; simp
  rw [chance,Advice.count_card,eq,card_erase_of_mem (mem_univ a),card_univ]
  norm_num [Setting,Fintype.card_prod]

variable [Fintype X]

theorem hard_rate (c : Clause V) : chance (Hard m c) ≤ (3/4:ℝ)^R.w := by
  by_cases someBad : ∃ f, Hard m c f
  · obtain ⟨f,bad⟩ := someBad
    obtain ⟨p,avoidAll⟩ := wishes m c
    apply (chance_mono avoidAll).trans
    rw [chance_on _ (fun x y => y ≠ p x)]
    simp only [miss,prod_const]
    exact pow_le_pow_of_le_one (by norm_num) (by norm_num) (wide m bad)
  · push Not at someBad
    simp [chance,Advice.count,someBad]
    positivity

theorem narrow (pool : Finset (Clause V)) (small : pool.card * (3/4:ℝ)^R.w < 1) :
    ∃ f, ∀ c ∈ pool, Local R (fun s => TrueAt (m.value f s) c) := by
  have bound := chance_bound pool (Hard m) (fun c _ => hard_rate m c)
  have zero : chance (fun _ : X → Setting => False) = 0 := by simp [chance,Advice.count]
  obtain ⟨f,h,_⟩ := avoid _ _ (show chance (fun a => ∃ c ∈ pool, Hard m c a) +
      chance (fun _ : X → Setting => False) < 1 by rw [zero,add_zero]; exact bound.trans_lt small)
  exact ⟨f,fun c hc => by by_contra bad; exact h ⟨c,hc,bad⟩⟩

/-- A proof length lower bound with explicit finite hypotheses. -/
theorem length_bound [Nonempty X] [Nonempty L] {F pool : Finset (Clause V)}
    (inputs : ∀ f, ∀ c ∈ F, Supported R (fun s => TrueAt (m.value f s) c))
    (pi : ByTwo F pool ∅) : 1 ≤ pool.card * (3/4:ℝ)^R.w := by
  by_contra! small
  obtain ⟨f,locality⟩ := narrow m pool small
  have ok {c} (d : ByTwo F pool c) : Supported R (fun s => TrueAt (m.value f s) c) := by
    induction d with
    | input h => exact inputs f _ h
    | step _ _ mem sound a b => exact combine a b (locality _ mem) (fun s => sound (m.value f s))
  have h := ok pi
  apply no_contradiction R
  simpa only [TrueAt,notMem_empty, false_and,exists_false] using h

end Knowing.PrefixProof
