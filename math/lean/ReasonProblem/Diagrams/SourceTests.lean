import ReasonProblem.Diagrams.CodeRows

/-! Building larger source formulas and checking their meanings under a change
of free slots. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {O N V X Y : Type}

def reindex : {N V X Y : Type} → Query O N V → (N → X) → (V → Y) → Query O X Y
  | _,_,_,_,.atom o i j k,f,_ => .atom o (f i) (f j) (f k)
  | _,_,_,_,.bit s i,f,g => .bit (g s) (f i)
  | _,_,_,_,.bot,_,_ => .bot
  | _,_,_,_,.and p q,f,g => .and (reindex p f g) (reindex q f g)
  | _,_,_,_,.or p q,f,g => .or (reindex p f g) (reindex q f g)
  | _,_,_,_,.imp p q,f,g => .imp (reindex p f g) (reindex q f g)
  | _,_,_,_,.exN p,f,g => .exN (reindex p (liftVar f) g)
  | _,_,_,_,.allN p,f,g => .allN (reindex p (liftVar f) g)
  | _,_,_,_,.exP p,f,g => .exP (reindex p f (liftVar g))
  | _,_,_,_,.allP p,f,g => .allP (reindex p f (liftVar g))

theorem reindexed (r : Law O) (p : Query O N V) (f : N → X) (g : V → Y)
    (s : X → Count) (t : Y → Bit) (u : N → Count) (v : V → Bit)
    (a : ∀ i, s (f i) = u i) (b : ∀ j, t (g j) = v j) :
    Eval r (reindex p f g) s t ↔ Eval r p u v := by
  induction p generalizing X Y with
  | atom o i j k =>
    change r o (s (f i)) (s (f j)) (s (f k)) ↔ r o (u i) (u j) (u k)
    rw [a,a,a]
  | bit c i =>
    change t (g c) (s (f i)) ↔ v c (u i)
    rw [a,b]
  | bot => exact Iff.rfl
  | and _ _ h k => exact and_congr (h _ _ _ _ _ _ a b) (k _ _ _ _ _ _ a b)
  | or _ _ h k => exact or_congr (h _ _ _ _ _ _ a b) (k _ _ _ _ _ _ a b)
  | imp _ _ h k => exact imp_congr (h _ _ _ _ _ _ a b) (k _ _ _ _ _ _ a b)
  | exN _ ih => exact exists_congr fun x => ih _ _ _ _ _ _ (lifted a x) b
  | allN _ ih => exact forall_congr' fun x => ih _ _ _ _ _ _ (lifted a x) b
  | exP _ ih => exact exists_congr fun y => ih _ _ _ _ _ _ a (lifted b y)
  | allP _ ih => exact forall_congr' fun y => ih _ _ _ _ _ _ a (lifted b y)

structure Check (r : Law O) (N V : Type) where
  text : Query O N V
  meaning : (N → Count) → (V → Bit) → Prop
  reads : ∀ n v, Eval r text n v ↔ meaning n v

namespace Check
variable {r : Law O}
def bit (s : V) (i : N) : Check r N V :=
  ⟨.bit s i,fun n v => v s (n i),fun _ _ => Iff.rfl⟩

def and (p q : Check r N V) : Check r N V :=
  ⟨.and p.text q.text,fun n v => p.meaning n v ∧ q.meaning n v,
    fun n v => and_congr (p.reads n v) (q.reads n v)⟩

def or (p q : Check r N V) : Check r N V :=
  ⟨.or p.text q.text,fun n v => p.meaning n v ∨ q.meaning n v,
    fun n v => or_congr (p.reads n v) (q.reads n v)⟩

def imp (p q : Check r N V) : Check r N V :=
  ⟨.imp p.text q.text,fun n v => p.meaning n v → q.meaning n v,
    fun n v => imp_congr (p.reads n v) (q.reads n v)⟩

def no (p : Check r N V) : Check r N V :=
  ⟨.imp p.text .bot,fun n v => ¬p.meaning n v,
    fun n v => not_congr (p.reads n v)⟩

def iff (p q : Check r N V) : Check r N V :=
  ⟨(and (imp p q) (imp q p)).text,fun n v => p.meaning n v ↔ q.meaning n v,
    fun n v => ((and (imp p q) (imp q p)).reads n v).trans
      ⟨fun h => ⟨h.1,h.2⟩,fun h => ⟨h.mp,h.mpr⟩⟩⟩

def allN (p : Check r (Option N) V) : Check r N V :=
  ⟨.allN p.text,fun n v => ∀ x, p.meaning (place n x) v,
    fun _ _ => forall_congr' fun _ => p.reads _ _⟩

def exN (p : Check r (Option N) V) : Check r N V :=
  ⟨.exN p.text,fun n v => ∃ x, p.meaning (place n x) v,
    fun _ _ => exists_congr fun _ => p.reads _ _⟩

def allP (p : Check r N (Option V)) : Check r N V :=
  ⟨.allP p.text,fun n v => ∀ x, p.meaning n (place v x),
    fun _ _ => forall_congr' fun _ => p.reads _ _⟩

def exP (p : Check r N (Option V)) : Check r N V :=
  ⟨.exP p.text,fun n v => ∃ x, p.meaning n (place v x),
    fun _ _ => exists_congr fun _ => p.reads _ _⟩

end Check

end ReasonProblem.Diagrams.Coding
