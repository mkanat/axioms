import Inference.Sorting
import Inference.Three
import ReasonSpace.Consequences.Decisions.Model

/-! Adaptive questions and the three-Entity table, read on complete systems. -/

noncomputable section
namespace Inference.Strategy
open ReasonSpace.Paper

structure Query (I : Type) where
  a : I
  b : I
  c : I
  ab : a ≠ b
  ac : a ≠ c
  bc : b ≠ c

variable {I : Type} [Fintype I]

open Classical in
def ask (q : Query I) (s : Laws I) : Ordering :=
  if ¬s.r (atom q.a) (atom q.c) (atom q.b) then .lt
  else if ¬s.r (atom q.a) (atom q.b) (atom q.c) then .gt else .eq

def Solved (S : Set (Laws I)) :=
  ∀ s ∈ S, ∀ t ∈ S, ∀ q : Query I, ask q s = ask q t

theorem ask_length (q : Query I) (s : Laws I) :
    ask q s = cmp (s.length q.a q.b) (s.length q.a q.c) := by
  have h := ask_atoms q.ab q.ac q.bc
  simp only [ask,s.model.represents.weak h,s.model.represents.weak h.rev,mark_atom,
    not_le,Laws.length,cmp,cmpUsing]

theorem realize_queries (r : I → I → ℝ) (sym : ∀ i j, r i j = r j i) :
    ∃ s : Laws I, ∀ q : Query I, ask q s = cmp (r q.a q.b) (r q.a q.c) := by
  obtain ⟨s,p,h,_,order⟩ := full_order r sym
  refine ⟨s,fun q => ?_⟩
  have a := ask_atoms q.ab q.ac q.bc
  simp only [ask,h.weak a,h.weak a.rev,mark_atom,order _ _ _ _ q.ab q.ac,
    order _ _ _ _ q.ac q.ab,not_le,cmp,cmpUsing]

theorem upper_laws (S : Set (Laws I)) :
    Can ask Solved S (Fintype.card I * (Fintype.card I - 1) * Nat.clog 2 (Fintype.card I - 1)) := by
  apply (upper (ask := ask) (fun s : Laws I => s.length)
    (fun a b c ab ac bc => ⟨⟨a,b,c,ab,ac,bc⟩,ask_length _⟩) S).finish
  intro T _ h s hs t ht q
  rw [ask_length,ask_length]
  exact h s hs t ht _ _ _ q.ab q.ac q.bc

/-- Run the very same decision tree on a chosen realization of each
symmetric ranking. Even arbitrary ternary questions obey the lower bound. -/
theorem lower_laws {Q : Type} {test : Q → Laws I → Ordering} {n : ℕ}
    (h : Can test Solved Set.univ n) :
    let m := Fintype.card I / 3
    m * m * Nat.log 3 m ≤ n := by
  classical
  let S := {r : I → I → ℝ | ∀ i j, r i j = r j i}
  choose model correct using fun r : S => realize_queries r.val r.property
  let w (r : I → I → ℝ) := if hr : r ∈ S then model ⟨r,hr⟩ else model ⟨fun _ _ => 0,fun _ _ => rfl⟩
  let read := fun q r => test q (w r)
  have run {T : Set (Laws I)} {k} (tree : Can test Solved T k) :
      Can read Complete {r ∈ S | w r ∈ T} k := by
    induction tree with
    | done done =>
      apply Can.done
      rintro r ⟨hr,h1⟩ v ⟨hv,h2⟩ a b c ab ac bc
      have eq := done _ h1 _ h2 ⟨a,b,c,ab,ac,bc⟩
      simp only [w,dite_eq_left hr,dite_eq_left hv,correct] at eq
      exact eq
    | query q _ ih =>
      apply Can.query q
      intro a
      simpa only [branch,read,Set.mem_ofPred_eq,and_assoc] using ih a
  exact lower (S := {r ∈ S | w r ∈ (Set.univ : Set (Laws I))}) (fun _ hr => ⟨hr,Set.mem_univ _⟩) (run h)

end Inference.Strategy

namespace Inference.Three
open ReasonSpace.Paper Strategy

def answers (s : Laws (Fin 3)) : Sheet :=
  (ask ⟨1,0,2,by decide,by decide,by decide⟩ s,
   ask ⟨2,1,0,by decide,by decide,by decide⟩ s,
   ask ⟨0,2,1,by decide,by decide,by decide⟩ s)

/-- The thirteen patterns are exactly the restrictions of axiom systems. -/
theorem rules_iff (t : Sheet) : rules t ↔ ∃ s : Laws (Fin 3), answers s = t := by
  constructor
  · intro h
    obtain ⟨x,y,z,rfl⟩ := (complete t).mp h
    let r (i j : Fin 3) : ℝ :=
      if i = 2 ∨ j = 2 then if i = 1 ∨ j = 1 then y else z else x
    obtain ⟨s,hs⟩ := realize_queries r (by intro i j; simp only [r,or_comm])
    exact ⟨s,by simp [answers,hs,r,sheet,Nat.compare_eq_ite_lt,cmp,cmpUsing]⟩
  · rintro ⟨s,rfl⟩
    simp only [answers,ask_length,s.length_comm 1 0,s.length_comm 2 1,s.length_comm 2 0]
    generalize s.length 0 1 = x
    generalize s.length 1 2 = y
    generalize s.length 0 2 = z
    simp only [rules,equality,favor,cmp,cmpUsing]
    grind [Ordering.swap]

end Inference.Three
