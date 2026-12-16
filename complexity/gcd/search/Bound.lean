import GCDOptimum

/-! Counts used by the short-work obstruction in README.md. -/
namespace GCDSearchCheck
open Polynomial

abbrev Arms := ℕ × ℕ

def cover : ℕ → List Arms → Bool
  | 0, xs => xs.isEmpty
  | w+1, xs =>
    xs.isEmpty || (w+1 > 4) || (w+1 == 4 && xs.length ≤ 4) ||
      (w+1 == 3 && xs.length ≤ 1) ||
      ([0,1,2] : List (Fin 3)).any fun i =>
        let answer (x : Arms) := ReasonGCD.Compatibility.cut i x.1 x.2
        cover w (xs.filter fun x => answer x == .lt) &&
        cover w (xs.filter fun x => answer x == .gt)

def five : List Arms := [(1,3),(1,2),(1,1),(2,1),(3,1)]

theorem short_budget : cover 4 five = false ∧ cover 5 five = true ∧
    cover 1 [(1,1)] = true ∧ cover 1 [(1,2),(1,1),(2,1)] = false ∧
    cover 2 [(1,2),(1,1),(2,1)] = true := by decide

/-- A row of the lifted equations, in the order v, y, 1. -/
structure Row where
  a : ℝ
  b : Polynomial ℝ
  c : Polynomial ℝ
  db : b.natDegree ≤ 1
  dc : c.natDegree ≤ 2

noncomputable def minor (p q : Row) := C p.a * q.b - C q.a * p.b
noncomputable def determinant (p q r : Row) :=
  minor p q * r.c + minor q r * p.c + minor r p * q.c

theorem linear (p q : Row) : (minor p q).natDegree ≤ 1 := by
  refine natDegree_sub_le _ _ |>.trans (max_le ?_ ?_)
  · exact (natDegree_mul_le).trans (by simpa using q.db)
  · exact (natDegree_mul_le).trans (by simpa using p.db)

theorem cubic (p q r : Row) : (determinant p q r).natDegree ≤ 3 := by
  have summand (i j k : Row) : (minor i j * k.c).natDegree ≤ 3 :=
    natDegree_mul_le.trans (Nat.add_le_add (linear i j) k.dc)
  exact (natDegree_add_le _ _).trans (max_le
    ((natDegree_add_le _ _).trans (max_le (summand p q r) (summand q r p))) (summand r p q))

theorem vanishes (p q r : Row) (x v y : ℝ)
    (hp : p.a*v + p.b.eval x*y + p.c.eval x = 0)
    (hq : q.a*v + q.b.eval x*y + q.c.eval x = 0)
    (hr : r.a*v + r.b.eval x*y + r.c.eval x = 0) :
    (determinant p q r).eval x = 0 := by
  simp only [determinant,minor,eval_add,eval_mul,eval_sub,eval_C]
  rw [show p.c.eval x = -(p.a*v + p.b.eval x*y) by linarith,
      show q.c.eval x = -(q.a*v + q.b.eval x*y) by linarith,
      show r.c.eval x = -(r.a*v + r.b.eval x*y) by linarith]
  ring

theorem capacity (p q r : Row) (regular : minor p q ≠ 0)
    (nontrivial : determinant p q r ≠ 0) (s : Finset ℝ)
    (hit : ∀ x ∈ s, (minor p q).eval x = 0 ∨
      ∃ v y : ℝ, p.a*v + p.b.eval x*y + p.c.eval x = 0 ∧
        q.a*v + q.b.eval x*y + q.c.eval x = 0 ∧ r.a*v + r.b.eval x*y + r.c.eval x = 0) :
    s.card ≤ 4 := by
  have sub : s.val ⊆ (minor p q * determinant p q r).roots := by
    intro x hx
    apply (mem_roots (mul_ne_zero regular nontrivial)).mpr
    rw [IsRoot.def,eval_mul]
    rcases hit x hx with hz|⟨v,y,hp,hq,hr⟩
    · rw [hz,zero_mul]
    · rw [vanishes p q r x v y hp hq hr,mul_zero]
  exact (card_le_degree_of_subset_roots sub).trans
    (natDegree_mul_le.trans (Nat.add_le_add (linear p q) (cubic p q r)))

end GCDSearchCheck
