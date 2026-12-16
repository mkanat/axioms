import Knowing.DecisionLoop
import Knowing.LevelCost

/-!
# A decision or one less input bit

Here the hypotheses fix d and r for the entire run. A menu is
supplied only if it has at least one map and enough selector bits.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset Knowing.Shrink
open scoped Classical

section
variable {k r d : ℕ} (v : Bits (k+1) → Bool) (L : Lists (k+1))

def feasible {n : ℕ} (f : Bits n → Bool) := ∃ x, f x = true

def direct (r : ℕ) := ∃ a ∈ trials L r, v a = true

def chooseMap (room : (k+1)*d ≤ 2^r) : Stage (Menu k r) :=
  if h : (maps L r d).Nonempty then .next (menu L r d room h) else .done false

def reduceOnce (room : (k+1)*d ≤ 2^r) : Stage (Menu k r) :=
  if direct v L r then .done true
  else if Fits L r d then chooseMap L room else .done (decide (feasible v))

def afterMenu (m : Menu k r) := feasible (fun x => v (m.generate x))

theorem once_correct (room : (k+1)*d ≤ 2^r) (ok : Correct (solutions v) L) :
    (reduceOnce v L room).holds (afterMenu v) ↔ feasible v := by
  unfold reduceOnce
  split
  next found =>
    obtain ⟨x,_,hx⟩ := found
    exact ⟨fun _ => ⟨x,hx⟩,fun _ => rfl⟩
  next none =>
    split
    next fits =>
      have preserve (yes : feasible v) :
          ∃ ne, afterMenu v (menu L r d room ne) := by
        have many : 2^(r+1) ≤ (solutions v).card := by
          by_contra! few
          obtain ⟨x,hx⟩ := yes
          exact none ⟨x,small _ _ _ ok few (mem_solutions.mpr hx),hx⟩
        obtain ⟨b,hb,a,ha,eq⟩ := hits _ _ _ _ ok fits many
        let ne := show (maps L r d).Nonempty from ⟨b,hb⟩
        obtain ⟨x,hx⟩ := ((menu L r d room ne).image a).mpr ⟨b,hb,eq⟩
        refine ⟨ne,x,?_⟩
        change v ((menu L r d room ne).generate x) = true
        rw [hx]
        exact mem_solutions.mp ha
      unfold chooseMap
      split
      next ne =>
        constructor
        · rintro ⟨x,hx⟩
          exact ⟨_,hx⟩
        exact fun yes => (preserve yes).choose_spec
      next no =>
        exact ⟨(fun h => by cases h),fun yes => (no (preserve yes).choose).elim⟩
    exact decide_eq_true_iff

end

variable {I : Type} {e : I → Word} {k r d : I → ℕ}
  {v : ∀ i, Bits (k i+1) → Bool} {L : ∀ i, Lists (k i+1)}

theorem Point.exhaust {a : I → ℕ} {w : ∀ i, Bits (a i) → Bool}
    (ev : Point e w) (s : Small e (fun i => Bits (a i))) :
    Test e (fun i => feasible (w i)) :=
  (s.sets.exists_mem (p:=fun i x => w i x = true)
    (((ev.over _).eval (item _ _)).test)).iff fun _ => by simp [feasible]

theorem choiceCost (p : Point e (fun i => lookup (L i)))
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hd : E e d)
    (room : ∀ i, (k i+1)*d i ≤ 2^r i) :
    E e (fun i => chooseMap (L i) (room i)) := by
  let U := fun i => Menu (k i) (r i)
  let ne := fun i => (maps (L i) (r i) (d i)).Nonempty
  have m := mapsCost p hk.succ hr hB hd
  unfold chooseMap
  apply m.nonempty.branch
  · have data : E (Fast.on e ne) (fun x => menu (L x.val) _ _ (room x.val) x.property) :=
      m.on ne
    exact data.next
  exact (fixed false).done (fun i => U i.val)

theorem reduceCost (ev : Point e v) (p : Point e (fun i => lookup (L i)))
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i) :
    E e (fun i => reduceOnce (v i) (L i) (room i)) := by
  let U := fun i => Menu (k i) (r i)
  let fits := fun i => Fits (L i) (r i) (d i)
  let no := fun i => ¬fits i
  have good := fitsCost p hk.succ hB hd
  have full := fallback (k:=fun x : Subtype no => k x.val+1) (L:=fun x => L x.val)
    (r:=fun x => r x.val) (d:=fun x => d x.val) (p.on no) (hk.succ.on no)
    (hB.on no) (fun x => x.property) (fun x => many x.val)
  have backup := ((ev.on no).exhaust full).decide.done (fun x => U x.val)
  have choose := choiceCost p hk hr hB hd room
  have rest : E e (fun i => if fits i then chooseMap (L i) (room i)
      else Stage.done (decide (feasible (v i)))) := by
    apply good.cases
    · exact (choose.on fits).congr fun x => (ite_eq_left x.property).symm
    exact backup.congr fun x => (ite_eq_right x.property).symm
  have t := trialsCost p hB.nextPower hk.succ
  have done : Test e (fun i => direct (v i) (L i) (r i)) :=
    t.exists_mem (p:=fun i x => v i x = true) (((ev.over _).eval (item _ _)).test)
  exact done.choose ((fixed true).done U) rest

theorem Point.restrict (ev : Point e v) (comp : ListsOutputs)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i) :
    ∃ s : ∀ i, Stage (Menu (k i) (r i)), E e s ∧
      ∀ i, (s i).holds (afterMenu (v i)) ↔ feasible (v i) := by
  obtain ⟨L,hL,ok⟩ := ev.listing comp hk.succ
  exact ⟨_,reduceCost ev hL hk hr hB hd many room,fun i => once_correct _ _ (room i) (ok i)⟩

end Knowing.Fast
