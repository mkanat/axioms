import ReasonProblem.Diagrams.SelfQuestion

/-! Only the reading being tested must be able to inspect all the inferences at
once. It need not recognize any old predicate as one of its predicates. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D H : Type} {A : Alphabet D} {B : Alphabet H} {P : Range D} {Q : Range H}
  {r : Book}

/-- A row closed under the rules which accepts only correct answers at literal inputs. -/
def Inspection (A : Alphabet D) (P : Range D) (r : Book) :=
  ∃ U, P U ∧ Closed A r U ∧ ∀ (p : Unary) (t : Sign),
    U (A.read (atInput p t)) → Says A P p (A.read t)

theorem Inspection.sound (h : Inspection A P r) (p : Unary) (t : Sign)
    (k : Forced A P r (A.read (atInput p t))) : Says A P p (A.read t) := by
  obtain ⟨U,u,c,s⟩ := h
  exact s p t (k U u c)

theorem Inspection.missing (h : Inspection A P r) : ¬Forced A P r (A.read (atSelf r)) :=
  fun k => (fixed A P r).mp (h.sound (question r) _ k) k

theorem Copy.reflect (f : Copy A B) (t : f.Traces P Q) (h : Inspection B Q r) :
    Says A P (question r) (A.read (text (question r))) :=
  (fixed A P r).mpr fun k => h.missing (f.transfer t (f.literal _) k)

def Reads (A : Alphabet D) (P : Range D) (r : Book) (B : Alphabet H) (Q : Range H) :=
  ∃ f : Copy A B, f.Traces P Q ∧ Inspection B Q r

theorem no_reading (k : Forced A P r (A.read (atSelf r))) :
    ¬Reads A P r B Q := by
  rintro ⟨f,t,h⟩
  exact (fixed A P r).mp (f.reflect t h) k

theorem no_inspection (h : Inspection A P r) :
    ¬∀ p t, Says A P p (A.read t) → Forced A P r (A.read (atInput p t)) :=
  fun c => h.missing (c _ _ ((fixed A P r).mpr h.missing))

inductive Use (r : Book) : {V : Type} → Rules V → (V → Sign) → Prop where
  | start : Use r r Empty.elim
  | first {V} {p q : Rules V} {ρ} : Use r (.both p q) ρ → Use r p ρ
  | second {V} {p q : Rules V} {ρ} : Use r (.both p q) ρ → Use r q ρ
  | supply {V} {p : Rules (Option V)} {ρ} (x : Sign) :
      Use r (.every p) ρ → Use r p (place ρ x)
  | pass {V W} {p : Pattern V} {q : Rules V} {ρ} {t : Pattern W} {σ} :
      Use r (.given p q) ρ → Use r (.mark t) σ →
      t.value signs σ = p.value signs ρ → Use r q ρ

def Written (r : Book) (s : Sign) :=
  ∃ (V : Type) (p : Pattern V) (ρ : V → Sign), Use r (.mark p) ρ ∧ p.value signs ρ = s

theorem Use.correct {V : Type} {p : Rules V} {ρ} (d : Use r p ρ)
    {U} (c : Closed signs r U) : p.test signs U ρ := by
  induction d with
  | start => exact c
  | first _ h => exact h.1
  | second _ h => exact h.2
  | supply x _ h => exact h x
  | pass _ _ e h k => exact h (e ▸ k)

theorem Use.generate {V : Type} {p : Rules V} {ρ} (d : Use r p ρ) :
    p.test signs (Written r) ρ := by
  induction p with
  | mark _ => exact ⟨_,_,_,d,rfl⟩
  | given _ _ h =>
    rintro ⟨_,_,_,k,e⟩
    exact h (.pass d k e)
  | both _ _ l k => exact ⟨l (.first d),k (.second d)⟩
  | every _ h => exact fun x => h (.supply x d)

theorem written_closed (b : Book) : Closed signs b (Written b) :=
  Use.generate .start

theorem Written.implies {s : Sign} (h : Written r s) : Forced A P r (A.read s) := by
  let f : Copy signs A :=
    { represents := fun x y => A.read x = y
      present := fun x => ⟨_,rfl⟩
      blank := rfl
      join := fun h k => congrArg₂ A.join h k }
  intro W _ w
  let U := fun x => W (A.read x)
  have t : f.Trace U W := fun x y e => (congrArg W e).to_iff
  obtain ⟨V,p,ρ,d,rfl⟩ := h
  exact d.correct (f.pulls t r _ _ (fun i => i.elim) w)

theorem actual (s : Sign) : Written r s ↔ Forced signs (fun _ => True) r s := by
  constructor
  · intro h
    rw [← self_read s]
    exact h.implies
  exact fun k => k (Written r) trivial (written_closed r)

theorem unmarked (h : Inspection A P r) : ¬Written r (atSelf r) :=
  fun k => h.missing k.implies

end ReasonProblem.Diagrams.Reflection
