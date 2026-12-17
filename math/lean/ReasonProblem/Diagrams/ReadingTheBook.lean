import ReasonProblem.Diagrams.ReadingExpressionsAtSlots

/-! Express closure under any fixed book of rules by a first-order membership
formula. The only quantifiers added for the rules themselves range over the
pool. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

variable {U : Universe} {V N : Type}

def hit (L : Places V) (a : Formula (Option V)) : Formula V :=
  .ex (.and a (.member none (some L.marks)))

def obey (q : Graph) : {V N : Type} → Places V → (N → V) → Rules N → Formula V
  | _,_,L,f,.mark p => hit L (pattern L q f p)
  | _,_,L,f,.given p r => .imp (hit L (pattern L q f p)) (obey q L f r)
  | _,_,L,f,.both r t => .and (obey q L f r) (obey q L f t)
  | _,_,L,f,.every r =>
    .all (.imp (.member none (some L.pool)) (obey q L.more (liftVar f) r))

variable {K : Reading U} {ρ : Sign → Obj U} {L : Places V} {s : V → Obj U} {q : Graph}
  {f : N → V} {v : N → K.Token}

theorem hitAt (h : Matches L s K ρ) {x : K.Token} {a : Formula (Option V)}
    (k : Produces a s x.val) : Holds Equal Mem (hit L a) s ↔ K.marked x := by
  constructor
  · rintro ⟨u,t,m⟩
    exact Mem.change m ((k u).mp t) (h.marks ▸ Equal.refl _)
  intro m
  exact ⟨x.val,(k _).mpr (.refl _),Mem.right m (h.marks ▸ Equal.refl _)⟩

theorem bindings (k : ∀ i, s (f i) = (v i).val) (x : K.Token) :
    ∀ i, place s x.val (liftVar f i) = (place v x i).val := by
  rintro (_|i)
  · exact rfl
  exact k i

theorem obeyAt (h : Matches L s K ρ) (g : K.graph q ρ)
    (k : ∀ i, s (f i) = (v i).val) (r : Rules N) :
    Holds Equal Mem (obey q L f r) s ↔ r.test K.alphabet K.marked v := by
  induction r generalizing V with
  | mark p => exact hitAt h (patternAt h g k p)
  | given p r ih => exact imp_congr (hitAt h (patternAt h g k p)) (ih h k)
  | both _ _ l r => exact and_congr (l h k) (r h k)
  | every b ih =>
    constructor
    · intro t x
      have u : x.val ∈ᵛ s L.pool := x.property.right (h.pool ▸ Equal.refl _)
      exact (ih (h.more _) (bindings k x)).mp (t x.val u)
    intro t x u
    have m : x ∈ᵛ s L.pool := u
    rw [h.pool] at m
    exact (ih (h.more x) (bindings k ⟨x,m⟩)).mpr (t _)

def evidence (L : Places V) (q : Graph) (b : Book) (t : Sign) :=
  Formula.and (obey q L Empty.elim b) (Formula.imp (hit L (literal L q t)) .bot)

theorem evidenceAt (h : Matches L s K ρ) (g : K.graph q ρ) (b : Book) (t : Sign) :
    Holds Equal Mem (evidence L q b t) s ↔ K.omits b t :=
  and_congr (obeyAt h g (v := Empty.elim) (fun i => i.elim) b)
    (not_congr (hitAt h (literalAt h g t)))

end Approximation

end ReasonProblem.Diagrams.Reflection
