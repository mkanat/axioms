import Knowing.CertificateLoop

/-!
# Removing a prefix with a checked reply

The bound on the number of candidates applies even when every
reply in the history is malicious.
-/

noncomputable section
namespace Knowing.Hash
open Batch Finset
open scoped Classical

abbrev Pool (T : Type) (b : ℕ) := {c : Finset (Finset T) // c.card ≤ b}

instance (T : Type) (b : ℕ) : Nonempty (Pool T b) := ⟨⟨∅,by simp⟩⟩

def slots (r : ℕ) := Fintype.card (Masks r) ^ 2

variable {T : Type} [Fintype T] [Fast.Code T] {G : Type} [AddCommGroup G] [Fintype G] [Fast.Code G] {k : ℕ}
  (t : Finset T) (z : G)
  (C : Finset (Finset T))

theorem reduced (bound : C.card ≤ max (Fintype.card G ^ 2) (k+1)) :
    (deleteRound (fun _ => z) t C).card ≤ max (Fintype.card G ^ 2) k := by
  unfold deleteRound
  split
  next big =>
    let c := single (G:=G) C
    have hz : z ∈ C.image (value c) := by rw [full _ big]; exact mem_univ _
    obtain ⟨b,hb,e⟩ := mem_image.mp hz
    have down : (C.filter (fun b => z ≠ value c b)).card < C.card := by
      apply card_lt_card
      exact ⟨filter_subset _ _,fun h => (mem_filter.mp (h hb)).2 e.symm⟩
    change (C.filter (fun b => z ≠ value c b)).card ≤ _
    omega
  next h => exact (Nat.le_of_not_ge h).trans (le_max_left ..)

theorem survives {y : Finset T} (here : y ∩ t ∈ C)
    (wrong : z ≠ value (limit t (single C)) y) :
    y ∩ t ∈ deleteRound (fun _ => z) t C := by
  rw [read_prefix] at wrong
  unfold deleteRound
  split
  · exact mem_filter.mpr ⟨here,wrong⟩
  exact here

end Knowing.Hash

namespace Knowing.Fast
open Blocks Hash Batch Finset
open scoped Classical

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  {r : I → ℕ} {cert : Bool} {p : I → Prop} {U : ∀ i, Finset (T i) → Prop}

abbrev Columns (T : I → Type) (r : I → ℕ) := fun i => T i → Masks (r i)

def Excludes (cert : Bool) (e : I → Word) (p : I → Prop) {T : I → Type}
    [∀ i, Code (T i)] [∀ i, Fintype (T i)] (U : ∀ i, Finset (T i) → Prop) (r : I → ℕ) :=
  Can cert (extra e (Columns T r)) (fun x => p x.1)
    (fun x z => ∀ y, U x.1 y → z ≠ Hash.value x.2 y)

theorem Excludes.pull {J : Type} {d : J → Word} (h : Excludes cert e p U r)
    (f : J → I) (a : E d (fun j => e (f j))) :
    Excludes cert d (fun j => p (f j)) (fun j => U (f j)) (fun j => r (f j)) := by
  let D := fun j => T (f j) → Masks (r (f j))
  exact Can.pull h (fun x : Sigma D => ⟨f x.1,x.2⟩) (((a.up D).pair (inner d D)).write)

theorem Excludes.drop (h : Excludes cert e p U r)
    (d : Small e T) (m : E e r) (g : Small e (fun i => Masks (r i)))
    {t : ∀ i, Finset (T i)} {C : ∀ i, Finset (Finset (T i))} {b : I → ℕ}
    (ht : E e t) (hc : E e C) (size : ∀ i, (C i).card ≤ max (slots (r i)) (b i+1)) :
    Can cert e p (A:=fun i => Pool (T i) (max (slots (r i)) (b i)))
      (fun i a => ∀ y, U i y → y ∩ t i ∈ C i → y ∩ t i ∈ a.val) := by
  have arg := d.limit m ht (d.singleHash m g hc)
  let key := fun i => Hash.limit (t i) (Hash.single (G:=Masks (r i)) (C i))
  have reply := Can.pull h (fun i => ⟨i,key i⟩) ((input e).pair arg).write
  let G := fun i => Masks (r i)
  let next := fun i (z : G i) =>
    (⟨_,reduced (t i) z (C i) (size i)⟩ : Pool (T i) (max (slots (r i)) (b i)))
  have base : Point (extra e G) (fun x => (fun _ : Columns T r x.1 => x.2)) :=
    (inner e G).up _
  have time : Point e next := base.deleteRound (d.sets.up G) (m.up G)
    (g.sets.up G) (ht.up G) (hc.up G)
  exact reply.map time (fun i z ok y u a => survives _ _ _ a (ok y u))

end Knowing.Fast
