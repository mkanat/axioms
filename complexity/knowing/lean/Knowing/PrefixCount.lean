import Knowing.HitLists

/-!
# Looking for the first level with enough extensions

The actual set of satisfying assignments is a parameter of the
specification. Only proposals from a list procedure occur in the
construction of the groups. It can print arbitrary lists when the
count is wrong.
-/

noncomputable section
namespace Knowing.Shrink
open Hash Finset
open scoped Classical

variable {k : ℕ} (S : Prefixes k)

def active (t : Bits k) := S.image (fun a => a ∩ t)

theorem all : active S univ = S := by simp [active]

theorem support (t : Bits k) : active S t ⊆ t.powerset := by
  intro p hp
  obtain ⟨a,_,rfl⟩ := mem_image.mp hp
  exact mem_powerset.mpr inter_subset_right

theorem double (i : Fin k) (t : Bits k) :
    (active S (insert i t)).card ≤ 2*(active S t).card := by
  let A := active S t
  have d : (A ∪ A.image (insert i)).card ≤ 2*A.card := by
    rw [two_mul]
    exact (card_union_le ..).trans (Nat.add_le_add_left card_image_le _)
  refine le_trans (card_le_card ?_) d
  intro p hp
  obtain ⟨a,ha,rfl⟩ := mem_image.mp hp
  have v : a ∩ t ∈ active S t := mem_image_of_mem _ ha
  by_cases h : i ∈ a
  · have e : a ∩ insert i t = insert i (a ∩ t) := by
      ext j
      by_cases b : j=i <;> simp [b,h]
    rw [e]
    exact mem_union.mpr (.inr (mem_image_of_mem _ v))
  have e : a ∩ insert i t = a ∩ t := by
    ext j
    by_cases b : j=i <;> simp [b,h]
  rw [e]
  exact mem_union.mpr (.inl v)

def chain : List (Fin k) → Finset (Bits k)
  | [] => ∅
  | i::l => insert (insert i l.toFinset) (chain l)

def levels (k : ℕ) := chain (Fast.ordered (univ : Finset (Fin k)))

theorem num_levels (k : ℕ) : (levels k).card ≤ k := by
  have h (l : List (Fin k)) : (chain l).card ≤ l.length := by
    induction l with
    | nil => simp [chain]
    | cons i l ih => exact (card_insert_le ..).trans (Nat.succ_le_succ ih)
  simpa [levels] using h (Fast.ordered univ)

theorem first {B : ℕ} (pos : 1 < B) (many : B ≤ S.card) :
    ∃ t ∈ levels k, B ≤ (active S t).card ∧ (active S t).card ≤ 2*B := by
  have h (l : List (Fin k)) (large : B ≤ (active S l.toFinset).card) :
      ∃ t ∈ chain l, B ≤ (active S t).card ∧ (active S t).card ≤ 2*B := by
    induction l with
    | nil =>
      have e : active S ([] : List (Fin k)).toFinset ⊆ ({∅} : Prefixes k) := by
        simpa using support S ∅
      have le := card_le_card e
      rw [card_singleton] at le
      omega
    | cons i l ih =>
      by_cases big : B ≤ (active S l.toFinset).card
      · obtain ⟨t,m,b⟩ := ih big
        exact ⟨t,mem_insert_of_mem m,b⟩
      rw [List.toFinset_cons] at large
      exact ⟨_,mem_insert_self ..,large,(double S i _).trans (Nat.mul_le_mul_left _ (by omega))⟩
  have eq : (Fast.ordered (univ : Bits k)).toFinset = univ := by ext; simp
  exact h (Fast.ordered univ) (by simpa [eq,all])

abbrev Lists (k : ℕ) := Bits k → ℕ → Groups k

def Correct (f : Lists k) := ∀ t, active S t ∈ f t (active S t).card

def Width (f : Lists k) (w : ℕ) := ∀ t a, (f t a).card ≤ w

variable (f : Lists k)

def cut (B : ℕ) (s : Prefixes k) : Prefixes k :=
  ((Fast.ordered s).take B).toFinset

theorem short {B : ℕ} {s : Prefixes k} (h : B ≤ s.card) :
    cut B s ⊆ s ∧ (cut B s).card = B := by
  constructor
  · intro a ha
    exact Fast.mem_ordered.mp (List.mem_of_mem_take (List.mem_toFinset.mp ha))
  rw [cut,List.toFinset_card_of_nodup ((Fast.ordered_nodup s).take),
    List.length_take,Fast.length_ordered,min_eq_left h]

def proposals (B : ℕ) (t : Bits k) :=
  (range (2*B+1)).biUnion (f t)

def groups (r : ℕ) (t : Bits k) :=
  ((proposals f (2^r) t).filter (fun s => 2^r ≤ s.card ∧ s ⊆ t.powerset)).image (cut (2^r))

theorem well (r : ℕ) (t : Bits k) : Valid r t (groups f r t) := by
  intro s hs
  obtain ⟨u,hu,rfl⟩ := mem_image.mp hs
  obtain ⟨big,sub⟩ := (mem_filter.mp hu).2
  exact ⟨(short big).2,(short big).1.trans sub⟩

theorem bounded {w : ℕ} (bound : Width f w) (r : ℕ) (t : Bits k) :
    (groups f r t).card ≤ (2*2^r+1)*w := by
  apply le_trans card_image_le
  apply le_trans (card_filter_le _ _)
  apply le_trans card_biUnion_le
  have h := sum_le_sum (s:=range (2*2^r+1)) (fun a _ => bound t a)
  rwa [sum_const,card_range,Nat.nsmul_eq_mul] at h

theorem genuine (ok : Correct S f) (r : ℕ) (many : 2^(r+1) ≤ S.card) :
    ∃ t ∈ levels k, ∃ s ∈ groups f (r+1) t, s ⊆ active S t := by
  have pos : 0 < (2:ℕ)^r := by positivity
  obtain ⟨t,ht,lo,hi⟩ := first S (by rw [pow_succ]; omega) many
  refine ⟨t,ht,_,mem_image.mpr ⟨active S t,?_,rfl⟩,(short lo).1⟩
  exact mem_filter.mpr ⟨mem_biUnion.mpr ⟨_,mem_range.mpr (Nat.lt_succ_of_le hi),ok t⟩,
    lo,support S _⟩

end Knowing.Shrink
