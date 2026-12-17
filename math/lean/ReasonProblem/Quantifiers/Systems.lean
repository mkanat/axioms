import ReasonProblem.Quantifiers.Strict
import ReasonProblem.Freedom.Examples
import ReasonProblem.Higher.Execution

/-! Discharge the representation requirements on the full three-label
domain, and within any nonunique family of prescribed answers. -/
namespace ReasonProblem.Quantifiers
open ReasonSpace.Paper Completions StabilitySearch Possibility Evidence
noncomputable section
variable {J T : Type} [Fintype J] {C : Laws J → Prop}

theorem observable (P : Laws J → Prop) :
    Seen Higher.all P ↔ Observable answer P :=
  (Higher.criterion (Higher.catalogue _) answer P).symm

theorem reads_decoded : Reads Higher.all decode := by
  apply sufficient
  intro s i
  obtain ⟨n,h⟩ := Higher.backward (Higher.catalogue _) answer (per s (Current.standard.symm i))
  exact ⟨n,fun t e => evidence _ (h s t e)⟩

theorem realizes : Function.Surjective decode := fun p => ⟨_,recovered p⟩

theorem full : Valid (Higher.all (J := I)) :=
  ⟨range_test _,decode,reads_decoded,realizes⟩

def name (C : Laws J → Prop) (s : {t // C t}) := Higher.all s.val

theorem restricted_range (h : Generated Higher.all C) :
    Built (fun p => ∃ s, name C s = p) := by
  obtain ⟨R,t,e⟩ := (extension _ _).mp h
  apply ((range_test J).both t).change
  rintro p
  constructor
  · rintro ⟨⟨s,rfl⟩,u⟩
    exact ⟨⟨s,(e s).mpr u⟩,rfl⟩
  rintro ⟨⟨s,k⟩,rfl⟩
  exact ⟨⟨s,rfl⟩,(e _).mp k⟩

theorem free (h : Generated Higher.all C) (p : Freedom.Prescribed C)
    (k : Freedom.Multiple C) : Valid (name C) := by
  obtain ⟨d,w,⟨_,g⟩,⟨_,rule,start,returns⟩,_⟩ := Freedom.together p k
  refine ⟨restricted_range h,fun s => Freedom.digits d w s.val,?_,?_⟩
  · apply sufficient
    intro s i
    obtain ⟨l,e⟩ := Decision.replay (returns s.val i).1
    obtain ⟨n,a⟩ := Higher.backward (Higher.catalogue _) answer l
    exact ⟨n,fun t u => Higher.unique_answer (e t.val (a _ _ u)) (returns t.val i).1⟩
  intro y
  obtain ⟨s,e,t⟩ := g y
  exact ⟨⟨s,e⟩,t⟩

theorem prescriptions (l : T → List (Entry J)) :
    Generated Higher.all (fun s => ∀ i, Matches (l i) s) := by
  have h : Observable answer (fun s => ¬∀ i, Matches (l i) s) := by
    intro s bad
    obtain ⟨i,k⟩ := not_forall.mp bad
    obtain ⟨qs,e⟩ := excludes (l i) s k
    exact ⟨qs,fun t u g => e t u (g i)⟩
  exact (Generated.evidence _ ((observable _).mpr h)).deny.change fun _ => not_not

theorem given (l : T → List (Entry J)) (k : Freedom.Multiple (fun s => ∀ i, Matches (l i) s)) :
    Valid (name (fun s => ∀ i, Matches (l i) s)) :=
  free (prescriptions l) (Freedom.family l) k

theorem characterization (l : T → List (Entry J)) (n : ℕ) :
    Increases (name (fun s => ∀ i, Matches (l i) s)) n ↔
      Freedom.Multiple (fun s => ∀ i, Matches (l i) s) := by
  refine ⟨fun h => ?_,fun a => increases (given l a) n⟩
  by_contra e
  have : Subsingleton {s // ∀ i, Matches (l i) s} :=
    ⟨fun s t => Subtype.ext (by
      by_contra ne
      exact e ⟨_,_,s.property,t.property,ne⟩)⟩
  exact no_increase _ n h

theorem example_all_levels (n : ℕ) : Increases (name (Matches [Freedom.entry])) n := by
  have h : Generated Higher.all (Matches [Freedom.entry]) :=
    (Generated.evidence _ ((observable _).mpr (excludes _))).deny.change fun _ => not_not
  exact increases (free h (Freedom.record _) Freedom.example_many) n

end
end ReasonProblem.Quantifiers
