import Knowing.CertifiedProposals

/-!
# Only polynomially many counts and levels are consulted

Complete a partial table arbitrarily on unasked pairs. We may therefore
use the same proof of preservation as for a function defined everywhere.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset Knowing.Shrink
open scoped Classical

def consulted (k r : ℕ) :=
  (insert (univ : Bits k) (levels k)) ×ˢ range (2*2^(r+1)+1)

section
variable {k r d : ℕ} {L M : Lists (k+1)} (F : Bits (k+1) → Bool)

theorem sameDecision (room : (k+1)*d ≤ 2^r)
    (same : ∀ p ∈ consulted (k+1) r, lookup L p = lookup M p) :
    reduceOnce F L room = reduceOnce F M room := by
  have eq (t) (h : t ∈ insert (univ : Bits (k+1)) (levels (k+1))) :
      proposals L (2^(r+1)) t = proposals M (2^(r+1)) t :=
    biUnion_congr rfl (fun a ha => same (t,a) (mem_product.mpr ⟨h,ha⟩))
  have dir : direct F L r = direct F M r := by
    unfold direct trials
    rw [eq _ (mem_insert_self ..)]
  have grp (t) (h : t ∈ levels (k+1)) : groups L (r+1) t = groups M (r+1) t := by
    unfold groups
    rw [eq _ (mem_insert_of_mem h)]
  have fits : Fits L r d = Fits M r d := by
    unfold Fits
    apply propext
    exact forall_congr' (fun t => forall_congr' fun h => by rw [grp t h])
  have act : maps L r d = maps M r d := by
    apply biUnion_congr rfl
    intro t ht
    have ids : (⟨groups L (r+1) t,well _ _ _⟩ : {s : Groups (k+1) // Valid (r+1) t s}) =
        ⟨groups M (r+1) t,well _ _ _⟩ := Subtype.ext (grp t ht)
    exact congrArg (fun x : {s : Groups (k+1) // Valid (r+1) t s} =>
      cover t d x.val x.property) ids
  have branch : chooseMap L room = chooseMap M room := by
    unfold chooseMap
    split
    next h =>
      have some : (maps M r d).Nonempty := act ▸ h
      rw [dite_eq_left some]
      apply congrArg Stage.next
      apply Code.inj
      change put (maps L r d) = put (maps M r d)
      rw [act]
    next h =>
      have none : ¬(maps M r d).Nonempty := act ▸ h
      rw [dite_eq_right none]
  unfold reduceOnce
  rw [dir,fits,branch]

theorem checkedDecision (room : (k+1)*d ≤ 2^r)
    (ok : ∀ p ∈ consulted (k+1) r, (active (solutions F) p.1).card = p.2 →
      active (solutions F) p.1 ∈ lookup L p) :
    (reduceOnce F L room).holds (afterMenu F) ↔ feasible F := by
  let M := fun t a => if (t,a) ∈ consulted (k+1) r then L t a else {active (solutions F) t}
  have good : Correct (solutions F) M := by
    intro t
    unfold M
    split
    · next h => exact ok _ h rfl
    exact mem_singleton_self _
  have same : ∀ p ∈ consulted (k+1) r, lookup L p = lookup M p := by
    rintro ⟨t,a⟩ yes
    exact (ite_eq_left yes).symm
  rw [sameDecision F room same]
  exact once_correct _ _ room good

end

variable {I : Type} {e : I → Word} {k r : I → ℕ}
  {T : I → Type} [∀ i, Code (T i)] {s : ∀ i, Finset (T i)}

theorem E.members (h : E e s) : Small e (fun i => ↥(s i)) := by
  let n := fun i => (s i).card
  let u := fun i => (univ : Finset (Fin (n i)))
  have a := (h.over u).number (fun _ => rfl) (item _ _)
  have b := h.card.finset.image (f:=fun i => numbering (s i) rfl) (a.transport (fun _ => rfl))
  apply b.congr
  intro i
  ext x
  exact iff_of_true (by obtain ⟨j,rfl⟩ := (numbering (s i) rfl).surjective x
                        exact mem_image_of_mem _ (mem_univ _)) (mem_univ x)

theorem E.consulted (hk : E e k) (hB : E e (fun i => 2^r i)) :
    E e (fun i => Fast.consulted (k i) (r i)) :=
  (hk.levels.insert hk.finset).product ((fixed 2).mul hB.nextPower).succ.range

def answerTable {k r : ℕ} (a : ↥(consulted k r) → Groups k) : Lists k :=
  fun t n => if h : (t,n) ∈ consulted k r then a ⟨(t,n),h⟩ else ∅

theorem tableCost (hk : E e k) (hB : E e (fun i => 2^r i))
    {f : ∀ i, ↥(consulted (k i) (r i)) → Groups (k i)} (hf : E e f) :
    Point e (fun i => lookup (answerTable (f i))) := by
  let D := fun i => requests (k i)
  let p := fun x : Sigma D => x.2 ∈ consulted (k x.1) (r x.1)
  have a := inner e D
  have good := ((hk.consulted hB).up D).mem a
  apply good.branch
  · exact ((hf.up D).on p).apply ((a.on p).onSet (fun x => x.property))
  exact empty

end Knowing.Fast
