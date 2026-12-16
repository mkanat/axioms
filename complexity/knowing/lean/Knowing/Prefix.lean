import Knowing.Selectors
import Knowing.HornCost
import Mathlib.Data.Fintype.Option
import Mathlib.Data.Fintype.Sum

/-!
# A SAT instance written entirely as free positive input lines

Every instance of the same shape uses the very same acyclic Horn
constraints. The switch is the extra pair of units indexed by none.
-/

noncomputable section
namespace Knowing.Prefix
open Finset Horn BinaryProof
open scoped Classical

abbrev Var (n : ℕ) := Option (Fin n)
abbrev Tag (n m : ℕ) := Var n ⊕ Option (Fin m)
abbrev Source (n : ℕ) := Var n × Bool

inductive Key (n m : ℕ) where
  | choose : Var n → Bool → Key n m
  | entry : Fin m → Fin 3 → Lit n → Key n m
  | bypass : Fin m → Key n m
  | last : Bool → Key n m

variable {n m : ℕ}

def src : Key n m → Source n
  | .choose i x => (i,x)
  | .entry _ _ l => (some l.1,l.2)
  | .bypass _ => (none,true)
  | .last x => (none,x)

def tag : Key n m → Tag n m
  | .choose i _ => .inl i
  | .entry j _ _ | .bypass j => .inr (some j)
  | .last _ => .inr none

def slot (c : Clause n) : Fin 3 → Lit n
  | 0 => c.1
  | 1 => c.2.1
  | 2 => c.2.2

def active (f : Formula n) : Key n f.length → Prop
  | .choose .. | .bypass _ => True
  | .entry j k l => slot (f.get j) k = l
  | .last x => x = false

abbrev Pick (n m : ℕ) := Tag n m → Key n m

def budget (n m : ℕ) := 5 * (n+m+2) + 2*(n+1) - 1

def finish (f : Formula n) (L : Layout (Tag n f.length)) (r : ℕ) :=
  Refuted (holds src tag L) (loaded (active f)) r

theorem finish_iff (f : Formula n) (L : Layout (Tag n f.length)) (r : ℕ) :
    finish f L r ↔ ∃ p : Pick n f.length, (∀ t, tag (p t) = t) ∧
      5 * (n+f.length+2) + 2 * (sources src p).card + (missing (active f) p).card ≤ r+1 := by
  have eq : Fintype.card (Tag n f.length) = n+f.length+2 := by
    simp [Tag, Var]
    omega
  unfold finish
  rw [cost_iff,eq]

theorem first {p : Pick n m} (hp : ∀ t, tag (p t) = t) (i : Var n) :
    (src (p (.inl i))).1 = i := by
  have h := hp (.inl i)
  cases he : p (.inl i) <;> simp [he, tag, src] at h ⊢
  exact h

private def picks (p : Pick n m) :=
  univ.image fun i => src (p (.inl i))

private theorem picks_sub (p : Pick n m) : picks p ⊆ sources src p := by
  intro v h
  obtain ⟨i,_,rfl⟩ := mem_image.mp h
  exact (mem_sources ..).mpr ⟨.inl i, rfl⟩

private theorem picks_card {p : Pick n m} (hp : ∀ t, tag (p t) = t) :
    (picks p).card = n+1 := by
  have inj : Function.Injective (fun i => src (p (.inl i))) := by
    intro i j he
    exact (first hp i).symm.trans ((congrArg Prod.fst he).trans (first hp j))
  rw [picks,card_image_of_injective _ inj]
  simp [Var]

theorem lower {p : Pick n m} (hp : ∀ t, tag (p t) = t) :
    n+1 ≤ (sources src p).card := by
  rw [← picks_card hp]
  exact card_le_card (picks_sub p)

/-- At tight cost, every selected source with the same name has the same sign. -/
theorem consistent {p : Pick n m} (hp : ∀ t, tag (p t) = t)
    (h : (sources src p).card ≤ n+1) :
    ∃ x : Var n → Bool, ∀ t, x (src (p t)).1 = (src (p t)).2 := by
  have eq : picks p = sources src p := eq_of_subset_of_card_le (picks_sub p)
    (by rw [picks_card hp]; exact h)
  refine ⟨fun i => (src (p (.inl i))).2, fun t => ?_⟩
  have mem : src (p t) ∈ picks p := by
    rw [eq]
    exact (mem_sources ..).mpr ⟨t, rfl⟩
  obtain ⟨i,_,hi⟩ := mem_image.mp mem
  rw [← hi, first hp]

theorem small {p : Pick n m} (x : Var n → Bool)
    (h : ∀ t, x (src (p t)).1 = (src (p t)).2) :
    (sources src p).card ≤ n+1 := by
  have sub : sources src p ⊆ univ.image (fun i => (i,x i)) := by
    intro v hv
    obtain ⟨t,rfl⟩ := (mem_sources ..).mp hv
    exact mem_image.mpr ⟨(src (p t)).1, mem_univ _, Prod.ext rfl (h t)⟩
  apply le_trans (card_le_card sub)
  exact le_trans card_image_le (by simp [Var])

theorem of_pick {f : Formula n} {p : Pick n f.length}
    (hp : ∀ t, tag (p t) = t) (ha : ∀ t, active f (p t))
    (x : Var n → Bool) (hx : ∀ t, x (src (p t)).1 = (src (p t)).2) :
    sat f (fun _ => none) := by
  have last : x none = false := by
    have h := hp (.inr none)
    have u := ha (.inr none)
    have v := hx (.inr none)
    cases he : p (.inr none) <;> simp [he,tag,active,src] at *
    exact v.trans u
  refine ⟨fun i => x (some i), by simp [extendsPins], ?_⟩
  intro c hc
  obtain ⟨j,rfl⟩ := List.mem_iff_get.mp hc
  let t : Tag n f.length := .inr (some j)
  have h := hp t
  have u := ha t
  have v := hx t
  cases he : p t with
  | entry i k l =>
    rw [he] at h u v
    have hij : i = j := by simpa [tag,t] using h
    subst i
    change slot (f.get j) k = l at u
    subst l
    fin_cases k <;> simp [src,slot] at v <;> tauto
  | _ => simp [he,tag,src,last,t] at h v

theorem make_pick {f : Formula n} (h : sat f (fun _ => none)) :
    ∃ p : Pick n f.length, (∀ t, tag (p t) = t) ∧
      (sources src p).card ≤ n+1 ∧ ∀ t, active f (p t) := by
  obtain ⟨x,_,hx⟩ := h
  have ok (j : Fin f.length) : ∃ k : Fin 3,
      x (slot (f.get j) k).1 = (slot (f.get j) k).2 := by
    rcases hx _ (List.get_mem f j) with a | b | c
    · exact ⟨0,a⟩
    · exact ⟨1,b⟩
    · exact ⟨2,c⟩
  choose k hk using ok
  let y : Var n → Bool := fun i => Option.elim i false x
  let p : Pick n f.length := fun t => match t with
    | .inl i => .choose i (y i)
    | .inr (some j) => .entry j (k j) (slot (f.get j) (k j))
    | .inr none => .last false
  refine ⟨p,?_,small y ?_,?_⟩
  · rintro (i|(_|j)) <;> rfl
  · rintro (i|(_|j))
    · rfl
    · rfl
    · exact hk j
  · rintro (i|(_|j))
    · trivial
    · rfl
    · rfl

/-- A single algorithm, independent of the formula contents, is within one line. -/
theorem fallback (f : Formula n) (L : Layout (Tag n f.length)) :
    finish f L (budget n f.length + 1) := by
  let p : Pick n f.length := fun t => match t with
    | .inl i => .choose i true
    | .inr (some j) => .bypass j
    | .inr none => .last true
  have count := small (p := p) (fun _ => true) (by rintro (i|(_|j)) <;> rfl)
  have slack : missing (active f) p ⊆ {Sum.inr none} := by
    rintro (i|(_|j)) ht
    · exact False.elim ((mem_filter.mp ht).2 trivial)
    · exact mem_singleton_self _
    · exact False.elim ((mem_filter.mp ht).2 trivial)
  have one := card_le_card slack
  rw [card_singleton] at one
  exact (finish_iff f L _).mpr ⟨p,by rintro (i|(_|j)) <;> rfl,by unfold budget; omega⟩

theorem no_shorter (f : Formula n) (L : Layout (Tag n f.length)) {r : ℕ}
    (h : finish f L r) : budget n f.length ≤ r := by
  obtain ⟨p,hp,le⟩ := (finish_iff ..).mp h
  have c := lower hp
  unfold budget
  omega

theorem tight (f : Formula n) (L : Layout (Tag n f.length)) :
    finish f L (budget n f.length) ↔ sat f (fun _ => none) := by
  rw [finish_iff]
  constructor
  · rintro ⟨p,hp,le⟩
    have c := lower hp
    unfold budget at le
    obtain ⟨x,hx⟩ := consistent hp (by omega)
    apply of_pick hp _ x hx
    intro t
    by_contra hn
    have pos : 0 < (missing (active f) p).card :=
      card_pos.mpr ⟨t,mem_filter.mpr ⟨mem_univ _,hn⟩⟩
    omega
  intro h
  obtain ⟨p,hp,count,ok⟩ := make_pick h
  have empty : missing (active f) p = ∅ := by
    ext t
    simp [missing,ok]
  refine ⟨p,hp,?_⟩
  rw [empty,card_empty]
  unfold budget
  omega

theorem one_line (f : Formula n) (L : Layout (Tag n f.length)) :
    finish f L (budget n f.length) ↔ possible f (fun _ => none) (some false) := by
  simp [tight,exact_answers]

end Knowing.Prefix
