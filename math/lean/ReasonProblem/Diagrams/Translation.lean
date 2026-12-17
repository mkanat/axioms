import ReasonProblem.Diagrams.Diagonal

/-! The source syntax has two sorts. A number variable takes a Collection
numeral. A predicate variable gives an answer at each numeral. A fixed
numerical vocabulary can be supplied by ternary relations. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Bit := Count → Prop
abbrev Law (O : Type) := O → Count → Count → Count → Prop

def liftVar {V W : Type} (f : V → W) : Option V → Option W := place (fun i => some (f i)) none

def rename {W : Type} : {V : Type} → Formula V → (V → W) → Formula W
  | _,.equal i j,f => .equal (f i) (f j)
  | _,.member i j,f => .member (f i) (f j)
  | _,.bot,_ => .bot
  | _,.and p q,f => .and (rename p f) (rename q f)
  | _,.or p q,f => .or (rename p f) (rename q f)
  | _,.imp p q,f => .imp (rename p f) (rename q f)
  | _,.ex p,f => .ex (rename p (liftVar f))
  | _,.all p,f => .all (rename p (liftVar f))

variable {D O I N V W : Type}

theorem lifted {f : V → W} {ρ : W → D} {σ : V → D}
    (k : ∀ i, ρ (f i) = σ i) (z : D) :
    ∀ i, place ρ z (liftVar f i) = place σ z i := by
  rintro (_|i)
  · rfl
  exact k i

theorem renamed (E M : D → D → Prop) (p : Formula V) (f : V → W) (ρ : W → D)
    (σ : V → D) (k : ∀ i, ρ (f i) = σ i) :
    Holds E M (rename p f) ρ ↔ Holds E M p σ := by
  induction p generalizing W with
  | equal i j =>
    change E (ρ (f i)) (ρ (f j)) ↔ E (σ i) (σ j)
    rw [k,k]
  | member i j =>
    change M (ρ (f i)) (ρ (f j)) ↔ M (σ i) (σ j)
    rw [k,k]
  | bot => exact Iff.rfl
  | and _ _ h g => exact and_congr (h _ _ _ k) (g _ _ _ k)
  | or _ _ h g => exact or_congr (h _ _ _ k) (g _ _ _ k)
  | imp _ _ h g => exact imp_congr (h _ _ _ k) (g _ _ _ k)
  | all _ h => exact forall_congr' fun x => h _ _ _ (lifted k x)
  | ex _ h => exact exists_congr fun x => h _ _ _ (lifted k x)

inductive Query (O : Type) : Type → Type → Type 1 where
  | atom {N V : Type} (o : O) (i j k : N) : Query O N V
  | bit {N V : Type} (s : V) (i : N) : Query O N V
  | bot {N V : Type} : Query O N V
  | and {N V : Type} (p q : Query O N V) : Query O N V
  | or {N V : Type} (p q : Query O N V) : Query O N V
  | imp {N V : Type} (p q : Query O N V) : Query O N V
  | exN {N V : Type} (p : Query O (Option N) V) : Query O N V
  | allN {N V : Type} (p : Query O (Option N) V) : Query O N V
  | exP {N V : Type} (p : Query O N (Option V)) : Query O N V
  | allP {N V : Type} (p : Query O N (Option V)) : Query O N V

def Eval (r : Law O) : {N V : Type} → Query O N V → (N → Count) → (V → Bit) → Prop
  | _,_,.atom o i j k,n,_ => r o (n i) (n j) (n k)
  | _,_,.bit s i,n,v => v s (n i)
  | _,_,.bot,_,_ => False
  | _,_,.and p q,n,v => Eval r p n v ∧ Eval r q n v
  | _,_,.or p q,n,v => Eval r p n v ∨ Eval r q n v
  | _,_,.imp p q,n,v => Eval r p n v → Eval r q n v
  | _,_,.exN p,n,v => ∃ x, Eval r p (place n x) v
  | _,_,.allN p,n,v => ∀ x, Eval r p (place n x) v
  | _,_,.exP p,n,v => ∃ y, Eval r p n (place v y)
  | _,_,.allP p,n,v => ∀ y, Eval r p n (place v y)

abbrev Triple (I : Type) := Option (Option (Option I))

def put3 {T : Type} (c : I → T) (x y z : T) := place (place (place c z) y) x

structure Language (I O : Type) where
  naturals : I
  predicates : I
  text : O → Formula (Triple I)

def raise {N W : Type} (f : N → W) := fun i => some (f i)

def translate (s : Language I O) : {N V W : Type} → Query O N V →
    (I → W) → (N → W) → (V → W) → Formula W
  | _,_,_,.atom o i j k,c,n,_ => rename (s.text o) (put3 c (n i) (n j) (n k))
  | _,_,_,.bit t i,_,n,v => .member (n i) (v t)
  | _,_,_,.bot,_,_,_ => .bot
  | _,_,_,.and p q,c,n,v => .and (translate s p c n v) (translate s q c n v)
  | _,_,_,.or p q,c,n,v => .or (translate s p c n v) (translate s q c n v)
  | _,_,_,.imp p q,c,n,v => .imp (translate s p c n v) (translate s q c n v)
  | _,_,_,.exN p,c,n,v => .ex (.and (.member none (some (c s.naturals)))
      (translate s p (raise c) (liftVar n) (raise v)))
  | _,_,_,.allN p,c,n,v => .all (.imp (.member none (some (c s.naturals)))
      (translate s p (raise c) (liftVar n) (raise v)))
  | _,_,_,.exP p,c,n,v => .ex (.and (.member none (some (c s.predicates)))
      (translate s p (raise c) (raise n) (liftVar v)))
  | _,_,_,.allP p,c,n,v => .all (.imp (.member none (some (c s.predicates)))
      (translate s p (raise c) (raise n) (liftVar v)))

end ReasonProblem.Diagrams.Coding
