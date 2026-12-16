import ReasonProblem.Proofs.Complete
import ReasonProblem.Coding.Truth

/-! From an arbitrary formula with one free place to an actual search
for proofs of its individual denials. Write compound codes by their
parts, without inlining a constant as a giant row of step instructions. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Instructions ClassicalProof Thirds

namespace Build
variable {V : Type} {s : Kind}

def emitTerm (a : Scope V) : (x : Expr V) → Makes s (fun _ => term a x)
  | .var i => mark Mark.ref (fixed (a.slot i))
  | .base => mark Mark.base (fixed zero)
  | .step x => mark Mark.step (emitTerm a x)
  | .add x y => mark Mark.equal (couple (emitTerm a x) (emitTerm a y))
  | .mul x y => mark Mark.both (couple (emitTerm a x) (emitTerm a y))

def emit : {V : Type} → (a : Scope V) → {t : Kind} →
    (p : Claim Closed V t) → Makes s (fun _ => claim a p)
  | _,_,_,.empty => mark Mark.base (fixed zero)
  | _,a,_,.eq x y => mark Mark.equal (couple (emitTerm a x) (emitTerm a y))
  | _,_,_,.test i _ => Empty.elim i
  | _,a,_,.both p q => mark Mark.both (couple (emit a p) (emit a q))
  | _,a,_,.either p q => mark Mark.either (couple (emit a p) (emit a q))
  | _,a,_,.give p q => mark Mark.give (couple (emit a p) (emit a q))
  | _,a,_,.all p => mark Mark.all (emit a.more p)
  | _,a,_,.witness p => mark Mark.witness (emit a.more p)

def proved {x : Value s → Count} (a : Makes s x) :
    Makes s (fun u => line .proved zero (x u)) :=
  mark SortOf.proved.mark (couple (fixed zero) a)

end Build

theorem numeral_code : ∀ n, numeral n = term empty (Describe.numeral n) :=
  Attach.every (fun n => numeral n = term empty (Describe.numeral n)) rfl
    fun _ e => congrArg step e

variable {s : Kind} (p : Unary s)
def sentence (i : Count) := Claim.put p (Describe.numeral i)

def spelled (i : Count) := replace (claim empty.more p) (numeral i)
theorem spelled_ok (i : Count) : spelled p i = claim empty (sentence p i) := by
  unfold spelled
  rw [numeral_code,instanceAt]
  rfl

def computeSentence : Makes .num (spelled p) :=
  Build.instanceCode (Build.emit empty.more p) (Build.literal (use .num))

def check (i k : Count) :=
  member (line .proved zero (deny (spelled p i))) (Table.book.table k)

def test : CheckedAt .num (check p) :=
  let e := (computeSentence p).extend .num
  let z := Build.mark Mark.base (value Simulate.Test zero)
  let goal := Build.proved (Build.mark Mark.give (couple e z))
  inspect goal (Table.book.build.after (last .num .num))

def denials : Search := ⟨check p,test p⟩

theorem exactly (i : Count) :
    (denials p).Appears i ↔ Nonempty (PA (Claim.deny (sentence p i))) := by
  dsimp only [Search.Appears,denials,check]
  have e := proof_iff empty (Claim.deny (sentence p i))
  unfold Derivation.Rules.Derived at e
  apply Iff.trans _ e
  apply exists_congr
  intro k
  rw [spelled_ok]
  exact Iff.rfl

end ReasonProblem.Numbering
