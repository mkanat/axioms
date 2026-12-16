import ReasonProblem.Questions.Transfer

/-! The whole arithmetic language and both of its proof systems
embed in the language of questions. No claim about the result type of
an extracted witness is needed. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {V W X : Type} {s t : Kind}

def includeClaim (W : Type) : {V : Type} → {s : Kind} → Claim Closed V s → Form V W
  | _,_,.empty => .empty
  | _,_,.eq x y => .eq x y
  | _,_,.test i _ => Empty.elim i
  | _,_,.both p q => .both (includeClaim W p) (includeClaim W q)
  | _,_,.either p q => .either (includeClaim W p) (includeClaim W q)
  | _,_,.give p q => .give (includeClaim W p) (includeClaim W q)
  | _,_,.all p => .all (includeClaim W p)
  | _,_,.witness p => .witness (includeClaim W p)

namespace Mode
variable (m : Mode)

theorem included {D : Type} [View m D] (q : Claim Closed V s) (r : V → Count) (d : W → D) :
    m.holds (includeClaim W q) r d ↔ m.interprets q r := by
  induction q with
  | empty | eq => cases m <;> exact Iff.rfl
  | test j => exact Empty.elim j
  | both _ _ u v =>
    have h := m.congr (and_congr (u r) (v r))
    cases m <;> exact h
  | either _ _ u v =>
    have h := m.congr (or_congr (u r) (v r))
    cases m <;> exact h
  | give _ _ u v =>
    have h := imp_congr (u r) (v r)
    cases m <;> exact h
  | all _ u =>
    have h := forall_congr' fun i => u (bind r i)
    cases m <;> exact h
  | witness _ u =>
    have h := m.congr (exists_congr fun i => u (bind r i))
    cases m <;> exact h

end Mode

theorem standard (W : Type) (a : Claim Closed V s) : (includeClaim W a).numerical := by
  induction a with
  | empty | eq => exact trivial
  | test i => exact Empty.elim i
  | both _ _ h g | either _ _ h g | give _ _ h g => exact ⟨h,g⟩
  | all _ h | witness _ h => exact h

variable (W : Type)

theorem mapped (a : Claim Closed V s) (σ : V → Expr X) :
    includeClaim W (a.sub σ) = (includeClaim W a).sub σ id := by
  induction a generalizing X with
  | empty | eq => rfl
  | test i => exact Empty.elim i
  | both _ _ h g => exact congrArg₂ Form.both (h _) (g _)
  | either _ _ h g => exact congrArg₂ Form.either (h _) (g _)
  | give _ _ h g => exact congrArg₂ Form.give (h _) (g _)
  | all _ h => exact congrArg Form.all (h _)
  | witness _ h => exact congrArg Form.witness (h _)

theorem later (a : Claim Closed V s) :
    includeClaim W a.weaken = (includeClaim W a).weaken := mapped _ _ _
theorem inserted (a : Claim Closed (Option V) s) (x : Expr V) :
    includeClaim W (a.put x) = (includeClaim W a).put x := mapped _ _ _
theorem advanced (a : Claim Closed (Option V) s) :
    includeClaim W a.following = (includeClaim W a).following := mapped _ _ _

def fromBook (m : Mode) : {V : Type} → {s t : Kind} → {h : Claim Closed V s} →
    {a : Claim Closed V t} → Book h a → Proof m (includeClaim W h) (includeClaim W a)
  | _,_,_,_,_,.given => .given
  | _,_,_,_,_,.thenShow a b => .pass (fromBook m a) (fromBook m b)
  | _,_,_,_,_,.impossible a => .impossible (fromBook m a)
  | _,_,_,_,_,.pair a b => .pair (fromBook m a) (fromBook m b)
  | _,_,_,_,_,.left a => .left (fromBook m a)
  | _,_,_,_,_,.right a => .right (fromBook m a)
  | _,_,_,_,_,.first a => .first (fromBook m a)
  | _,_,_,_,_,.second a => .second (fromBook m a)
  | _,_,_,_,_,.casesOnEither a b c => .divide (fromBook m a) (fromBook m b) (fromBook m c)
  | _,_,_,_,_,.assumeThat a => .assumeThat (fromBook m a)
  | _,_,_,_,_,.applyTo a b => .applyTo (fromBook m a) (fromBook m b)
  | _,_,_,h,_,.generalize a => .generalize (later W h ▸ fromBook m a)
  | _,_,_,_,_,.specialize x a => by
    rw [inserted]
    exact .specialize x (fromBook m a)
  | _,_,_,_,_,.exhibit x a => by
    have e := fromBook m a
    rw [inserted] at e
    exact .exhibit x e
  | _,_,_,h,c,.openWitness a b => by
    have e := fromBook m b
    change Proof m (.both (includeClaim W h.weaken) _) (includeClaim W c.weaken) at e
    rw [later,later] at e
    exact .openWitness (fromBook m a) e
  | _,_,_,_,_,.same x => .same x
  | _,_,_,_,_,.replace p e a => by
    have u := fromBook m a
    rw [inserted] at u
    rw [inserted]
    exact .replace (includeClaim W p) (fromBook m e) u
  | _,_,_,_,_,.compute e => .compute e
  | _,_,_,_,_,.apart a => .apart (fromBook m a)
  | _,_,_,_,_,.cancel a => .cancel (fromBook m a)
  | _,_,_,h,_,.induct a b => by
    have e := fromBook m a
    have u := fromBook m b
    change Proof m (.both (includeClaim W h.weaken) _) _ at u
    rw [later,advanced] at u
    rw [inserted] at e
    exact .induct e u

def fromPA : {V : Type} → {s : Kind} → {a : Claim Closed V s} →
    ClassicalProof.PA a → Proof .translated .yes (includeClaim W a)
  | _,_,_,.initial e => fromBook W .translated (e.derive (h := .yes))
  | _,_,_,.remove _ => .assumeThat (.remove rfl (.right .given))
  | _,_,_,.apply a b => .applyTo (fromPA a) (fromPA b)
  | _,_,_,.close a => .generalize (fromPA a)

end ReasonProblem.Questions
