import Knowing.CyclicExtension
import Knowing.LocalInference
import Knowing.ThickGrid

/-! # Reachability, safe replies and a grid with feedback -/

noncomputable section
namespace Knowing.WidthGame
open Finset Knowing.PrefixProof
open scoped Classical

variable {S X : Type} {k : ℕ}

structure Game (S : Type) where
  target : S → Prop
  move : S → Bool → Bool → S

inductive Forced (G : Game S) : S → Prop
  | stop {x} : G.target x → Forced G x
  | ask {x} (b : Bool) : (∀ c, Forced G (G.move x b c)) → Forced G x

abbrev Safe (G : Game S) := {x : S // ¬ Forced G x}

theorem escape {G : Game S} (x : Safe G) (b : Bool) :
    ∃ c, ¬ Forced G (G.move x.val b c) := by
  by_contra! lose
  exact x.property (.ask b lose)

abbrev Mark (S : Type) (k : ℕ) := Option (S × Fin (k+1))
abbrev Label (G : Game S) (k : ℕ) := Mark (Safe G) k

def tick (n : Fin (k+1)) : Fin (k+1) :=
  ⟨(n.val + 1) % (k+1),Nat.mod_lt _ (by omega)⟩

def step (G : Game S) (b c : Bool) : Mark S k → Mark S k
  | none => none
  | some (x,n) => some (G.move x b c,tick n)

variable {G : Game S}

def reply (b : Bool) : Label G k → Bool
  | none => false
  | some (x,_) => (escape x b).choose

def follow (b : Bool) : Label G k → Label G k
  | none => none
  | some (x,n) =>
    some (⟨G.move x b (escape x b).choose,(escape x b).choose_spec⟩,tick n)

def mark : Label G k → Mark S k
  | none => none
  | some (x,n) => some (x.val,n)

theorem mark_follow (b : Bool) (a : Label G k) :
    mark (follow b a) = step G b (reply b a) (mark a) := by
  rcases a with _|⟨_,_⟩ <;> rfl

def allowed (G : Game S) : Mark S k → Prop
  | none => True
  | some (x,_) => ¬ G.target x

theorem mark_safe (a : Label G k) : allowed G (mark a) := by
  rcases a with _|⟨x,_⟩
  · exact True.intro
  · exact fun h => x.property (.stop h)

variable [DecidableEq X]

/-- The root receives the initial position independently of its raw label. -/
def atRow (root : X) (start : Safe G) (x : X) (a : Label G k) : Label G k :=
  if x = root then some (start,0) else a

def write (root : X) (start : Safe G) (x : X) (b : Bool) (a : Label G k) :=
  follow b (atRow root start x a)

theorem fixed_write (root : X) (start : Safe G) (x : X) (b : Bool) :
    Accepts (none : Label G k) (write root start x b) := by
  by_cases h : x = root
  · exact .inr (fun _ => by simp [write,atRow,h])
  · exact .inl (by simp [write,atRow,h,follow])

variable {q r t w : ℕ}

def options (root x : Grid r q) := (moves x).erase root

theorem expands (root : Grid r q) (positive : 0 < q) (room : t*r*5 ≤ q)
    {U : Finset (Grid r q)} (small : U.card < t^r) :
    4*U.card ≤ (U.biUnion (options root)).card := by
  have growth := grid_expansion positive room small
  have sub : U.biUnion moves ⊆ insert root (U.biUnion (options root)) := by
    intro y hy
    by_cases e : y = root
    · exact mem_insert.mpr (.inl e)
    obtain ⟨x,hx,hit⟩ := mem_biUnion.mp hy
    exact mem_insert.mpr (.inr (mem_biUnion.mpr ⟨x,hx,mem_erase.mpr ⟨e,hit⟩⟩))
  have bound := (card_le_card sub).trans (card_insert_le _ _)
  omega

def board (k t w : ℕ) (root : Grid r q) (start : Safe G)
    (degree : 0 < r*q) (positive : 0 < q)
    (room : t*r*5 ≤ q) (budget : 2*(r*q*w)+w < t^r) :
    Layout (Grid r q) (Label G k) where
  rows := univ
  g := options root
  go := write root start
  rank _ := 0
  D := r*q
  w := w
  pos := degree
  degree x _ := card_erase_le.trans (moves_size x)
  extend _ h fresh := extend_cycles none (fixed_write root start) h fresh
  expand _ _ small := expands root positive room (small.trans_lt budget)

end Knowing.WidthGame
