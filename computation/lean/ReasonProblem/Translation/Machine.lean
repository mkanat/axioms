import ReasonProblem.Logic.Execution
import Mathlib.Computability.PartrecCode

/-! Target of the translation only. Two ordinary partial recursive
programs suffice for calling a stored body and retaining an argument.
The compiler below takes their codes explicitly. -/
namespace ReasonProblem.Interpret.Recursive
open Current
abbrev Program := Nat.Partrec.Code
abbrev pair := Nat.pair
def index (p : Program) := Encodable.encode p

structure Library where
  call : Program
  save : Program
  invoke : ∀ c n, call.eval (pair (index c) n) = Nat.Partrec.Code.eval c n
  retain : ∀ c n, save.eval (pair (index c) n) = Part.some (index (c.curry n))

theorem available : Nonempty Library := by
  let f := fun i : ℕ => Denumerable.ofNat Program i.unpair.1
  let g := fun i : ℕ => i.unpair.2
  have hf : Primrec f := (Primrec.ofNat _).comp (Primrec.fst.comp Primrec.unpair)
  have hg : Primrec g := Primrec.snd.comp Primrec.unpair
  have use := Nat.Partrec.Code.eval_part.comp hf.to_comp hg.to_comp
  have store := (Primrec.encode.comp (Nat.Partrec.Code.primrec₂_curry.comp hf hg)).to_comp
  obtain ⟨c,hc⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp use)
  obtain ⟨s,hs⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp store)
  refine ⟨⟨c,s,fun p n => ?_,fun p n => ?_⟩⟩
  · rw [hc]
    simp [f,g,pair,index]
  rw [hs]
  change Part.some (index ((f _).curry (g _))) = _
  simp [f,g,pair,index]

theorem chain (f g : Program) (x y : ℕ) (e : f.eval x = Part.some y) :
    (g.comp f).eval x = g.eval y := by
  change (f.eval x).bind g.eval = _
  rw [e]
  exact Part.bind_some _ _

theorem both {f g : Program} {x a b : ℕ} (h : f.eval x = Part.some a)
    (k : g.eval x = Part.some b) : (f.pair g).eval x = Part.some (pair a b) := by
  change (Nat.pair <$> f.eval x <*> g.eval x) = _
  simp [h,k,pair,Seq.seq]

theorem fst (a b : ℕ) : Nat.Partrec.Code.left.eval (pair a b) = Part.some a := by
  change Part.some (Nat.unpair (pair a b)).1 = _
  rw [pair,Nat.unpair_pair]
theorem snd (a b : ℕ) : Nat.Partrec.Code.right.eval (pair a b) = Part.some b := by
  change Part.some (Nat.unpair (pair a b)).2 = _
  rw [pair,Nat.unpair_pair]

open Nat.Partrec.Code in
def select (a b : Program) : Program :=
  (.comp (.prec (.const (index a)) (.const (index b))) (.pair .zero (.comp .left .right)))

def useBranch (l : Library) (a b : Program) :=
  l.call.comp (.pair (select a b) (.pair .left (.comp .right .right)))

theorem first (l : Library) (p q : Program) (x v : ℕ) :
    (useBranch l p q).eval (pair x (pair 0 v)) = p.eval (pair x v) := by
  have a := (chain .right .left _ _ (snd x (pair 0 v))).trans (fst _ _)
  have b := (chain .right .right _ _ (snd x (pair 0 v))).trans (snd _ _)
  have c : (select p q).eval (pair x (pair 0 v)) = Part.some (index p) := by
    rw [select,chain _ _ _ _ (both (f := .zero) (a := 0) rfl a),pair,
      Nat.Partrec.Code.eval_prec_zero,Nat.Partrec.Code.eval_const]
  exact (chain _ _ _ _ (both c (both (fst _ _) b))).trans (l.invoke _ _)

theorem second (l : Library) (p q : Program) (x v : ℕ) :
    (useBranch l p q).eval (pair x (pair 1 v)) = q.eval (pair x v) := by
  have a := (chain .right .left _ _ (snd x (pair 1 v))).trans (fst _ _)
  have b := (chain .right .right _ _ (snd x (pair 1 v))).trans (snd _ _)
  have c : (select p q).eval (pair x (pair 1 v)) = Part.some (index q) := by
    rw [select,chain _ _ _ _ (both (f := .zero) (a := 0) rfl a),pair,
      Nat.Partrec.Code.eval_prec_succ,Nat.Partrec.Code.eval_prec_zero,
      Nat.Partrec.Code.eval_const,Part.bind_eq_bind,Part.bind_some,Nat.Partrec.Code.eval_const]
  exact (chain _ _ _ _ (both c (both (fst _ _) b))).trans (l.invoke _ _)

end ReasonProblem.Interpret.Recursive
