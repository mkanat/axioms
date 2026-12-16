import Knowing.Collapse

/-!
# Iterated search with an arbitrary description of circuits

All guesses, including the ones outside the uniqueness promise, are
used as supplied. Each continuation makes a single recursive call.
The parameter d is fixed for the entire run.
-/

noncomputable section
namespace Knowing.Shrink
open Hash Finset
open scoped Classical

def Found {α : Type} (S : Finset α) (x : Option α) :=
  (∀ a, x = some a → a ∈ S) ∧ (S.Nonempty → ∃ a, x = some a)

def extract {α : Type} (S : Finset α) : Option α :=
  if h : S.Nonempty then some (Classical.choose h) else none

theorem extracted {α : Type} (S : Finset α) : Found S (extract S) := by
  unfold extract
  split
  next h =>
    refine ⟨fun a e => ?_,fun _ => ⟨_,rfl⟩⟩
    rw [← Option.some.inj e]
    exact Classical.choose_spec h
  next h => exact ⟨fun _ e => by contradiction,fun w => (h w).elim⟩

namespace System
variable {k r d : ℕ} {X : ℕ → Type} (M : System X r)

def solve (d : ℕ) : (k : ℕ) → X k → Option (Bits k)
  | 0, F => extract (M.accepted F)
  | k+1, F =>
    if ok : (M.checked F).Nonempty then some (Classical.choose ok)
    else if Fits (M.list F) r d then
      if room : (k+1)*d ≤ 2^r then
        if has : (maps (M.list F) r d).Nonempty then
          let m := menu (M.list F) r d room has
          (solve d k (M.compose F m)).map m.generate
        else none
      else extract (M.accepted F)
    else extract (M.accepted F)

theorem search (ok : M.Sound) (F : X k) : Found (M.accepted F) (M.solve d k F) := by
  induction k with
  | zero => rw [solve]; exact extracted _
  | succ k ih =>
    rw [solve]
    split
    next good =>
      refine ⟨fun a e => ?_,fun _ => ⟨_,rfl⟩⟩
      rw [← Option.some.inj e,M.mem]
      exact (mem_filter.mp (Classical.choose_spec good)).2
    next miss =>
      split
      next fits =>
        split
        next room =>
          split
          next has =>
            let m := menu (M.list F) r d room has
            obtain ⟨sound,complete⟩ := ih (M.compose F m)
            constructor
            · intro a e
              obtain ⟨x,hx,rfl⟩ := Option.map_eq_some_iff.mp e
              exact (M.transfer F m _).mp (sound _ hx)
            intro yes
            obtain ⟨_,sat⟩ := M.retained d ok F miss yes fits room
            obtain ⟨x,e⟩ := complete sat
            exact ⟨_,Option.map_eq_some_iff.mpr ⟨x,e,rfl⟩⟩
          next no =>
            refine ⟨fun _ e => by contradiction,fun yes => ?_⟩
            obtain ⟨has,_⟩ := M.retained d ok F miss yes fits room
            exact (no has).elim
        exact extracted _
      exact extracted _

theorem decides (ok : M.Sound) (F : X k) :
    (M.solve d k F).isSome = true ↔ ∃ x, M.eval F x = true := by
  obtain ⟨sound,complete⟩ := M.search (d:=d) ok F
  rw [Option.isSome_iff_exists]
  constructor
  · rintro ⟨a,h⟩
    exact ⟨a,(M.mem F a).mp (sound a h)⟩
  rintro ⟨a,h⟩
  exact complete ⟨a,(M.mem F a).mpr h⟩

/-- If the selector budget is fixed for the initial size, every
positive-dimensional call has the same budget. The other exhaustive
branch costs at most the size of a printed group. -/
theorem cost (bound : k ≤ d) (enough : d*d ≤ 2^r) (F : X k) :
    k*d ≤ 2^r ∧ (¬Fits (M.list F) r d →
      ∃ t ∈ levels k, Fintype.card (Bits k) ≤ (groups (M.list F) (r+1) t).card) :=
  ⟨(Nat.mul_le_mul_right _ bound).trans enough,fun h => overflow _ _ _ h bound⟩

def fromReplies {m : ℕ} (o : {n : ℕ} → X n → Oracle n m) : System X r :=
  { M with list := fun F => parse (predict (o F)) }

theorem compare {m : ℕ} (o : {n : ℕ} → X n → Oracle n m)
    (ok : ∀ {n} (F : X n), Compares (M.accepted F) (o F)) (F : X k) :
    Found (M.accepted F) ((M.fromReplies o).solve d k F) := by
  have h : (M.fromReplies o).Sound := fun G => parse_ok _ (predicts _ (ok G))
  exact (M.fromReplies o).search h F

end System
end Knowing.Shrink
