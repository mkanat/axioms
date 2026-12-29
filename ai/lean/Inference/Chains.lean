import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Push
import Mathlib.Data.Finset.Max
import Mathlib.Data.Fintype.Card
import Mathlib.Tactic.Linarith

/-! Parts II and III. A vertex is a difference. The menu of comparisons
determines whether we are asking individual questions or comparing arbitrary
differences. Ranks specify weak orders. Only comparisons of ranks matter. -/

namespace Inference

variable {V : Type*}

/-- Knowing a comparison includes knowing whether it was a tie. -/
def Same (r s : V → ℝ) (x y : V) : Prop :=
  (r x ≤ r y ↔ s x ≤ s y) ∧ (r y ≤ r x ↔ s y ≤ s x)

def Agrees (r s : V → ℝ) (K : Finset (V × V)) : Prop :=
  ∀ e ∈ K, Same r s e.1 e.2

def Forces (r : V → ℝ) (K : Finset (V × V)) (x y : V) : Prop :=
  ∀ s, Agrees r s K → Same r s x y

def Describes (r : V → ℝ) (K menu : Finset (V × V)) : Prop :=
  ∀ e ∈ menu, Forces r K e.1 e.2

def Joins (e : V × V) (x y : V) := e = (x,y) ∨ e = (y,x)

inductive Chain (r : V → ℝ) (K : Finset (V × V)) (x : V) : V → ℕ → Prop
  | start : Chain r K x x 0
  | step {y z n e} : Chain r K x y n → e ∈ K → Joins e y z →
      r y ≤ r z → Chain r K x z (n+1)

variable {r s : V → ℝ} {K L : Finset (V × V)} {x y z : V} {n : ℕ}

theorem Same.symm (h : Same r s x y) : Same r s y x := ⟨h.2,h.1⟩

theorem Same.trans (a : Same r s x y) (b : Same r s y z)
    (h : r x ≤ r y) (k : r y ≤ r z) : Same r s x z := by
  unfold Same at *
  grind

theorem Forces.symm (h : Forces r K x y) : Forces r K y x :=
  fun s hs => (h s hs).symm

/-- A comparison can be read in either orientation. -/
theorem Joins.forces {e : V × V} (j : Joins e x y) (h : Forces r K e.1 e.2) :
    Forces r K x y := by
  rcases j with rfl | rfl
  · exact h
  · exact h.symm

theorem Chain.mono (p : Chain r K x y n) (h : K ⊆ L) : Chain r L x y n := by
  induction p with
  | start => exact .start
  | step _ he j le ih => exact .step ih (h he) j le

theorem Chain.correct (p : Chain r K x y n) : r x ≤ r y ∧ Forces r K x y := by
  induction p with
  | start => exact ⟨le_rfl, fun _ _ => by simp [Same]⟩
  | step _ he j le ih =>
    exact ⟨ih.1.trans le, fun s hs =>
      (ih.2 s hs).trans (j.forces (fun _ ht => ht _ he) s hs) ih.1 le⟩

/-- A chain of length n needs at most n distinct answers. -/
theorem Chain.support (p : Chain r K x y n) :
    ∃ L ⊆ K, L.card ≤ n ∧ Chain r L x y n := by
  classical
  induction p with
  | start => exact ⟨∅, Finset.empty_subset _, le_rfl, .start⟩
  | @step y z n e _ he j le ih =>
    obtain ⟨L,hL,hc,hp⟩ := ih
    exact ⟨insert e L, Finset.insert_subset he hL,
      (Finset.card_insert_le ..).trans (Nat.succ_le_succ hc),
      .step (hp.mono (Finset.subset_insert ..)) (Finset.mem_insert_self ..) j le⟩

def Closed (r : V → ℝ) (K : Finset (V × V)) (S : Finset V) : Prop :=
  ∀ e ∈ K, ∀ a b, Joins e a b → a ∈ S → r a ≤ r b → b ∈ S

/-- Grow a rooted tree by adding one fresh vertex per comparison. -/
theorem grow (r : V → ℝ) (K : Finset (V × V)) (x : V) :
    ∃ S : Finset V, ∃ L ⊆ K, x ∈ S ∧ Closed r K S ∧ S.card = L.card + 1 ∧
      ∀ y ∈ S, ∃ n ≤ L.card, Chain r L x y n := by
  classical
  suffices aux : ∀ m : ℕ, ∀ (S : Finset V) (L : Finset (V × V)), L ⊆ K →
      L.card + m = K.card → x ∈ S → S.card = L.card + 1 →
      (∀ e ∈ L, e.1 ∈ S ∧ e.2 ∈ S) →
      (∀ y ∈ S, ∃ n ≤ L.card, Chain r L x y n) →
      ∃ T : Finset V, ∃ M ⊆ K, x ∈ T ∧ Closed r K T ∧ T.card = M.card + 1 ∧
        ∀ y ∈ T, ∃ n ≤ M.card, Chain r M x y n by
    exact aux K.card {x} ∅ (by simp) (by simp) (by simp) (by simp) (by simp)
      (by simp; exact .start)
  intro m
  induction m using Nat.strong_induction_on with
  | ind m ih =>
    intro S L sub budget hx size ends paths
    by_cases done : Closed r K S
    · exact ⟨S,L,sub,hx,done,size,paths⟩
    unfold Closed at done
    push Not at done
    obtain ⟨e,he,a,b,j,ha,le,hb⟩ := done
    have fresh : e ∉ L := by
      intro mem
      specialize ends e mem
      rcases j with rfl | rfl
      · exact hb ends.2
      · exact hb ends.1
    have sub' := Finset.insert_subset he sub
    have bound := Finset.card_le_card sub'
    rw [Finset.card_insert_of_notMem fresh] at bound
    apply ih (m-1) (by omega) (insert b S) (insert e L) sub' _ (by simp [hx])
    · simp [fresh,hb,size]
    · intro f hf
      rcases Finset.mem_insert.mp hf with rfl | hf
      · rcases j with rfl | rfl <;> simp [ha]
      · exact ⟨Finset.mem_insert_of_mem (ends f hf).1, Finset.mem_insert_of_mem (ends f hf).2⟩
    · intro v hv
      rw [Finset.card_insert_of_notMem fresh]
      rcases Finset.mem_insert.mp hv with rfl | hv
      · obtain ⟨n,hn,p⟩ := paths a ha
        exact ⟨n+1,by omega,.step (p.mono (Finset.subset_insert ..))
          (Finset.mem_insert_self ..) j le⟩
      · obtain ⟨n,hn,p⟩ := paths v hv
        exact ⟨n,by omega,p.mono (Finset.subset_insert ..)⟩
    · rw [Finset.card_insert_of_notMem fresh]
      omega

/-- Every supplied answer survives moving a closed set upward, including ties. -/
theorem Closed.shift [DecidableEq V] {S : Finset V} (closed : Closed r K S)
    {t : ℝ} (ht : 0 ≤ t) : Agrees r (fun v => if v ∈ S then r v + t else r v) K := by
  rintro ⟨a,b⟩ he
  have ab := closed _ he a b (.inl rfl)
  have ba := closed _ he b a (.inr rfl)
  simp only [Same]
  split_ifs <;> grind

/-- Move a closed set upward. If y is outside, the answer changes. -/
theorem Forces.mem (f : Forces r K x y) (h : r x ≤ r y)
    {S : Finset V} (hx : x ∈ S) (closed : Closed r K S) : y ∈ S := by
  classical
  by_contra hy
  let t := r y - r x + 1
  have := (f _ (closed.shift (t := t) (by linarith))).1.mp h
  simp [hx,hy,t] at this
  linarith

/-- The shortest chain rule, including the case where no chain exists.
Orient the target in increasing order and omit it from the available menu. -/
theorem shortest_chain (h : r x ≤ r y) (K : Finset (V × V)) (budget : ℕ) :
    (∃ L ⊆ K, L.card ≤ budget ∧ Forces r L x y) ↔
      ∃ n ≤ budget, Chain r K x y n := by
  constructor
  · rintro ⟨L,sub,c,f⟩
    obtain ⟨S,M,hM,hx,closed,_,paths⟩ := grow r L x
    obtain ⟨n,hn,p⟩ := paths y (f.mem h hx closed)
    exact ⟨n, hn.trans ((Finset.card_le_card hM).trans c), p.mono (hM.trans sub)⟩
  · rintro ⟨n,hn,p⟩
    obtain ⟨L,sub,c,q⟩ := p.support
    exact ⟨L,sub,c.trans hn,q.correct.2⟩

/-- A different single question cannot force the target. Conversely, when
we control the ranks, inserting a third difference between the two suffices. -/
theorem two_answers (ne : x ≠ y)
    (excluded : ∀ e ∈ K, ¬ Joins e x y)
    (left : (x,z) ∈ K) (right : (z,y) ∈ K) :
    (∀ r : V → ℝ, ∀ L ⊆ K, Forces r L x y → 2 ≤ L.card) ∧
    (∀ r : V → ℝ, r x ≤ r z → r z ≤ r y →
      ∃ L ⊆ K, L.card ≤ 2 ∧ Forces r L x y) := by
  have lower (s : V → ℝ) (a b : V) (ab : a ≠ b)
      (skip : ∀ e ∈ K, ¬ Joins e a b) (le : s a ≤ s b)
      (L : Finset (V × V)) (sub : L ⊆ K) (force : Forces s L a b) : 2 ≤ L.card := by
    obtain ⟨n,c,p⟩ := (shortest_chain le K L.card).mp ⟨L,sub,le_rfl,force⟩
    cases p with
    | start => contradiction
    | step q he j _ =>
      cases q with
      | start => exact (skip _ he j).elim
      | step => omega
  constructor
  · intro s L sub f
    rcases le_total (s x) (s y) with h | h
    · exact lower s x y ne excluded h L sub f
    · exact lower s y x ne.symm (fun e he j => excluded e he (Or.symm j)) h L sub f.symm
  · intro s hx hy
    exact (shortest_chain (hx.trans hy) K 2).mpr
      ⟨2,le_rfl,.step (.step .start left (.inl rfl) hx) right (.inl rfl) hy⟩

end Inference
