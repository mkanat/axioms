import ReasonProblem.Diagrams.Powers

/-! Pairing, Union, Infinity and Foundation use the same membership relation as
Power Set. Set induction includes every description of an old value. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {a b x y z : Value}

def Pairs (a b c : Value) := ∀ x, Inside x c ↔ Eqv x a ∨ Eqv x b

theorem pairing (a b : Value) : ∃ c, Pairs a b c := by
  obtain ⟨u,p,_⟩ := once a
  obtain ⟨v,q,_⟩ := once b
  exact ⟨combine u v, fun _ => combine_iff.trans (or_congr (p _) (q _))⟩

theorem old_pair (a b : Name) : Pairs (old a) (old b) (old (pair a b)) := by
  intro x
  constructor
  · intro m
    obtain ⟨h,t⟩ := in_old.mp m
    exact ((Diagrams.pairing _ _ _).mp t).imp
      (fun e => (from_body h).trans (eqv_old.mpr e))
      (fun e => (from_body h).trans (eqv_old.mpr e))
  exact fun h => h.elim (fun e => e.symm.left (old_inside.mpr (mem_left _ _)))
    (fun e => e.symm.left (old_inside.mpr (mem_right _ _)))

def Unites (a b : Value) := ∀ x, Inside x b ↔ ∃ y, Inside y a ∧ Inside x y

theorem unite (a : Value) : ∃ b, Unites a b := by
  apply build (fun x => ∃ b, Unites x b) _ _ _ _ a
  · intro d
    refine ⟨old (union d),fun x => ?_⟩
    constructor
    · intro m
      obtain ⟨q,t⟩ := in_old.mp m
      obtain ⟨y,k,h⟩ := (in_union _ _).mp t
      exact ⟨old y,old_inside.mpr k,in_old.mpr ⟨q,h⟩⟩
    rintro ⟨y,k,h⟩
    obtain ⟨s,p⟩ := in_old.mp k
    obtain ⟨q,t⟩ := in_old.mp ((from_body s).1.push h)
    exact in_old.mpr ⟨q,(in_union _ _).mpr ⟨y.body,p,t⟩⟩
  · intro u h _
    exact ⟨u,fun x => ⟨fun m => ⟨u,(entry_iff h).mpr (.refl _),m⟩,
      fun ⟨_,p,k⟩ => ((entry_iff h).mp p).1.push k⟩⟩
  · intro u h _
    exact ⟨u,fun x => ⟨fun m => ⟨u,(power_iff h).mpr (.refl _),m⟩,
      fun ⟨_,p,k⟩ => ((power_iff h).mp p).push k⟩⟩
  rintro a b ⟨u,p⟩ ⟨v,q⟩
  refine ⟨combine u v,fun x => (combine_iff.trans (or_congr (p x) (q x))).trans ?_⟩
  constructor
  · rintro (⟨y,m,h⟩|⟨y,m,h⟩)
    · exact ⟨y,combine_iff.mpr (.inl m),h⟩
    exact ⟨y,combine_iff.mpr (.inr m),h⟩
  rintro ⟨y,m,h⟩
  exact (combine_iff.mp m).imp (fun p => ⟨_,p,h⟩) (fun p => ⟨_,p,h⟩)

def Success (x y : Value) := ∀ z, Inside z y ↔ Inside z x ∨ Eqv z x
def InductiveSet (a : Value) := Inside (old empty) a ∧
  ∀ x, Inside x a → ∃ y, Inside y a ∧ Success x y

theorem old_success {u v : Name} (h : Successor u v) : Success (old u) (old v) := by
  intro z
  constructor
  · intro m
    obtain ⟨p,q⟩ := in_old.mp m
    exact ((h _).mp q).imp (fun t => in_old.mpr ⟨p,t⟩)
      (fun t => (from_body p).trans (eqv_old.mpr t))
  rintro (k|k)
  · obtain ⟨p,q⟩ := in_old.mp k
    exact in_old.mpr ⟨p,(h _).mpr (.inl q)⟩
  exact k.symm.left (old_inside.mpr ((h _).mpr (.inr (.refl _))))

theorem infinity : InductiveSet (old omega) := by
  refine ⟨old_inside.mpr Diagrams.infinity.1,fun x m => ?_⟩
  obtain ⟨p,q⟩ := in_old.mp m
  obtain ⟨y,k,s⟩ := Diagrams.infinity.2 _ q
  have e := from_body p
  exact ⟨old y,old_inside.mpr k,fun z => (old_success s z).trans
    (or_congr (inside_congr (.refl _) e.symm) ⟨fun t => t.trans e.symm,fun t => t.trans e⟩)⟩

theorem induction (P : Value → Prop)
    (step : ∀ x, (∀ z, Inside z x → P z) → P x) (a : Value) : P a := by
  have small : ∀ d, ∀ x, Eqv x (old d) → P x := by
    apply Diagrams.induction (fun d => ∀ x, Eqv x (old d) → P x)
    intro d ih x e
    apply step
    intro z h
    obtain ⟨p,k⟩ := in_old.mp (e.1.push h)
    exact ih _ k z (from_body p)
  refine below (fun y => ∀ x, Sub x y → P x) ?_ a a (.refl _)
  intro y items args x t
  apply step
  intro z m
  rcases t.push m with ⟨q,_⟩|⟨u,p,h,_⟩|⟨u,p,h⟩
  · exact small _ z (from_body q)
  · exact items _ p _ h
  exact args _ p _ h

theorem foundation (em : Cases) (m : ∃ x, Inside x a) :
    ∃ x, Inside x a ∧ ∀ z, Inside z x → ¬Inside z a := by
  apply (em _).resolve_right
  intro no
  obtain ⟨x,k⟩ := m
  exact induction (fun b => ¬Inside b a) (fun u ih p => no ⟨u,p,ih⟩) x k

theorem no_self (x : Value) : ¬Inside x x :=
  induction (fun u => ¬Inside u u) (fun u ih p => ih u p p) x

end ReasonProblem.Diagrams.Extended
