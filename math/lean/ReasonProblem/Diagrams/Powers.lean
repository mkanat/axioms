import ReasonProblem.Diagrams.Avoidance

/-! The comparison test is exact on the entire domain, with no height bound on
the quantified member. Both finite and infinite power sets have descriptions.
-/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Extended.Seq

def Subset (a b : Value) := ∀ z, Inside z a → Inside z b
def PowerSet (a p : Value) := ∀ x, Inside x p ↔ Subset x a
variable {a b x y : Value}

theorem complete (em : Cases) (h : Subset a b) : Sub a b := by
  refine below (fun a => ∀ b, Subset a b → Sub a b) ?_ a b h
  intro a _ smaller b sub
  apply close
  refine ⟨fun _ m => sub _ (direct_inside m),?_⟩
  intro g p
  rcases em (∃ v, Arg v b ∧ Sub g v) with done|none
  · exact done
  have outside : ∀ v, Arg v b → ∃ u, Inside u g ∧ ¬Inside u v := by
    intro v k
    apply witness em
    intro no
    apply none
    refine ⟨v,k,smaller _ p v ?_⟩
    intro u m
    exact (em _).resolve_right fun e => no u ⟨m,e⟩
  obtain ⟨l,t,j⟩ := finite_witnesses (fun v u => Inside u g ∧ ¬Inside u v) b.arguments outside
  have hold : HoldsAll l g := fun x e => by
    obtain ⟨v,_,m,_⟩ := j x e
    exact m
  obtain ⟨u,k,m,q,r⟩ := avoid em (arg_data p).1 hold b
  rcases sub u (arg_inside p k) with e|⟨v,f,w⟩|⟨v,f,w⟩
  · exact (q e).elim
  · exact (r ⟨_,f,w⟩).elim
  obtain ⟨z,d,_,no⟩ := t v f
  exact (no (w.push (m _ d))).elim

theorem sub_iff (em : Cases) : Sub a b ↔ Subset a b :=
  ⟨fun e _ m => e.push m,complete em⟩

theorem ext (em : Cases) : Eqv a b ↔ ∀ x, Inside x a ↔ Inside x b :=
  ⟨fun e _ => inside_congr (.refl _) e,
    fun h => ⟨complete em (fun x => (h x).mp),complete em (fun x => (h x).mpr)⟩⟩

theorem only_old (em : Cases) (p : ¬a.fresh) (s : Subset x a) : ¬x.fresh :=
  fun g => p ((complete em s).new g)

def RespectsValue (R : Value → Prop) := ∀ ⦃x y⦄, Eqv x y → R x → R y

theorem masks (em : Cases) (l : List Value) :
    ∃ t : List Value, (∀ v, Has v t → ∀ x, Inside x v → Covers Eqv l x) ∧
    ∀ R : Value → Prop, RespectsValue R →
      ∃ v, Has v t ∧ ∀ x, Inside x v ↔ Covers Eqv l x ∧ R x := by
  induction l with
  | nil =>
    refine ⟨[old empty],?_,fun _ _ => ⟨old empty,.inl rfl,fun x => ?_⟩⟩
    · intro v p x m
      exact (no_empty _ (single.mp p ▸ m)).elim
    exact ⟨fun m => (no_empty x m).elim,fun ⟨⟨_,p,_⟩,_⟩ => p.elim⟩
  | cons u l ih =>
    obtain ⟨s,h,f⟩ := ih
    obtain ⟨b,q,_,_⟩ := once u
    refine ⟨append s (map (combine b) s),?_,?_⟩
    · intro v p x m
      apply start.mpr
      rcases (join _ _ _).mp p with k|k
      · exact .inr (h v k _ m)
      obtain ⟨w,j,rfl⟩ := (mapped _ _ _).mp k
      exact (combine_iff.mp m).imp (q _).mp (h w j _)
    intro R stable
    obtain ⟨v,j,t⟩ := f R stable
    rcases em (R u) with yes|no
    · refine ⟨combine b v,(join _ _ _).mpr (.inr ((mapped _ _ _).mpr ⟨v,j,rfl⟩)),fun x => ?_⟩
      apply (combine_iff.trans (or_congr (q x) (t x))).trans
      constructor
      · rintro (e|⟨g,k⟩)
        · exact ⟨start.mpr (.inl e),stable e.symm yes⟩
        exact ⟨start.mpr (.inr g),k⟩
      exact fun ⟨g,k⟩ => (start.mp g).imp id (fun r => ⟨r,k⟩)
    refine ⟨v,(join _ _ _).mpr (.inl j),fun x => (t x).trans ?_⟩
    exact ⟨fun ⟨g,k⟩ => ⟨start.mpr (.inr g),k⟩,
      fun ⟨g,k⟩ => ⟨(start.mp g).resolve_left (fun e => no (stable e k)),k⟩⟩

theorem power_set (em : Cases) (a : Value) : ∃ p, PowerSet a p := by
  rcases em a.large with h|h
  · exact ⟨power a h,fun _ => (power_iff h).trans (sub_iff em)⟩
  obtain ⟨l,k⟩ := small_list em a h
  obtain ⟨t,p,q⟩ := masks em l
  obtain ⟨b,r,_⟩ := span t
  refine ⟨b,fun x => (r x).trans ?_⟩
  constructor
  · rintro ⟨v,m,e⟩ u g
    exact (k u).mpr (p _ m u (e.1.push g))
  intro sub
  obtain ⟨v,m,f⟩ := q (fun z => Inside z x) (fun _ _ e w => e.left w)
  refine ⟨_,m,(ext em).mpr fun u => ?_⟩
  exact (Iff.trans (f u) ⟨And.right,fun z => ⟨(k u).mp (sub _ z),z⟩⟩).symm

end ReasonProblem.Diagrams.Extended
