import Knowing.GameBoard
import Knowing.ProofThreshold

/-! # Local observations in two copies of each game position -/

noncomputable section
namespace Knowing.WidthGame
open Finset Knowing.PrefixProof
open scoped Classical

variable {S X : Type} {G : Game S} {k : ℕ}

abbrev Place (X : Type) := X × Bool

/-- What a single active row can compute from its own state. -/
structure View (S X : Type) (k : ℕ) where
  data : Mark S k
  response : Bool → Bool
  dest : Bool → Place X

inductive Signal (S X : Type) (k : ℕ)
  | active (u : Place X)
  | bit (u : Place X) (fn : View S X k → Bool) (flip : Bool)

def cell : Signal S X k → X
  | .active u => u.1
  | .bit u _ _ => u.1

def shade (flip z : Bool) := if flip then !z else z

variable [DecidableEq X]

def copy (root : X) (f : X → Setting) (x : X) :=
  if x = root then false else (f x).1

def look (root : X) (start : Safe G) (f : X → Setting) (x : X)
    (r : Row X (Label G k)) : View S X k where
  data := mark (atRow root start x r.label)
  response b := reply b (atRow root start x r.label)
  dest b := (r.next b,copy root f (r.next b))

def read (root : X) (start : Safe G) (f : X → Setting)
    (s : X → Row X (Label G k)) : Signal S X k → Bool
  | .active u => decide (copy root f u.1 = u.2)
  | .bit u fn flip =>
    if copy root f u.1 = u.2 then fn (look root start f u.1 (s u.1))
    else shade flip (f u.1).2

def experiment {R : Layout X (Label G k)} (root : X) (start : Safe G)
    (all : ∀ x, x ∈ R.rows) : Test R (Signal S X k) where
  owner := cell
  root := root
  inside _ := all _
  value := read root start
  reads f s t v h := by
    cases v with
    | active => rfl
    | bit u fn flip =>
      change t u.1 = s u.1 at h
      simp only [read,h]
  hit v ne b := by
    cases v with
    | active u =>
      change u.1 ≠ root at ne
      refine ⟨(if b then u.2 else !u.2,false),?_⟩
      intro f s eq
      change f u.1 = _ at eq
      cases b <;> simp [read,copy,ne,eq]
    | bit u fn flip =>
      change u.1 ≠ root at ne
      refine ⟨(!u.2,shade flip b),?_⟩
      intro f s eq
      change f u.1 = _ at eq
      cases flip <;> simp [read,copy,ne,eq,shade]

/-- A local test examines a single row, the active bits of the two chosen
children and the children's label bits. No global correctness is assumed. -/
inductive Admissible (G : Game S) (g : X → Finset X) (root : X) (start : S)
    (u : Place X) (a : Signal S X k → Bool) : Prop
  | off (z : Bool) (notRoot : u ≠ (root,false)) (off : a (.active u) = false)
      (bits : ∀ fn flip, a (.bit u fn flip) = shade flip z)
  | on (d : View S X k) (on : a (.active u) = true)
      (bits : ∀ fn flip, a (.bit u fn flip) = fn d)
      (safe : allowed G d.data)
      (init : u.1 = root → d.data = some (start,0))
      (available : ∀ b, (d.dest b).1 ∈ g u.1)
      (selected : ∀ b, a (.active (d.dest b)) = true)
      (edge : ∀ b (fn : Mark S k → Bool),
        a (.bit (d.dest b) (fun v => fn v.data) false) = fn (step G b (d.response b) d.data))

theorem checked {g : X → Finset X} {root : X} {start : Safe G}
    (away : ∀ x, root ∉ g x) (u : Place X)
    (f : X → Setting) (s : X → Row X (Label G k))
    (h : Legal g (write root start) {u.1} s) :
    Admissible G g root start.val u (read root start f s) := by
  by_cases selected : copy root f u.1 = u.2
  · refine .on (look root start f u.1 (s u.1)) (by simp [read,selected])
      (fun _ _ => by simp [read,selected]) (mark_safe _) ?_
      (fun b => (h _ (mem_singleton_self _) b).1) ?_ ?_
    · intro e
      simp [look,atRow,e,mark]
    · intro b
      simp [look,read]
    · intro b fn
      obtain ⟨inside,edge⟩ := h _ (mem_singleton_self _) b
      have ne : (s u.1).next b ≠ root := fun e => away u.1 (e ▸ inside)
      simp only [look,read,ite_true,atRow,ne,ite_false,edge,write,mark_follow]
  · refine .off (f u.1).2 ?_ (by simp [read,selected]) (fun _ _ => by simp [read,selected])
    intro e
    simp [copy,e] at selected

end Knowing.WidthGame
