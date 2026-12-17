import ReasonProblem.Diagrams.Inclusion

/-! Old parts, finite unions, singletons and the rule with a given argument.
These are properties of the structural tests alone. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Extended.Seq
variable {x y z a b c u : Value}

theorem combine_iff : Inside x (combine a b) ↔ Inside x a ∨ Inside x b := by
  constructor
  · rintro (⟨p,q⟩|⟨v,k,s,t⟩|⟨g,k,s⟩)
    · exact ((in_merge _ _ _).mp q).imp (fun m => .inl ⟨p,m⟩) (fun m => .inl ⟨p,m⟩)
    · exact (point_combine.mp k).imp
        (fun m => .inr (.inl ⟨v,m,s,t⟩)) (fun m => .inr (.inl ⟨v,m,s,t⟩))
    exact (arg_combine.mp k).imp (fun m => arg_inside m s) (fun m => arg_inside m s)
  rintro ((⟨p,q⟩|⟨v,k,s,t⟩|⟨g,k,s⟩)|h)
  · exact .inl ⟨p,(in_merge _ _ _).mpr (.inl q)⟩
  · exact .inr (.inl ⟨v,point_combine.mpr (.inl k),s,t⟩)
  · exact arg_inside (arg_combine.mpr (.inl k)) s
  rcases h with ⟨p,q⟩|⟨v,k,s,t⟩|⟨g,k,s⟩
  · exact .inl ⟨p,(in_merge _ _ _).mpr (.inr q)⟩
  · exact .inr (.inl ⟨v,point_combine.mpr (.inr k),s,t⟩)
  exact arg_inside (arg_combine.mpr (.inr k)) s

theorem combine_sub (p : Sub a c) (q : Sub b c) : Sub (combine a b) c := by
  apply close
  refine ⟨fun _ h => (combine_iff.mp (direct_inside h)).elim p.push q.push,
    fun _ h => (arg_combine.mp h).elim p.rule q.rule⟩

theorem no_empty (x : Value) : ¬Inside x (old empty) :=
  fun m => empty_set _ (in_old.mp m).2

theorem empty_sub (x : Value) : Sub (old empty) x :=
  plain_sub id fun y p => (empty_set y p).elim

theorem power_iff (h : a.large) : Inside x (power a h) ↔ Sub x a := by
  refine ⟨?_,arg_inside ((arg_power h).mpr rfl)⟩
  rintro (⟨_,p⟩|⟨_,p,_⟩|⟨g,p,e⟩)
  · exact (empty_set _ p).elim
  · exact p.elim
  exact (arg_power h).mp p ▸ e

theorem power_sub (h : a.large) (p : Arg b c) (k : Sub a b) :
    Sub (power a h) c := by
  apply close
  constructor
  · rintro _ (⟨_,q⟩|q)
    · exact (empty_set _ q).elim
    exact q.elim
  intro g m
  exact ⟨_,p,((arg_power h).mp m).symm ▸ k⟩

theorem entry_iff (h : a.fresh) : Inside x (entry a h) ↔ Eqv x a := by
  refine ⟨?_,fun e => .inr (.inl ⟨_,(point_entry h).mpr rfl,e⟩)⟩
  rintro (⟨_,p⟩|⟨v,p,e⟩|⟨_,p,_⟩)
  · exact (empty_set _ p).elim
  · exact (point_entry h).mp p ▸ (show Eqv x v from e)
  exact p.elim

theorem once (a : Value) : ∃ b, (∀ x, Inside x b ↔ Eqv x a) ∧
    (∀ c, Inside a c → Sub b c) ∧ ¬b.large := by
  rcases fresh_split a with h|h
  · refine ⟨entry a h,fun _ => entry_iff h,?_,id⟩
    intro c m
    apply close
    refine ⟨?_,fun _ p => p.elim⟩
    rintro u (⟨_,p⟩|p)
    · exact (empty_set _ p).elim
    exact ((point_entry h).mp p).symm ▸ m
  let b := pair a.body a.body
  have truth : ∀ x, Inside x (old b) ↔ Eqv x a := by
    intro x
    constructor
    · intro m
      obtain ⟨k,p⟩ := in_old.mp m
      have t := (pairing _ _ _).mp p
      exact (from_body k).trans ((eqv_old.mpr (t.elim id id)).trans (from_body h).symm)
    intro e
    exact e.symm.left (in_old.mpr ⟨h,(pairing _ _ _).mpr (.inl (.refl _))⟩)
  refine ⟨old b,truth,?_,?_⟩
  · intro c m
    apply close
    exact ⟨fun x p => ((truth x).mp (direct_inside p)).symm.left m,fun _ p => p.elim⟩
  intro un
  have mem : a.body ∈ᵈ b := (pairing _ _ _).mpr (.inl (.refl _))
  obtain ⟨i,k,r⟩ := mem
  apply un
  refine ⟨next i,fun x m => ⟨i,Quantity.before _,k,?_⟩⟩
  exact (((pairing _ _ _).mp m).elim id id).trans r

def Lists (l : List Value) (a : Value) := ∀ x, Inside x a ↔ Covers Eqv l x

theorem span (l : List Value) : ∃ a, Lists l a ∧
    (∀ c, (∀ x, Has x l → Inside x c) → Sub a c) ∧ ¬a.large := by
  induction l with
  | nil =>
    exact ⟨old empty,fun x => ⟨fun m => (no_empty x m).elim,fun ⟨_,e,_⟩ => e.elim⟩,
      fun c _ => empty_sub c,fun h => h ⟨zero,fun _ e => (empty_set _ e).elim⟩⟩
  | cons u l ih =>
    obtain ⟨a,h,p,k⟩ := ih
    obtain ⟨b,j,q,n⟩ := once u
    refine ⟨combine b a,fun x => combine_iff.trans ((or_congr (j x) (h x)).trans start.symm),
      fun c m => combine_sub (q c (m _ (.inl rfl))) (p c (fun x e => m x (.inr e))),
      fun e => e.elim n k⟩

theorem Lists.at {l : List Value} (h : Lists l a) (p : Has x l) : Inside x a :=
  (h x).mpr ⟨x,p,.refl _⟩

end ReasonProblem.Diagrams.Extended
