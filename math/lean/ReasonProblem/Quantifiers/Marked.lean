import ReasonProblem.Quantifiers.Rows
import ReasonProblem.Quantifiers.Verification

/-! Even an arbitrary prescription leaving two completions suffices
for the question about marked beginnings. There is no need to select
a continuous inverse to the reader for this argument. -/
namespace ReasonProblem.Quantifiers
open Possibility ReasonSpace.Paper StabilitySearch
noncomputable section
variable {S : Type} {d r : S → Replies}

theorem Map.same {f g : Replies → Replies} (a : Map f) (b : Map g) :
    Built (fun z => f z = g z) := by
  have h (i : ℕ) : Built (fun z => f z i = g z i) := by
    let D := fun k z => f z i = k ∧ g z i = k
    exact (Generated.choices D (fun k => (a.bit i k).both (b.bit i k))).change <|
      fun z => ⟨fun ⟨_,u,v⟩ => u.trans v.symm,fun u => ⟨_,u,rfl⟩⟩
  exact (Generated.every _ h).change fun _ => ⟨funext,congrFun⟩

theorem read_at_first (a : Valid d) (b : Reads d r) (surj : Function.Surjective r)
    (P : Replies → Prop) :
    At d 1 d (fun s => P (r s)) ↔ Level 1 P := by
  obtain ⟨f,m,k⟩ := b.extend
  rw [across a]
  constructor
  · rintro ⟨Q,h,e⟩
    have check := (snd.map.pull a.1).both (fst.map.same (m.comp snd.map))
    have g := (level_one _).mp ((h.pull snd.map).combine check).2
    refine (level_one _).mpr (g.project.change fun x => ?_)
    simp only [take_left,take_right]
    constructor
    · rintro ⟨_,p,⟨s,rfl⟩,rfl⟩
      rw [k]
      exact (e s).mpr p
    intro p
    obtain ⟨s,rfl⟩ := surj x
    exact ⟨_,(e s).mp p,⟨s,rfl⟩,(k s).symm⟩
  exact fun h => ⟨_,h.pull m,fun x => by rw [k]⟩

def Works (r : S → Replies) (s : S) :=
  ∃ t, ∀ i, Meets (r s) i (r t)

theorem works (surj : Function.Surjective r) (s : S) : Works r s ↔ Satisfiable (r s) := by
  refine ⟨fun ⟨t,h⟩ => ⟨r t,h⟩,?_⟩
  rintro ⟨y,h⟩
  obtain ⟨t,rfl⟩ := surj y
  exact ⟨t,h⟩

theorem marked (a : Valid d) (b : Reads d r) (surj : Function.Surjective r) :
    At d 1 d (Works r) ∧ ¬At d 1 d (fun s => ¬Works r s) ∧ ¬Generated d (Works r) := by
  have eq : Works r = fun s => Satisfiable (r s) :=
    funext fun s => propext (works surj s)
  rw [eq]
  have no := mt (read_at_first a b surj (fun p => ¬Satisfiable p)).mp impossible
  exact ⟨(read_at_first a b surj _).mpr first_question,no,
    fun h => no ((two_sides a _).mp h).2⟩

theorem concrete :
    At (Higher.all (J := I)) 1 Higher.all (Works decode) ∧
    ¬At (Higher.all (J := I)) 1 Higher.all (fun s => ¬Works decode s) ∧
    ¬Generated Higher.all (Works decode) :=
  marked full reads_decoded realizes

theorem under_prescription {J T : Type} [Fintype J] (l : T → List (Entry J))
    (k : Freedom.Multiple (fun s => ∀ i, Matches (l i) s)) :
    let c := name (fun s => ∀ i, Matches (l i) s)
    ∃ r, Reads c r ∧ Function.Surjective r ∧ At c 1 c (Works r) ∧
      ¬At c 1 c (fun s => ¬Works r s) ∧ ¬Generated c (Works r) := by
  obtain ⟨r,b,surj⟩ := (given l k).2
  exact ⟨r,b,surj,marked (given l k) b surj⟩

end
end ReasonProblem.Quantifiers
