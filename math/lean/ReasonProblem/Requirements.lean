import Mathlib.Data.Fintype.EquivFin
import Mathlib.Data.Fintype.Pi
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Set.Function

/-! Requirements on a result and on the distinctions available to choose it.
None of the functions here is an additional operation of the Observer. -/
namespace ReasonProblem

abbrev Problem (X Q Y : Type) := X → Q → Y → Prop

variable {X Q Y M R Z : Type} {P : Problem X Q Y}

def Joint (P : Problem X Q Y) (s : Set X) :=
  ∀ q, ∃ y, ∀ x ∈ s, P x q y

def Enough (P : Problem X Q Y) (keep : X → M) :=
  ∃ finish : M → Q → Y, ∀ x q, P x q (finish (keep x) q)

def Fits (P : Problem X Q Y) (k : ℕ) :=
  ∃ keep : X → Fin k, Enough P keep

theorem fibers (P : Problem X Q Y) (keep : X → M) :
    Enough P keep ↔ ∀ m, Joint P {x | keep x = m} := by
  constructor
  · rintro ⟨f,h⟩ m q
    refine ⟨f m q,fun x hx => ?_⟩
    exact (show keep x = m from hx) ▸ h x q
  · intro h
    unfold Joint at h
    choose f hf using h
    exact ⟨f,fun x q => hf (keep x) q x rfl⟩

theorem Joint.subset {s t : Set X} (h : Joint P t) (le : s ⊆ t) : Joint P s := by
  intro q
  obtain ⟨y,hy⟩ := h q
  exact ⟨y,fun x hx => hy x (le hx)⟩

theorem cover (P : Problem X Q Y) (k : ℕ) :
    Fits P k ↔ ∃ s : Fin k → Set X, (∀ i, Joint P (s i)) ∧ ∀ x, ∃ i, x ∈ s i := by
  constructor
  · rintro ⟨keep,h⟩
    exact ⟨fun i => {x | keep x = i},(fibers P keep).mp h,fun x => ⟨keep x,rfl⟩⟩
  · rintro ⟨s,ok,all⟩
    choose keep hk using all
    refine ⟨keep,(fibers P keep).mpr (fun i => (ok i).subset ?_)⟩
    intro x hx
    exact (show keep x = i from hx) ▸ hk x

/-- A comparison of two goals on the same inputs, allowing their
requests and replies to be different. -/
theorem all_distinctions {H : Problem X R Z}
    (possible : ∀ x r, ∃ z, H x r z) :
    (∀ (M : Type) (keep : X → M), Enough H keep → Enough P keep) ↔
    ∀ s, Joint H s → Joint P s := by
  classical
  constructor
  · intro transfer s ok
    let collapse (x : X) : Option X := if x ∈ s then none else some x
    have h : Enough H collapse := by
      apply (fibers H collapse).mpr
      rintro (_ | x)
      · simpa [collapse] using ok
      · intro q
        obtain ⟨z,hz⟩ := possible x q
        refine ⟨z,fun y hy => ?_⟩
        change collapse y = some x at hy
        unfold collapse at hy
        split at hy
        · cases hy
        · exact Option.some.inj hy ▸ hz
    have g := (fibers P collapse).mp (transfer _ collapse h) none
    simpa [collapse] using g
  · intro groups M keep good
    exact (fibers P keep).mpr (fun m => groups _ ((fibers H keep).mp good m))

/-- If each request has exactly one answer, the entire row of possible
future answers is the least distinction, up to renaming. -/
def exactGoal (f : X → Q → Y) : Problem X Q Y := fun x q y => y = f x q

theorem row [Nonempty Y] (f : X → Q → Y) (keep : X → M) :
    Enough (exactGoal f) keep ↔ ∀ x x', keep x = keep x' → f x = f x' := by
  constructor
  · rintro ⟨g,h⟩ x z eq
    funext q
    exact (h x q).symm.trans ((congrArg (fun m => g m q) eq).trans (h z q))
  · intro same
    apply (fibers _ _).mpr
    intro m q
    by_cases hit : ∃ x, keep x = m
    · obtain ⟨x,rfl⟩ := hit
      exact ⟨f x q,fun y hy => congrFun (same x y (Eq.symm hy)) q⟩
    · exact ⟨Classical.arbitrary Y,fun y hy => (hit ⟨y,hy⟩).elim⟩

theorem row_enough (f : X → Q → Y) : Enough (exactGoal f) f :=
  ⟨fun m q => m q,fun _ _ => rfl⟩

section Presentation
variable {U V W : Type} {i : U → X} {j : V → Q} {d : W → Y}

def present (P : Problem X Q Y) (i : U → X) (j : V → Q) (d : W → Y) : Problem U V W :=
  fun u v w => P (i u) (j v) (d w)

theorem joint_image (P : Problem X Q Y) (i : U → X) (hj : Function.Surjective j)
    (hd : Function.Surjective d) (s : Set U) :
    Joint (present P i j d) s ↔ Joint P (i '' s) := by
  constructor
  · intro h q
    obtain ⟨v,rfl⟩ := hj q
    obtain ⟨w,hw⟩ := h v
    refine ⟨d w,?_⟩
    rintro _ ⟨u,hu,rfl⟩
    exact hw u hu
  · intro h v
    obtain ⟨y,hy⟩ := h (j v)
    obtain ⟨w,rfl⟩ := hd y
    exact ⟨w,fun u hu => hy _ ⟨u,hu,rfl⟩⟩

theorem recode (P : Problem X Q Y) (hi : Function.Surjective i)
    (hj : Function.Surjective j) (hd : Function.Surjective d) (k : ℕ) :
    Fits (present P i j d) k ↔ Fits P k := by
  constructor
  · rintro ⟨keep,f,h⟩
    choose u hu using hi
    choose v hv using hj
    refine ⟨keep ∘ u,fun m q => d (f m (v q)),fun x q => ?_⟩
    simpa only [present,hu,hv,Function.comp_apply] using h (u x) (v q)
  · rintro ⟨keep,f,h⟩
    choose w hw using hd
    exact ⟨keep ∘ i,fun m v => w (f m (j v)),fun u v => by
      simpa only [present,hw,Function.comp_apply] using h (i u) (j v)⟩

end Presentation

/- Require the result to agree with the starting case on a specified
set of facts. Facts may be about named relationships or the stock. -/
variable {I : Type}

def preserve (P : Problem X Q Y) (before : X → I → Prop) (after : Y → I → Prop)
    (s : Set I) : Problem X Q Y :=
  fun x q y => P x q y ∧ ∀ i ∈ s, before x i ↔ after y i

theorem must_differ (P : Problem X Q Y) (before : X → I → Prop) (after : Y → I → Prop)
    (s : Set I) (x : X) (q : Q) :
    (¬ ∃ y, preserve P before after s x q y) ↔
      ∀ y, P x q y → ∃ i ∈ s, ¬ (before x i ↔ after y i) := by
  classical
  simp [preserve,not_forall]

/-- A report is forced precisely when forbidding it removes every solution. -/
theorem forced (P : Problem X Q Y) (F : Y → Prop) (x : X) (q : Q) :
    (∀ y, P x q y → F y) ↔ ¬ ∃ y, P x q y ∧ ¬F y := by
  classical
  simp

theorem preserve_recode {U V W : Type} (i : U → X) (j : V → Q) (d : W → Y)
    (P : Problem X Q Y) (before : X → I → Prop) (after : Y → I → Prop) (s : Set I) :
    preserve (present P i j d) (before ∘ i) (after ∘ d) s =
      present (preserve P before after s) i j d := rfl

/-- All states actually reachable after a first input, and all completions
possible from a state and a later request. The second relation cannot
inspect the forgotten input. -/
structure Solves (P : Problem X Q Y) (reach : X → M → Prop)
    (finish : M → Q → Y → Prop) : Prop where
  start : ∀ x, ∃ m, reach x m
  completes : ∀ x m, reach x m → ∀ q, ∃ y, finish m q y
  correct : ∀ x m, reach x m → ∀ q y, finish m q y → P x q y

theorem Solves.shared [Nonempty Y] {reach : X → M → Prop} {finish : M → Q → Y → Prop}
    (ok : Solves P reach finish) (m : M) : Joint P {x | reach x m} := by
  intro q
  by_cases hit : ∃ x, reach x m
  · obtain ⟨x,hx⟩ := hit
    obtain ⟨y,hy⟩ := ok.completes x m hx q
    exact ⟨y,fun z hz => ok.correct z m hz q y hy⟩
  · exact ⟨Classical.arbitrary Y,fun z hz => (hit ⟨z,hz⟩).elim⟩

theorem Solves.finite [Nonempty Y] [Fintype M] {reach : X → M → Prop}
    {finish : M → Q → Y → Prop} (ok : Solves P reach finish) :
    Fits P (Fintype.card M) := by
  apply (cover P _).mpr
  let e := Fintype.equivFin M
  refine ⟨fun i => {x | reach x (e.symm i)},fun i => ok.shared _,fun x => ?_⟩
  obtain ⟨m,hm⟩ := ok.start x
  exact ⟨e m,by simpa using hm⟩

theorem semantic_iff [Nonempty Y] (P : Problem X Q Y) (k : ℕ) :
    (∃ (reach : X → Fin k → Prop) (finish : Fin k → Q → Y → Prop),
      Solves P reach finish) ↔ Fits P k := by
  constructor
  · rintro ⟨_,_,h⟩
    simpa using h.finite
  · rintro ⟨keep,finish,ok⟩
    refine ⟨fun x m => keep x = m,fun m q y => finish m q = y,
      fun _ => ⟨_,rfl⟩,fun _ _ _ _ => ⟨_,rfl⟩,?_⟩
    rintro x m rfl q y rfl
    exact ok x q

end ReasonProblem
