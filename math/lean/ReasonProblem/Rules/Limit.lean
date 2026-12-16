import ReasonProblem.Rules.Uniform

/-! Reading a program's answer and having its instructions available
are different tasks. No reader of outputs alone gives all the moduli. -/
namespace ReasonProblem.BinaryRule
open Current Arithmetic Quantity CollectionOrderSyntax Script Observe Majorant Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Functional := Kind.give Stream .num
def spot (n : Count) : Reader :=
  (numeral (negate (atStart (written (s := Stream)
    (.fill .use (.atValue n)))))).code

theorem spot_at (n : Count) (f : Count → Count) :
    eval (spot n) f = number (!isFirst (f n)) := by
  have h := (numeral (negate (atStart
    (written (s := Stream) (.fill .use (.atValue n)))))).ok f
  change eval (spot n) f = number (!isFirst (f (eval (s := Stream) (.atValue n) f))) at h
  erw [Code.literal] at h
  exact h

theorem spot_binary (n : Count) (f : Count → Count) :
    eval (spot n) f ≤ₙ one := (spot_at n f).symm ▸ number_bit _

theorem spot_blank (n : Count) : eval (spot n) (eval blank) = zero := spot_at _ _

theorem spot_jump (n : Count) : eval (spot n) (eval (jump n)) = one := by
  erw [spot_at,jump_one]
  rfl

def ModulusOnPrograms (p : Reader) (k : Count) :=
  ∀ a b : Code .num .num, Binary (eval a) → Binary (eval b) →
    Agree k (eval a) (eval b) → eval p (eval a) = eval p (eval b)

theorem from_writing (p : Reader) :
    ModulusOnPrograms p (eval (modulus (ordinary p)) zero) :=
  fun _ _ h _ e => uniform (ordinary p) zero h e

theorem spot_needs (n k : Count) (h : ModulusOnPrograms (spot n) k) : n <ₙ k := by
  apply (split_order _ _).resolve_right
  intro e
  have eq := h blank (jump n) blank_binary (jump_binary n)
    (fun i g => jump_agrees _ i (g.then_le e))
  exact no_zero _ ((spot_jump n).symm.trans (eq.symm.trans (spot_blank n)))

/-- No uniform higher-order instruction for this task, even restricted
to readers that always return one of two replies. -/
theorem no_modulus_reader (c : Code Functional .num)
    (h : ∀ p : Reader, (∀ f, eval p f ≤ₙ one) →
      ModulusOnPrograms p (eval c (eval p))) : False := by
  let k := eval (expanded c) (fun _ => one)
  have e : eval c (eval (spot k)) ≤ₙ k :=
    works c _ _ (fun f _ _ => spot_binary k f)
  exact (spot_needs k _ (h _ (spot_binary k))).not_le e

/-- When numerical replies need not be bounded, even a single
reader need not have a modulus independent of the input. -/
def indirect : Reader := .fill .use (.fill .use .base)

def highAt (k : Count) (v : Bool) : Code .num .num :=
  (conditional (le (value .num (next k)) (use .num))
    (value .num (number v)) (value .num (next k))).code

theorem high_at (k : Count) (v : Bool) (i : Count) :
    eval (highAt k v) i = if below (next k) i then number v else next k :=
  (conditional (le (value .num (next k)) (use .num))
    (value .num (number v)) (value .num (next k))).ok _

theorem early (k : Count) (v : Bool) (i : Count) (h : i ≤ₙ k) :
    eval (highAt k v) i = next k :=
  (high_at _ _ _).trans (ite_eq_right fun e => h.not_lt ((below_iff _ _).mp e))

theorem indirect_at (k : Count) (v : Bool) :
    eval indirect (eval (highAt k v)) = number v := by
  change eval (highAt k v) (eval (highAt k v) zero) = number v
  rw [early _ _ _ (first _),high_at,ite_eq_left ((below_iff _ _).mpr (le_self _))]

theorem unbounded (k : Count) :
    ∃ a b : Code .num .num, Agree k (eval a) (eval b) ∧
      eval indirect (eval a) ≠ eval indirect (eval b) := by
  refine ⟨highAt k false,highAt k true,fun i h =>
    (early _ _ _ h.le).trans (early _ _ _ h.le).symm,?_⟩
  rw [indirect_at,indirect_at]
  exact fun h => no_zero _ h.symm

end ReasonProblem.BinaryRule
