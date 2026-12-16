import Knowing.ChainCost

/-! # A uniform step, including chains reached adaptively -/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset
open scoped Classical

section
variable {k r n : ℕ} (v : Word → Bool) (t : Chain (k+1) r n)

theorem push_correct (m : Menu k r) :
    possible v (t.push m) ↔ afterMenu (along v t) m := by
  simp only [possible,afterMenu,feasible,along,Chain.expands]

theorem leaf (t : Chain 0 r n) : along v t ∅ = true ↔ possible v t := by
  refine ⟨fun h => ⟨_,h⟩,?_⟩
  rintro ⟨x,h⟩
  have eq : x = ∅ := by ext i; exact i.elim0
  rwa [eq] at h

end

variable {I : Type} {e : I → Word} {k r n d : I → ℕ} {v : I → Word → Bool}

theorem Point.shrink (ev : Point e v) (comp : ListsOutputs)
    {u : ∀ i, Chain (k i+1) (r i) (n i)} (h : E e u)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hn : E e n) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i) :
    ∃ c : ∀ i, Stage (Chain (k i) (r i) (n i+1)), E e c ∧
      ∀ i, (c i).holds (possible (v i)) ↔ possible (v i) (u i) := by
  have f := ev.along h hk.succ hr hB hn
  obtain ⟨s,time,good⟩ := f.restrict comp hk hr hB hd many room
  let D := fun i => Menu (k i) (r i)
  let attach := fun i (m : D i) => Stage.next ((u i).push m)
  have a : Point e attach := ((h.up D).push (inner e D)).next
  refine ⟨_,time.bind a,fun i => Iff.trans ?_ (good i)⟩
  exact Stage.bind_ok (s i) (fun m => push_correct (v i) (u i) m)

abbrev Status (k r n : ℕ) := Stage (Chain k r n)
def solvable {k r n : ℕ} (f : Word → Bool) (s : Status k r n) := s.holds (possible f)

theorem Point.nextState (ev : Point e v) (comp : ListsOutputs)
    {old : ∀ i, Status (k i+1) (r i) (n i)} (h : E e old)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hn : E e n) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i) :
    ∃ c : ∀ i, Status (k i) (r i) (n i+1), E e c ∧
      ∀ i, solvable (v i) (c i) ↔ solvable (v i) (old i) := by
  let D := fun i => Chain (k i+1) (r i) (n i)
  obtain ⟨g,time,spec⟩ := (ev.up D).shrink comp (inner e D) (hk.up D) (hr.up D)
    (hB.up D) (hn.up D) (hd.up D) (fun x => many x.1) (fun x => room x.1)
  let next : ∀ i, D i → Status (k i) (r i) (n i+1) := fun i a => g ⟨i,a⟩
  have a : Point e next := time
  refine ⟨_,h.bind (B:=fun i => Chain (k i) (r i) (n i+1)) a,fun i => ?_⟩
  exact Stage.bind_ok (old i) (fun a => spec ⟨i,a⟩)

theorem Point.transition (ev : Point e v) (comp : ListsOutputs)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hn : E e n) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i)
    {w : I → ℕ} (eq : ∀ i, w i = k i+1) :
    ∃ f : ∀ i, Status (w i) (r i) (n i) → Status (k i) (r i) (n i+1), Point e f ∧
      ∀ i s, solvable (v i) (f i s) ↔ solvable (v i) s := by
  rw [show w = fun i => k i + 1 from funext eq]
  let D := fun i => Status (k i+1) (r i) (n i)
  obtain ⟨g,time,spec⟩ := (ev.up D).nextState comp (inner e D) (hk.up D) (hr.up D)
    (hB.up D) (hn.up D) (hd.up D) (fun x => many x.1) (fun x => room x.1)
  exact ⟨fun i a => g ⟨i,a⟩,time,fun i a => spec ⟨i,a⟩⟩

theorem Point.terminal (ev : Point e v) (zero : ∀ i, k i = 0)
    (hr : E e r) (hB : E e (fun i => 2^r i)) (hn : E e n) :
    Test (extra e (fun i => Status (k i) (r i) (n i))) (fun x => solvable (v x.1) x.2) := by
  rw [show k = fun _ => 0 from funext zero]
  let S := fun i => Status 0 (r i) (n i)
  let D := fun x : Sigma S => Chain 0 (r x.1) (n x.1)
  have one := ((ev.up S).up D).along (inner _ _) (fixed 0)
    ((hr.up S).up D) ((hB.up S).up D) ((hn.up S).up D)
  exact (inner e S).holds (p:=fun x => possible (v x.1))
    ((one.eval (fixed ∅)).test.iff fun _ => leaf _ _)

end Knowing.Fast
