/-! Counting direct actions requires no geometry. -/
namespace ReasonAlgorithm

inductive Action where
  | read | impose | create
  deriving DecidableEq

inductive Run where
  | done
  | act (a : Action)
  | seq (p q : Run)
  | par (p q : Run)

namespace Run

def cost (price : Action → Nat) : Run → Nat
  | done => 0
  | act a => price a
  | seq p q | par p q => cost price p + cost price q

def count (a : Action) := cost (fun b => if a = b then 1 else 0)
def work := cost (fun _ => 1)

def depth : Run → Nat
  | done => 0
  | act _ => 1
  | seq p q => depth p + depth q
  | par p q => max (depth p) (depth q)

def peak (n : Nat) (p : Run) := n + count .create p

/-- A completed preparation hands its entire stock to the continuation. -/
theorem stages (a : Action) (n : Nat) (p q : Run) :
    count a (seq p q) = count a p + count a q ∧
    depth (seq p q) = depth p + depth q ∧
    peak n (seq p q) = peak (peak n p) q := by
  simp [count,cost,depth,peak,Nat.add_assoc]

/-- A run fits a budget if it fits each action count. -/
def within (b : Action → Nat) (p : Run) := ∀ a, count a p ≤ b a

theorem prefix_within {b : Action → Nat} {p q : Run}
    (h : within b (seq p q)) : within b p := by
  intro a
  have le := h a
  rw [(stages a 0 p q).1] at le
  exact Nat.le_trans (Nat.le_add_right _ _) le

/-- If the answer is already designated, the same budgets work. -/
theorem ready_iff (b : Action → Nat) (p : Run) :
    within b (seq p done) ↔ within b p := by
  simp [within,count,cost]

/-- Bound every compatible pair, retaining dependence on the actual
preparation run. No independent maximization of the two stages is needed. -/
theorem remaining {b : Action → Nat} {p q : Run} :
    within b (seq p q) ↔ within b p ∧ within (fun a => b a - count a p) q := by
  constructor
  · intro ok
    refine ⟨prefix_within ok,fun a => ?_⟩
    have h := ok a
    change count a q ≤ b a - count a p
    rw [(stages a 0 p q).1] at h
    omega
  · rintro ⟨hp,hq⟩ a
    specialize hp a
    specialize hq a
    change count a q ≤ b a - count a p at hq
    rw [(stages a 0 p q).1]
    omega

/-- Each candidate is the set of all its possible runs. A combined candidate
records which continuations can follow each preparation. Cutting at the
required handoff must give a valid preparation, including all its outcomes.
If every preparation can instead finish by reporting existing roles,
construction and the combined task have the same feasible budgets. -/
theorem same_budgets (prep : (Run → Prop) → Prop)
    (both : (Run → Run → Prop) → Prop)
    (cut : ∀ h, both h → prep (fun p => ∃ q, h p q))
    (report : ∀ g, prep g → both (fun p q => g p ∧ q = done))
    (b : Action → Nat) :
    (∃ h, both h ∧ ∀ p q, h p q → within b (seq p q)) ↔
    (∃ g, prep g ∧ ∀ p, g p → within b p) := by
  constructor
  · rintro ⟨h,valid,fits⟩
    refine ⟨_,cut h valid,?_⟩
    rintro p ⟨q,pq⟩
    exact prefix_within (fits p q pq)
  · rintro ⟨g,valid,fits⟩
    refine ⟨_,report g valid,?_⟩
    rintro p q ⟨hp,rfl⟩
    exact (ready_iff b p).mpr (fits p hp)

theorem depth_le (p : Run) : depth p ≤ work p := by
  induction p <;> simp_all only [work,depth,cost] <;> omega

/-- Pricing a run is a separate step after counting its three actions. -/
theorem weighted (p : Run) (price : Action → Nat) :
    cost price p = price .read * count .read p + price .impose * count .impose p +
      price .create * count .create p := by
  induction p with
  | done => simp [cost,count]
  | act a => cases a <;> simp [cost,count]
  | seq _ _ ih jh | par _ _ ih jh =>
    simp only [cost,count,Nat.mul_add] at *
    omega

theorem total (p : Run) : work p =
    count .read p + count .impose p + count .create p := by
  induction p with
  | done => rfl
  | act a => cases a <;> rfl
  | seq _ _ ih jh | par _ _ ih jh =>
    simp only [work,count,cost] at *
    omega

/-- One instance per member of the given group. The list is an
enumeration in the proof, with no priority among members. -/
def one (b : Bool) := seq (act .read) (if b then act .create else done)
def family : List Bool → Run
  | [] => done
  | b :: bs => par (one b) (family bs)

theorem family_cost (bs : List Bool) (price : Action → Nat) :
    cost price (family bs) = bs.length * price .read + bs.count true * price .create := by
  induction bs with
  | nil => simp [family,cost]
  | cons b bs ih =>
    cases b <;> simp [family,one,cost,ih,Nat.add_mul] <;> omega

theorem family_depth (bs : List Bool) : depth (family bs) =
    if true ∈ bs then 2 else if bs = [] then 0 else 1 := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    cases b <;> by_cases h : true ∈ bs <;> by_cases g : bs = [] <;> simp [family,depth,one,ih,h,g]

theorem family_peak (bs : List Bool) :
    peak (bs.length+2) (family bs) = bs.length+2+bs.count true := by
  simp [peak,count,family_cost]

/-- The short-circuiting test on a triangle. -/
def triangle (a b c : Bool) :=
  seq (act .read) (if a then done else
    seq (act .read) (if b then done else one (!c)))

theorem triangle_cost (a b c : Bool) :
    count .read (triangle a b c) = 1 + (if a then 0 else 1) + (if a || b then 0 else 1) ∧
    count .create (triangle a b c) = (if a || b || c then 0 else 1) := by
  cases a <;> cases b <;> cases c <;> decide

/-- A verifier's actions are charged once on the actual combined run. -/
theorem three_stages (a : Action) (n : Nat) (p q v : Run) :
    count a (seq (seq p q) v) = count a p + count a q + count a v ∧
    depth (seq (seq p q) v) = depth p + depth q + depth v ∧
    peak n (seq (seq p q) v) = peak (peak (peak n p) q) v := by
  simp [count,cost,depth,peak,Nat.add_assoc]

end Run

/-- I ranges over all admissible proposals, including incorrect ones.
The supplied run relation records the verdict of each completed run.
Termination of the procedure is a separate obligation. -/
structure Verifies {I : Type} (goal : I → Prop) (runs : I → Bool → Run → Prop) : Prop where
  total : ∀ i, ∃ b v, runs i b v
  correct : ∀ i b v, runs i b v → (b = true ↔ goal i)

namespace Verifies
variable {I : Type} {goal : I → Prop} {runs : I → Bool → Run → Prop}

theorem accept_iff (h : Verifies goal runs) (i : I) :
    (∃ v, runs i true v) ↔ goal i := by
  constructor
  · rintro ⟨v,hv⟩
    exact (h.correct i true v hv).mp rfl
  · intro ok
    obtain ⟨b,v,hv⟩ := h.total i
    have := (h.correct i b v hv).mpr ok
    exact ⟨v,this ▸ hv⟩

theorem reject_iff (h : Verifies goal runs) (i : I) :
    (∃ v, runs i false v) ↔ ¬goal i := by
  constructor
  · rintro ⟨v,hv⟩ ok
    exact Bool.false_ne_true ((h.correct i false v hv).mpr ok)
  · intro bad
    obtain ⟨b,v,hv⟩ := h.total i
    cases b with
    | false => exact ⟨v,hv⟩
    | true => exact (bad ((h.correct i true v hv).mp rfl)).elim

/-- A fixed accepting or rejecting leaf cannot cover opposite cases. -/
theorem same_verdict (h : Verifies goal runs) {i j : I} {b : Bool} {u v : Run}
    (hi : runs i b u) (hj : runs j b v) : goal i ↔ goal j :=
  (h.correct i b u hi).symm.trans (h.correct j b v hj)

end Verifies
end ReasonAlgorithm
