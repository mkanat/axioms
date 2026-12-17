import ReasonProblem.Diagrams.SourceTests

/-! The four numeral tests for a finite chain of codes and the formulas for
empty and successor codes. A row is a statement about every column, not a
chosen object. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Quantity CollectionOrderSyntax Selection
variable {O N V X Y D I : Type} {r : Law O} {E M : D → D → Prop} {F : Frame E M O I}

structure Numerals (r : Law O) where
  z : O
  s : O
  less : O
  pair : O
  at_z : ∀ i, r z i i i ↔ i = zero
  at_s : ∀ i j, r s i j j ↔ j = next i
  at_less : ∀ i j, r less i j j ↔ i <ₙ j
  at_pair : ∀ i j k, r pair i j k ↔ k = key i j

namespace Numerals
open Check
variable (a : Numerals r)

def initial (i : N) : Check r N V := ⟨.atom a.z i i i,fun n _ => n i = zero,
  fun n _ => a.at_z (n i)⟩

def following (i j : N) : Check r N V := ⟨.atom a.s i j j,fun n _ => n j = next (n i),
  fun n _ => a.at_s (n i) (n j)⟩

def prior (i j : N) : Check r N V := ⟨.atom a.less i j j,fun n _ => n i <ₙ n j,
  fun n _ => a.at_less (n i) (n j)⟩

def coded (i j k : N) : Check r N V := ⟨.atom a.pair i j k,fun n _ => n k = key (n i) (n j),
  fun n _ => a.at_pair (n i) (n j) (n k)⟩

def lookup (w : V) (i j : N) : Check r N V :=
  let q := exN (and (a.coded (some i) (some j) none) (bit w none))
  ⟨q.text,fun n v => v w (key (n i) (n j)),fun n v =>
    (q.reads n v).trans ⟨fun ⟨k,e,t⟩ => (show k = key (n i) (n j) from e) ▸
      (show v w k from t),fun t => ⟨key (n i) (n j),rfl,t⟩⟩⟩

def rowAt (w : V) (i : N) (s : V) : Check r N V :=
  allN (iff (a.lookup w (some i) none) (bit s none))

end Numerals

namespace Codes
open Check
variable (A : Codes F V)

def validAt (δ : V → Y) (s : Y) : Check F.source N Y :=
  ⟨reindex A.domain Empty.elim (place δ s),
    fun _ v => Eval F.source A.domain Empty.elim (place (fun i => v (δ i)) (v s)),
    fun n v => reindexed _ _ _ _ n v _ _ (fun i => i.elim) (by rintro (_|u) <;> rfl)⟩

def memberAt (δ : V → Y) (s t : Y) : Check F.source N Y :=
  ⟨reindex A.incidence Empty.elim (place (place δ t) s),
    fun _ v => Eval F.source A.incidence Empty.elim
      (place (place (fun i => v (δ i)) (v t)) (v s)),
    fun n v => reindexed _ _ _ _ n v _ _ (fun i => i.elim) (by rintro (_|(_|u)) <;> rfl)⟩

def sameAt (δ : V → Y) (s t : Y) : Check F.source N Y :=
  allP (iff (A.memberAt (raise δ) none (some s)) (A.memberAt (raise δ) none (some t)))

def zeroAt (δ : V → Y) (s : Y) : Check F.source N Y :=
  and (A.validAt δ s) (allP (no (A.memberAt (raise δ) none (some s))))

def nextAt (δ : V → Y) (s t : Y) : Check F.source N Y :=
  and (A.validAt δ s) (and (A.validAt δ t)
    (allP (imp (A.validAt (raise δ) none)
      (iff (A.memberAt (raise δ) none (some t))
        (or (A.memberAt (raise δ) none (some s)) (A.sameAt (raise δ) none (some s)))))))

variable (ops : Numerals F.source)

def baseRow (δ : V → Y) (w : Y) : Check F.source N Y :=
  exN (and (ops.initial none)
    (exP (and (ops.rowAt (some w) none none) (A.zeroAt (raise δ) none))))

def follows (δ : V → Y) (w : Y) (i j : N) : Check F.source N Y :=
  exP (exP (and (ops.rowAt (some (some w)) i (some none))
    (and (ops.rowAt (some (some w)) j none) (A.nextAt (raise (raise δ)) (some none) none))))

def rows (δ : V → Y) (w : Y) (n : N) : Check F.source N Y :=
  and (A.baseRow ops δ w) (allN (imp (ops.prior none (some n))
    (exN (and (ops.following (some none) none) (A.follows ops δ w (some none) none)))))

def query : Check F.source (Option Empty) (Option V) :=
  let δ := fun i : V => some (some i)
  exP (and (A.rows ops δ none none) (exP
    (and (ops.rowAt (some none) none none) (A.memberAt (raise δ) none (some (some none))))))

end Codes

end ReasonProblem.Diagrams.Coding
