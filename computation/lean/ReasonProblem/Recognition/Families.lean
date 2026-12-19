import ReasonProblem.Recognition.Unions
import ReasonProblem.Possibility.Bounds

/-! Evidence is relative to the promise. Each claim here is one
property of the supplied system. No extra numerical input is needed. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Evidence
noncomputable section
open Classical
variable {J : Type} [Fintype J] {C P : Laws J → Prop}

def Positive (C P : Laws J → Prop) :=
  ∀ s, C s → P s → ∃ l, ∀ t, C t → Agree answer l s t → P t

def TwoSided (C P : Laws J → Prop) :=
  Positive C P ∧ Positive C (fun s => ¬P s)

def RecognizesAll (C : Laws J → Prop) :=
  ∀ P, Positive C P → Recognized C (fun _ => P)

def DecidesAll (C : Laws J → Prop) :=
  ∀ P, TwoSided C P → Decided C (fun _ => P)

theorem once (h : TwoSided C P) (x : {s // C s}) :
    ∃ l, ∀ t, C t → Agree answer l x.val t → (P x.val ↔ P t) := by
  by_cases g : P x.val
  · obtain ⟨l,k⟩ := h.1 _ x.property g
    exact ⟨l,fun t a e => iff_of_true g (k t a e)⟩
  obtain ⟨l,k⟩ := h.2 _ x.property g
  exact ⟨l,fun t a e => iff_of_false g (k t a e)⟩

theorem record_open (l : List (Question J)) (s : Laws J) :
    Observable answer (fun t => Agree answer l s t) :=
  fun _ h => ⟨l,fun _ k p m => (h p m).trans (k p m)⟩

theorem covered (q : Question J) (bound : BoundedRuns C) (h : TwoSided C P) :
    Listed C (fun _ => P) := by
  choose tests same using once h
  let R (x : {s // C s}) (t : Laws J) := Agree answer (tests x) x.val t
  obtain ⟨l,cover⟩ := (cover_iff.mpr (runs_iff.mp bound)) R
    (fun x => record_open _ _) fun s c => ⟨⟨s,c⟩,fun _ _ => rfl⟩
  let A (x : {s // C s}) (t : Laws J) := P x.val ∧ R x t
  have written (x : {s // C s}) : Listed C (fun _ => A x) := by
    by_cases g : P x.val
    · exact (record (C := C) q (tests x) x.val).change (by simp [A,g,R])
    exact (nothing (C := C) q).change (by simp [A,g])
  apply (finite_or q A written l).change
  intro _ t c
  constructor
  · intro p
    obtain ⟨x,m,a⟩ := cover t c
    exact ⟨x,m,(same x t c a).mpr p,a⟩
  rintro ⟨x,_,p,a⟩
  exact (same x t c a).mp p

theorem bounded_decides (q : Question J) (bound : BoundedRuns C) : DecidesAll C := by
  intro P h
  have k : TwoSided C (fun s => ¬P s) :=
    ⟨h.2,by simpa only [not_not] using h.1⟩
  exact (decision q).mpr ⟨covered q bound h,covered q bound k⟩

theorem finite_bounded (h : Finite {s // C s}) : BoundedRuns C := by
  let _ := Fintype.ofFinite {s // C s}
  apply FiniteCover.runs
  intro I A _ cover
  choose f g using fun x : {s // C s} => cover _ x.property
  refine ⟨(Finset.univ.toList.map f),fun s c => ⟨_,?_,g ⟨s,c⟩⟩⟩
  exact List.mem_map.mpr ⟨_,by simp,rfl⟩

theorem finite_evidence (h : Finite {s // C s}) (P : Laws J → Prop) : Positive C P := by
  let _ := Fintype.ofFinite {s // C s}
  intro s _ p
  have distinguishes (x : {t // C t}) :
      ∃ l, Agree answer l s x.val → s = x.val := by
    by_cases e : s = x.val
    · exact ⟨[],fun _ => e⟩
    obtain ⟨q,d⟩ := not_forall.mp (mt separate e)
    exact ⟨[q],fun a => (d (a q (by simp))).elim⟩
  choose l e using distinguishes
  refine ⟨Finset.univ.toList.flatMap l,fun t c a => ?_⟩
  have eq : s = t := e ⟨t,c⟩
    (fun q m => a q (List.mem_flatMap.mpr ⟨_,by simp,m⟩))
  exact eq ▸ p

theorem finite_decides (q : Question J) (h : Finite {s // C s}) (P : Laws J → Prop) :
    Decided C (fun _ => P) :=
  bounded_decides q (finite_bounded h) P ⟨finite_evidence h _,finite_evidence h _⟩

end
end ReasonProblem.Recognition
