import Knowing.Scores

/-!
# Printing strict inequalities as decisions of depth at most two

The expressions are acyclic averaging networks on signed inputs and zero.
One may demand positivity at any subset of their nodes after printing.
The printed decisions have at most three individuals in the subject.
-/

open ReasonSpace ReasonSpace.Paper
noncomputable section
namespace Knowing.Averages

inductive Op (I V : Type) where
  | zero
  | pos (i : I)
  | neg (i : I)
  | avg (a b : V)

variable {I V : Type}

def eval (x : I → ℝ) (y : V → ℝ) : Op I V → ℝ
  | .zero => 0
  | .pos i => x i
  | .neg i => -x i
  | .avg a b => (y a + y b)/2

def prior (d : V → ℕ) (k : ℕ) : Op I V → Prop
  | .avg a b => d a < k ∧ d b < k
  | _ => True

structure Network (I V : Type) where
  op : V → Op I V
  level : V → ℕ
  before : ∀ j, prior level (level j) (op j)
  ideal : (I → ℝ) → V → ℝ
  computes : ∀ x j, ideal x j = eval x (ideal x) (op j)

abbrev Names (I V : Type) := I ⊕ V ⊕ V
abbrev Test (I V : Type) := Bool → Term (Names I V) → Prop

def data (i : I) : Term (Names I V) := .point (.inl i)
def out (j : V) : Term (Names I V) := .point (.inr (.inl j))
def aux (j : V) : Term (Names I V) := .point (.inr (.inr j))

/-- The only questions of depth two have the same orientation. -/
def print (r : Test I V) (j : V) : Op I V → Prop
  | .zero => r false (out j)
  | .pos i => r false (.joint (out j) (aux j)) ∧ r true (.joint (data i) (aux j))
  | .neg i => r false (.joint (out j) (data i))
  | .avg a b => r false (.joint (out j) (aux j)) ∧
      r true (.joint (.joint (out a) (out b)) (aux j))

def record (P : Network I V) (A : Set V) (r : Test I V) :=
  (∀ j, print r j (P.op j)) ∧ ∀ j ∈ A, r true (out j)

def test (q : Names I V → ℝ) : Test I V :=
  fun b u => Scores.sign b (Scores.value q u)

variable (P : Network I V) (A : Set V)

theorem sound {q : Names I V → ℝ} (h : record P A (test q)) :
    ∀ j ∈ A, 0 < P.ideal (fun i => q (.inl i)) j := by
  let x := fun i => q (.inl i)
  have lt (j : V) : q (.inr (.inl j)) < P.ideal x j := by
    induction j using WellFounded.induction (measure P.level).wf with
    | h j ih =>
      have p := h.1 j
      have d := P.before j
      rw [P.computes x j]
      cases e : P.op j with
      | zero => simpa [e,print,test,out,Scores.sign,Scores.value,eval] using p
      | pos i =>
        simp [e,print,test,out,aux,data,Scores.sign,Scores.value] at p
        simp only [eval,x]
        linarith
      | neg i =>
        simp [e,print,test,out,data,Scores.sign,Scores.value] at p
        simp only [eval,x]
        linarith
      | avg a b =>
        simp only [e,prior] at d
        simp [e,print,test,out,aux,Scores.sign,Scores.value] at p
        rw [eval]
        linarith [ih a d.1,ih b d.2]
  exact fun j hj => lt_trans (h.2 j hj) (lt j)

open Finset in
private theorem slack [Fintype V] (x : I → ℝ) (h : ∀ j ∈ A, 0 < P.ideal x j) :
    ∃ e : ℝ, 0 < e ∧ ∀ j ∈ A, ((P.level j:ℝ)+1)*e < P.ideal x j := by
  classical
  let B := univ.filter (fun j => j ∈ A)
  by_cases hA : A.Nonempty
  · obtain ⟨j,hj⟩ := hA
    let f := fun i => P.ideal x i / ((P.level i:ℝ)+1)
    obtain ⟨k,hk,small⟩ := B.exists_min_image f ⟨j,mem_filter.mpr ⟨mem_univ _,hj⟩⟩
    have pos : 0 < f k := div_pos (h k (mem_filter.mp hk).2) (by positivity)
    refine ⟨f k / 2,half_pos pos,fun i hi => ?_⟩
    rw [mul_comm,← lt_div_iff₀ (by positivity : (0:ℝ) < P.level i + 1)]
    exact lt_of_lt_of_le (half_lt_self pos) (small i (mem_filter.mpr ⟨mem_univ _,hi⟩))
  exact ⟨1,zero_lt_one,fun i hi => (hA ⟨i,hi⟩).elim⟩

theorem complete [Fintype V] (x : I → ℝ) (h : ∀ j ∈ A, 0 < P.ideal x j) :
    ∃ q : Names I V → ℝ, record P A (test q) := by
  obtain ⟨e,he,gap⟩ := slack P A x h
  let err := fun j => ((P.level j:ℝ)+1)*e
  let y := fun j => P.ideal x j - err j
  let z := fun j => -y j - e/2
  let q : Names I V → ℝ := Sum.elim x (Sum.elim y z)
  refine ⟨q,fun j => ?_,fun j hj => sub_pos.mpr (gap j hj)⟩
  have minErr : e ≤ err j :=
    le_mul_of_one_le_left he.le (by simp)
  have pos (i : V) (lt : P.level i < P.level j) : err i + e ≤ err j := by
    have d : (P.level i:ℝ) + 1 ≤ P.level j := by exact_mod_cast lt
    unfold err
    linarith [mul_le_mul_of_nonneg_right d he.le]
  have d := P.before j
  have eq := P.computes x j
  cases op : P.op j with
  | avg a b =>
    simp only [op,prior] at d
    simp only [op,eval] at eq
    simp [print,test,out,aux,Scores.value,Scores.sign,q,z,y]
    constructor <;> linarith [pos a d.1,pos b d.2]
  | zero | pos _ | neg _ =>
    simp only [op,eval] at eq
    simp [print,test,out,aux,data,Scores.value,Scores.sign,q,z,y]
    try constructor
    all_goals linarith

/-- The equivalence is simultaneous for all choices of later demands. -/
theorem exact [Fintype I] [Fintype V] :
    (∃ s : Laws (Label (Names I V)), record P A (Scores.satisfies s)) ↔
    ∃ x, ∀ j ∈ A, 0 < P.ideal x j := by
  rw [Scores.profiles (record P A)]
  exact ⟨fun ⟨q,h⟩ => ⟨_,sound P A (q:=q) h⟩,fun ⟨x,h⟩ => complete P A x h⟩

end Knowing.Averages
