import Knowing.Fiber

/-!
# Hitting all the proposed lists with few restrictions

The coverage test is on a printed list, even when none of its
members has an extension. Which list is genuine is hidden.
-/

noncomputable section
namespace Knowing.Hash
open Finset Batch
open scoped Classical

variable {k r : ℕ}

abbrev Prefixes (k : ℕ) := Finset (Bits k)
abbrev Groups (k : ℕ) := Finset (Prefixes k)

/-- Only well-formed lists with the indicated number of entries are kept. -/
def Valid (r : ℕ) (t : Bits k) (Q : Groups k) : Prop :=
  ∀ s ∈ Q, s.card = 2^r ∧ s ⊆ t.powerset

def Hits (t : Bits k) (b : Fiber k r) (s : Prefixes k) : Prop :=
  ∃ p ∈ s, ∀ a : Bits k, a ∩ t = p → value b.matrix a = b.target

def remaining (t : Bits k) (Q : Groups k) (b : Fiber k r) :=
  Q.filter (fun s => ¬Hits t b s)

theorem drop (t : Bits k) (Q : Groups k) (ne : Q.Nonempty) (ok : Valid r t Q) :
    ∃ b : Fiber k r, b.matrix = limit t (code id Q) ∧ 2*(remaining t Q b).card < Q.card := by
  let : DecidableEq (Masks r) := fun a b => Classical.propDecidable (a=b)
  let c : Fin k → Masks r := code id Q
  obtain ⟨⟨u,hu,large⟩,⟨z,hz⟩⟩ :=
    majority (G:=Masks r) id Q ne (fun s h => ((ok s h).1.trans (labels r).symm))
  have onto : span (limit t c) univ = univ := by
    apply full_rank twice
    refine lt_of_lt_of_le large (Nat.mul_le_mul_left _ (card_le_card ?_))
    intro g hg
    obtain ⟨p,hp,rfl⟩ := mem_image.mp hg
    have sub := mem_powerset.mp ((ok _ hu).2 hp)
    exact (member _).mpr ⟨p,subset_univ _,by rw [read_prefix,inter_eq_left.mpr sub]⟩
  let b : Fiber k r := ⟨limit t c,z,onto⟩
  refine ⟨b,rfl,?_⟩
  have le : (hits id Q c z).card ≤ (Q.filter (Hits t b)).card := by
    apply card_le_card
    intro s hs
    obtain ⟨h,e⟩ := mem_filter.mp hs
    obtain ⟨p,hp,w⟩ := mem_image.mp e
    refine mem_filter.mpr ⟨h,p,hp,fun a ha => ?_⟩
    change value (limit t c) a = z
    rw [read_prefix,ha]
    exact w
  have eq : (Q.filter (Hits t b)).card + (remaining t Q b).card = Q.card :=
    card_filter_add_card_filter_not _
  change Q.card < 2*(hits id Q c z).card at hz
  omega

/-- All candidate fibers have the same matrix. The proof of surjectivity
does not need to be stored, and it does not determine a choice of label. -/
def candidate (t : Bits k) (Q : Groups k) (ne : Q.Nonempty) (ok : Valid r t Q)
    (z : Masks r) : Fiber k r :=
  ⟨limit t (code id Q),z,by
    obtain ⟨b,hb,_⟩ := drop t Q ne ok
    rw [← hb]
    exact b.onto⟩

def useful (t : Bits k) (Q : Groups k) (ne : Q.Nonempty) (ok : Valid r t Q) :=
  univ.filter fun z => 2*(remaining t Q (candidate t Q ne ok z)).card < Q.card

theorem useful_ne (t : Bits k) (Q : Groups k) (ne : Q.Nonempty) (ok : Valid r t Q) :
    (useful t Q ne ok).Nonempty := by
  obtain ⟨⟨c,z,h⟩,hc,d⟩ := drop t Q ne ok
  change c = _ at hc
  subst c
  exact ⟨z,mem_filter.mpr ⟨mem_univ _,d⟩⟩

def pick (t : Bits k) (Q : Groups k) (ne : Q.Nonempty) (ok : Valid r t Q) :=
  candidate t Q ne ok (Fast.first _ (useful_ne t Q ne ok))

theorem less (t : Bits k) (Q : Groups k) (ne : Q.Nonempty) (ok : Valid r t Q) :
    2*(remaining t Q (pick t Q ne ok)).card < Q.card :=
  (mem_filter.mp (Fast.picked _ (useful_ne t Q ne ok))).2

theorem hit_iff (t : Bits k) (Q : Groups k) (ok : Valid r t Q) (b : Fiber k r)
    (eq : b.matrix = limit t (code id Q)) {s : Prefixes k} (hs : s ∈ Q) :
    Hits t b s ↔ ∃ p ∈ s, value b.matrix p = b.target := by
  constructor
  · rintro ⟨p,hp,h⟩
    exact ⟨p,hp,h p (inter_eq_left.mpr (mem_powerset.mp ((ok _ hs).2 hp)))⟩
  rintro ⟨p,hp,h⟩
  refine ⟨p,hp,fun a ha => ?_⟩
  rw [eq,read_prefix,inter_eq_left.mpr (mem_powerset.mp ((ok _ hs).2 hp))] at h
  rw [eq,read_prefix,ha,h]

theorem valid_remaining (t : Bits k) (Q : Groups k) (ok : Valid r t Q) (b : Fiber k r) :
    Valid r t (remaining t Q b) := fun s h => ok s (mem_filter.mp h).1

def cover (t : Bits k) : ℕ → (Q : Groups k) → Valid r t Q → Finset (Fiber k r)
  | 0, _, _ => ∅
  | fuel+1, Q, ok =>
    if ne : Q.Nonempty then
      let b := pick t Q ne ok
      insert b (cover t fuel (remaining t Q b) (valid_remaining t Q ok b))
    else ∅

theorem budget (t : Bits k) (d : ℕ) (Q : Groups k) (ok : Valid r t Q) :
    (cover t d Q ok).card ≤ d := by
  induction d generalizing Q with
  | zero => simp [cover]
  | succ d ih =>
    rw [cover]
    split
    · exact (card_insert_le ..).trans (Nat.succ_le_succ (ih _ _))
    simp

theorem covered (t : Bits k) (d : ℕ) (Q : Groups k) (ok : Valid r t Q)
    (size : Q.card < 2^d) {s : Prefixes k} (hs : s ∈ Q) :
    ∃ b ∈ cover t d Q ok, Hits t b s := by
  induction d generalizing Q with
  | zero =>
    have := card_pos.mpr ⟨s,hs⟩
    rw [pow_zero] at size
    omega
  | succ d ih =>
    let ne : Q.Nonempty := ⟨s,hs⟩
    let b := pick t Q ne ok
    rw [cover,dite_eq_left ne]
    by_cases hit : Hits t b s
    · exact ⟨b,mem_insert_self ..,hit⟩
    have bound : (remaining t Q b).card < 2^d := by
      have u : 2*(remaining t Q b).card < Q.card := less t Q ne ok
      rw [pow_succ] at size
      omega
    obtain ⟨e,he,v⟩ := ih _ (valid_remaining t Q ok b) bound (mem_filter.mpr ⟨hs,hit⟩)
    exact ⟨e,mem_insert_of_mem he,v⟩

end Knowing.Hash
