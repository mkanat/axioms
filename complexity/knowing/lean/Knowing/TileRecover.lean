import Knowing.TileChoose

/-! # Recovering the two chunks, one tile and the verifier choices -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

variable {I Y J Z U X : Type} {t : ℕ}
  {d : Slots t I Y} {h : Verifier I Y J Z} {ask : I → Y → Signal X}
  {x : Blocks t U → X}

structure Picks (d : Slots t I Y) (f : Roles I J → Vertices t U I Y J Z) where
  l : I → Side t U
  r : I → Side t U
  p : I → Tile t
  a : I → Y
  z : J → Z
  left : ∀ i, f (west i) = west (l i)
  right : ∀ i, f (east i) = east (r i)
  guards : ∀ i, f (guardV i) = guardV (i,p i,a i)
  checks : ∀ j, f (checkV j) = checkV (j,z j)
  rowL : ∀ i, d.row (tone (l i).2) = i
  rowR : ∀ i, d.row (tone (r i).2) = i

variable {f : Roles I J → Vertices t U I Y J Z}

theorem recover_roles (col : ∀ i, role d (f i) = i) : Nonempty (Picks d f) := by
  have left (i : I) : ∃ l : Side t U, f (west i) = west l ∧ d.row (tone l.2) = i := by
    have eq := col (west i)
    generalize f (west i) = v at eq ⊢
    rcases v with v|v|v|v <;> simp [role,west,east,guardV,checkV] at eq ⊢
    exact eq
  have right (i : I) : ∃ r : Side t U, f (east i) = east r ∧ d.row (tone r.2) = i := by
    have eq := col (east i)
    generalize f (east i) = v at eq ⊢
    rcases v with v|v|v|v <;> simp [role,west,east,guardV,checkV] at eq ⊢
    exact eq
  have guards (i : I) : ∃ p a, f (guardV i) = guardV (i,p,a) := by
    have eq := col (guardV i)
    generalize f (guardV i) = v at eq ⊢
    rcases v with v|v|⟨b,p,a⟩|v <;> simp [role,west,east,guardV,checkV] at eq ⊢
    exact eq
  have checks (j : J) : ∃ z, f (checkV j) = checkV (j,z) := by
    have eq := col (checkV j)
    generalize f (checkV j) = v at eq ⊢
    rcases v with v|v|v|⟨b,z⟩ <;> simp [role,west,east,guardV,checkV] at eq ⊢
    exact eq
  choose l hl el using left
  choose r hr er using right
  choose p a hg using guards
  choose z hz using checks
  exact ⟨⟨l,r,p,a,z,hl,hr,hg,hz,el,er⟩⟩


variable (q : Picks d f) (adj : ∀ i j, i ≠ j → board d h ask x (f i) (f j))
include q adj

theorem check_pass : h.accept q.a := by
  refine ⟨q.z,fun j k ne => ?_,fun j i => ?_⟩
  · have g := (adj (checkV j) (checkV k) (by simp [checkV,ne])).2.1
    rw [q.checks,q.checks] at g
    exact g
  have g := (adj (checkV j) (guardV i) (by simp [checkV,guardV])).2.1
  rw [q.checks,q.guards] at g
  exact g

theorem agreed (i j : I) :
    (q.l i).1 = (q.l j).1 ∧ (q.r i).1 = (q.r j).1 ∧ q.p i = q.p j := by
  by_cases ne : i = j
  · simp [ne]
  have a := (adj (west i) (west j) (by simp [west,ne])).2.1
  have b := (adj (east i) (east j) (by simp [east,ne])).2.1
  have c := (adj (guardV i) (guardV j) (by simp [guardV,ne])).2.1
  rw [q.left,q.left] at a
  rw [q.right,q.right] at b
  rw [q.guards,q.guards] at c
  exact ⟨a,b,c⟩

theorem read_chosen (i base : I) :
    ask i (q.a i) (x ((q.l base).1,(q.r base).1,q.p base)) := by
  let j := d.perm (q.p i) i
  have l := (adj (guardV i) (west i) (by simp [guardV,west])).2.1
  have r := (adj (guardV i) (east j) (by simp [guardV,east])).2.1
  have g := (adj (west i) (east j) (by simp [west,east])).2.2.2
  rw [q.guards,q.left] at l
  rw [q.guards,q.right] at r
  rw [q.left,q.right] at g
  have hit := (show readPair d ask (q.l i) (q.r j) x from g)
    (q.p i) i (q.a i) (l (q.rowL i)) (r (q.rowR j))
  rwa [(agreed q adj i base).1,(agreed q adj j base).2.1,(agreed q adj i base).2.2] at hit

omit q adj in
theorem board_iff [Nonempty I] (d : Slots t I Y) (h : Verifier I Y J Z)
    (ask : I → Y → Signal X) (x : Blocks t U → X) :
    full (role d) (board d h ask x) ↔ copies (Blocks t U) (h.test ask) x := by
  refine ⟨?_,make_clique d h ask⟩
  rintro ⟨f,col,adj⟩
  obtain ⟨q⟩ := recover_roles col
  let i : I := Classical.arbitrary I
  exact ⟨((q.l i).1,(q.r i).1,q.p i),q.a,check_pass q adj,fun j => read_chosen q adj j i⟩

end Knowing.Packing
