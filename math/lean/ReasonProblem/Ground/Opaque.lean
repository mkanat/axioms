import ReasonProblem.Ground.Labels
import ReasonProblem.Foundations.Open
import ReasonProblem.Formation.Start

/-! Read an opaque input formed on the two current individuals.
Test the endpoint before making a pair. A single reading of that
pair suffices to recover both roles, including either rejection. -/
namespace ReasonProblem.Presence
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription Ground

variable {I : Type} [Fintype I] {s : Laws I} {a b c : I} {u : W I}

abbrev Result := Option Count × Option Clause

def parse (w : List Bool) : Result := (Formation.tally w,checkAfterPair w)

def Classify (s : Laws I) (a b c : I) (u : W I) (z : Result) :=
  Allowed a b c u ∧
    ((atStart s a b c u ∧ z = (none,none)) ∨
      (¬atStart s a b c u ∧ Numerals.Formed (pair (atom a) u) ∧
        ∃ w, Read s a b c (pair (atom a) u) [] w ∧ parse w = z))

variable (r : Start.Ready s a b c) (h : Between a b u) {z : Result}

theorem numeral (d : Classify s a b c u z) : OpenNumber s a b c u z.1 := by
  refine ⟨d.1,?_⟩
  rcases d.2 with ⟨g,e⟩|⟨n,l,w,k,e⟩
  · exact .inl ⟨g,congrArg Prod.fst e⟩
  exact .inr ⟨n,l,w,k,congrArg Prod.fst e⟩

include r h

theorem classify : ∃! z, Classify s a b c u z := by
  by_cases e : atStart s a b c u
  · refine ⟨(none,none),⟨allowed r.first r.second r.third h,.inl ⟨e,rfl⟩⟩,?_⟩
    intro y g
    exact (g.2.resolve_right (fun k => k.1 e)).2
  obtain ⟨f,t⟩ := h.interior r.first (mt (atStart_iff s r.first r.second r.third h).mpr e)
  obtain ⟨w,p,k⟩ := read_every s r.first r.second r.third t
  refine ⟨parse w,⟨allowed r.first r.second r.third h,.inr ⟨e,f,_,p,rfl⟩⟩,?_⟩
  intro y g
  obtain ⟨_,_,v,b,rfl⟩ := g.2.resolve_left (fun d => e d.1)
  exact congrArg parse (k v b)

theorem number (d : Classify s a b c u z) (n : Count) :
    z.1 = some n ↔ weights (useAt a b n) = u := by
  obtain ⟨_,_,k⟩ := total_number s r.first r.second r.third h
  rw [← opened s r.first r.second r.third h n]
  exact ⟨fun e => e ▸ numeral d,fun g => (k _ (numeral d)).trans (k _ g).symm⟩

theorem question (d : Classify s a b c u z) (q : Clause) :
    z.2 = some q ↔ weights (spell a b (marks q)) = u := by
  rcases d.2 with ⟨g,rfl⟩|⟨n,_,w,k,rfl⟩
  · refine ⟨fun e => (Option.some_ne_none q e.symm).elim,?_⟩
    intro e
    have v : OnBoth a b u := (precisely r.first).mpr ⟨_,e⟩
    exact (v.2.2.1.ne' ((h.endpoint r.first).mpr
      ((atStart_iff s r.first r.second r.third h).mp g))).elim
  change checkAfterPair w = some q ↔ _
  rw [after_pair]
  have e : weights (spell a b (false :: marks q)) = pair (atom a) (weights (spell a b (marks q))) := rfl
  constructor
  · rintro rfl
    have p := (h.interior r.first (mt (atStart_iff s r.first r.second r.third h).mpr n)).2
    obtain ⟨t,j⟩ := (precisely r.first).mp p
    rw [← j] at k
    apply Numerals.cancel (a := a)
    rw [← e,(r.read _ _).mp k,j]
  intro f
  rw [← f,← e] at k
  exact (r.read _ _).mp k

omit h
variable {t : Term I}

theorem eligible (k : Number a b t ∨ Ground.Question a b t) :
    Legal t ∧ Between a b (weights t) := by
  rcases k with l|⟨q,l⟩
  · obtain ⟨n,h⟩ := l.read
    exact ⟨h.1,by rw [(Regroup.iff_weights _ _).mp h.2]; exact between a b n⟩
  have g : OnBoth a b (weights t) :=
    (precisely r.first).mpr ⟨_,((Regroup.iff_weights _ _).mp l.2).symm⟩
  exact ⟨l.1,g.1,g.2.2.2⟩

theorem exact_roles (k : Legal t) (l : Between a b (weights t))
    (d : Classify s a b c (weights t) z) :
    (∀ n, z.1 = some n ↔ Gives a b t n) ∧ (∀ q, z.2 = some q ↔ Bears a b t q) := by
  refine ⟨fun n => (number r l d n).trans ?_,fun q => (question r l d q).trans ?_⟩
  · exact ⟨fun e => ⟨k,(Regroup.iff_weights _ _).mpr e.symm⟩,
      fun h => ((Regroup.iff_weights _ _).mp h.2).symm⟩
  exact ⟨fun e => ⟨k,(Regroup.iff_weights _ _).mpr e.symm⟩,
    fun h => ((Regroup.iff_weights _ _).mp h.2).symm⟩

omit r in
private theorem option_eq {X : Type _} {x y : Option X}
    (e : ∀ i, x = some i ↔ y = some i) : x = y := by
  cases x with
  | some j => exact ((e j).mp rfl).symm
  | none =>
    cases y with
    | none => rfl
    | some j => exact (e j).mpr rfl

omit r in
/-- The lexical and opaque methods agree without decidable equality
of the current individuals. Only the supplied labels are compared. -/
theorem agreement_on_labels {J : Type} [DecidableEq J] {f : J → I}
    (p : Rewriting.Distinct f) {i j : J} (e : i ≠ j) (x : Term J) (h : Legal x)
    (stage : Start.Ready s (f i) (f j) c)
    (l : Between (f i) (f j) (weights (Rewriting.put f x))) :
    Classify s (f i) (f j) c (weights (Rewriting.put f x))
      (Rewriting.accepts i j x,recognize i j x) := by
  obtain ⟨u,g,_⟩ := classify stage l
  obtain ⟨n,q⟩ := exact_roles stage ((Rewriting.legal_names p x).mpr h) l g
  have k : u = (Rewriting.accepts i j x,recognize i j x) :=
    Prod.ext (option_eq fun z => (n z).trans (named_number p e _ _).symm)
      (option_eq fun w => (q w).trans (named_question p e _ _).symm)
  exact k ▸ g

end ReasonProblem.Presence
