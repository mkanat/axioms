import ReasonProblem.Translation.Machine
import ReasonProblem.Finite.Build

/-! Translate each constructor. At a function type the transmitted
numeral is an index of a body with its environment already supplied. -/
namespace ReasonProblem.Interpret.Recursive
open Current Script

def compile (l : Library) : {s t : Kind} → Code s t → Program
  | _,_,.use => Nat.Partrec.Code.id
  | _,_,.thenDo p q => .comp (compile l q) (compile l p)
  | _,_,.skip => .zero
  | _,_,.pair p q => .pair (compile l p) (compile l q)
  | _,_,.left => .left
  | _,_,.right => .right
  | _,_,.first p => .pair .zero (compile l p)
  | _,_,.second p => .pair (.const 1) (compile l p)
  | _,_,.branch r p q =>
    .comp (useBranch l (compile l p) (compile l q)) (.pair Nat.Partrec.Code.id (compile l r))
  | _,_,.keep p => .comp l.save (.pair (.const (index (compile l p))) Nat.Partrec.Code.id)
  | _,_,.fill p q => .comp l.call (.pair (compile l p) (compile l q))
  | _,_,.base => .zero
  | _,_,.step p => .comp .succ (compile l p)
  | _,_,.repeatOn n z f =>
    .comp (.prec (compile l z) (compile l f)) (.pair Nat.Partrec.Code.id (compile l n))

def store (l : Library) : {s : Kind} → Data s → ℕ
  | _,.unit => 0
  | _,.num n => standard n
  | _,.both x y => pair (store l x) (store l y)
  | _,.first x => pair 0 (store l x)
  | _,.second x => pair 1 (store l x)
  | _,.kept p x => index ((compile l p).curry (store l x))

theorem retain_env (l : Library) (p : Program) (n : ℕ) :
    (l.save.comp (.pair (.const (index p)) Nat.Partrec.Code.id)).eval n =
      Part.some (index (p.curry n)) :=
  (chain _ _ _ _ (both (Nat.Partrec.Code.eval_const _ _) (Nat.Partrec.Code.eval_id _))).trans
    (l.retain _ _)

theorem literal (l : Library) (s : Kind) (x : ℕ) :
    ∀ i, (compile l (Code.atValue (s := s) i)).eval x = Part.some (standard i) := by
  apply Attach.every (fun i => (compile l (Code.atValue (s := s) i)).eval x =
    Part.some (standard i))
  · rfl
  intro i h
  exact chain _ .succ _ _ h

theorem repeated (r z f : Program) {x n : ℕ} (e : r.eval x = Part.some n) :
    ((z.prec f).comp (.pair Nat.Partrec.Code.id r)).eval x = (z.prec f).eval (pair x n) :=
  chain _ _ _ _ (both (Nat.Partrec.Code.eval_id _) e)

variable {s t : Kind} {p : Code s t} {x : Data s} {y : Data t}

theorem preserves (l : Library) (r : Run p x y) :
    (compile l p).eval (store l x) = Part.some (store l y) := by
  induction r with
  | use => exact Nat.Partrec.Code.eval_id _
  | skip | base => rfl
  | thenDo _ _ h k => exact (chain _ _ _ _ h).trans k
  | pair _ _ h k => exact both h k
  | left => exact fst _ _
  | right => exact snd _ _
  | first _ h => exact both (f := .zero) (a := 0) rfl h
  | second _ h => exact both (Nat.Partrec.Code.eval_const 1 _) h
  | @branchL _ _ _ _ r x a p y q _ _ h k =>
    exact (chain _ _ _ _ (both (Nat.Partrec.Code.eval_id _) h)).trans
      ((first l (compile l p) (compile l q) (store l x) (store l a)).trans k)
  | @branchR _ _ _ _ r x b q y p _ _ h k =>
    exact (chain _ _ _ _ (both (Nat.Partrec.Code.eval_id _) h)).trans
      ((second l (compile l p) (compile l q) (store l x) (store l b)).trans k)
  | keep => exact retain_env _ _ _
  | @fill _ _ _ p x _ b w q a y _ _ _ h k g =>
    exact (chain _ _ _ _ (both h k)).trans
      ((l.invoke ((compile l b).curry (store l w)) (store l a)).trans
        ((Nat.Partrec.Code.eval_curry _ _ _).trans g))
  | step _ h => exact chain _ .succ _ _ h
  | @start _ _ r x z y f _ _ h k =>
    exact (repeated _ _ _ h).trans ((Nat.Partrec.Code.eval_prec_zero _ _ _).trans k)
  | @more s _ r x i z f u y _ _ _ h k g =>
    have prev := (repeated _ (compile l z) (compile l f)
      (literal l s (store l x) i)).symm.trans k
    apply (repeated _ (compile l z) (compile l f) h).trans
    apply (Nat.Partrec.Code.eval_prec_succ _ _ _ (standard i)).trans
    change ((compile l z).prec (compile l f) |>.eval (pair (store l x) (standard i))).bind
      (fun j => (compile l f).eval (pair (store l x) (pair (standard i) j))) = _
    rw [prev]
    exact (Part.bind_some _ _).trans g

end ReasonProblem.Interpret.Recursive

namespace ReasonProblem.Interpret.Recursive
open Current Script Instructions

def numbers (p : Code .num .num) (i : ℕ) := standard (eval p (standard.symm i))

theorem execution (l : Library) (p : Code .num .num) (i : ℕ) :
    (compile l p).eval i = Part.some (numbers p i) := by
  obtain ⟨v,r,m⟩ := Script.execution p (.num (standard.symm i)) _ (supplies _)
  have h := preserves l r
  have e : v = .num (eval p (standard.symm i)) := m.down
  rw [e] at h
  change (compile l p).eval (standard (standard.symm i)) = Part.some (numbers p i) at h
  rw [standard.apply_symm_apply] at h
  exact h

theorem computable (p : Code .num .num) : Computable (numbers p) := by
  obtain ⟨l⟩ := available
  exact Partrec.nat_iff.mpr (Nat.Partrec.Code.exists_code.mpr
    ⟨compile l p,funext (execution l p)⟩)

theorem output {f : Count → Count} (a : Makes .num f) :
    Computable (fun i => standard (f (standard.symm i))) :=
  (computable a.code).of_eq fun i => congrArg standard (a.ok (standard.symm i))

end ReasonProblem.Interpret.Recursive
