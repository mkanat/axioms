import Knowing.Outputs
import Knowing.Canonical

/-!
# A verifier for a set of projected solutions

The certificate is just one matrix of full assignments. Rows may come
in any order. Extract their projections, remove duplicates and sort,
then check the proposed count before accepting the output.
-/

noncomputable section
namespace Knowing.Shrink
open Hash Finset Batch
open scoped Classical

variable {k a : ℕ}

theorem project_witness (S : Prefixes k) (t : Bits k) (x : StringOf a k) :
    Project S t a x ↔ ∃ y : StringOf a k, decode y ⊆ S ∧
      ∃ h : (active (decode y) t).card = a, x = canonical (active (decode y) t) h := by
  constructor
  · rintro ⟨s,h,rfl,valid⟩
    let e := Fast.numbering s h
    choose f hf eq using fun i => valid (e i).val (e i).property
    let y : StringOf a k := univ.filter (fun p => p.2 ∈ f p.1)
    have r (i : Fin a) : row y i = f i := by ext; simp [row,y]
    have same : active (decode y) t = s := by
      ext v
      simp only [active,decode,image_image,mem_image,mem_univ,true_and,Function.comp_apply,r,eq]
      constructor
      · rintro ⟨i,rfl⟩
        exact (e i).property
      exact fun hv => ⟨e.symm ⟨v,hv⟩,by simp⟩
    refine ⟨y,?_,by rw [same]; exact ⟨h,rfl⟩⟩
    intro v hv
    obtain ⟨i,_,rfl⟩ := mem_image.mp hv
    rw [r]
    exact hf i
  rintro ⟨y,sub,h,rfl⟩
  refine ⟨_,h,rfl,fun p hp => ?_⟩
  obtain ⟨v,hv,rfl⟩ := mem_image.mp hp
  exact ⟨v,sub hv,rfl⟩

def proposed (a : ℕ) (s : Prefixes k) : StringOf a k :=
  if h : s.card = a then canonical s h else ∅

end Knowing.Shrink

namespace Knowing.Fast
open Blocks Hash Finset Batch Knowing.Shrink
open scoped Classical

variable {I : Type} {e : I → Word} {k a : I → ℕ} {t : ∀ i, Bits (k i)}
  {x : ∀ i, StringOf (a i) (k i)} {s : ∀ i, Prefixes (k i)}

theorem coordinates (ha : E e a) (hk : E e k) :
    Small e (fun i => Coordinates (a i) (k i)) :=
  Small.pair (T:=fun i => Fin (a i)) (U:=fun i => Fin (k i)) ha.finset hk.finset

theorem E.row {b : ∀ i, Fin (a i)} (hk : E e k) (hx : E e x) (hb : E e b) :
    E e (fun i => Shrink.row (x i) (b i)) := by
  let d := fun i => (univ : Finset (Fin (k i)))
  exact hk.finset.filter (p:=fun i j => (b i,j) ∈ x i)
    ((hx.over d).mem ((hb.over d).pair (item _ _)))

theorem E.decode (ha : E e a) (hk : E e k) (hx : E e x) :
    E e (fun i => Shrink.decode (x i)) :=
  ha.finset.image (f:=fun i => Shrink.row (x i))
    ((hk.over _).row (hx.over _) (item _ _))

theorem E.active (hs : E e s) (ht : E e t) :
    E e (fun i => Shrink.active (s i) (t i)) :=
  hs.image (f:=fun i v => v ∩ t i) ((item _ _).inter (ht.over s))

theorem E.canonical (ha : E e a) (hk : E e k) (hs : E e s)
    (same : ∀ i, (s i).card = a i) :
    E e (fun i => Shrink.canonical (s i) (same i)) := by
  have d := coordinates ha hk
  let u := fun i => (univ : Finset (Coordinates (a i) (k i)))
  have p := item e u
  exact d.sets.filter (p:=fun i z => z.2 ∈ (numbering (s i) (same i) z.1).val)
    (((hs.over u).number (fun _ => same _) p.fst).mem p.snd)


theorem E.proposed (ha : E e a) (hk : E e k) (hs : E e s) :
    E e (fun i => Shrink.proposed (a i) (s i)) := by
  let ok := fun i => (s i).card = a i
  apply (hs.card.eq ha).cases
  · have y := (ha.on ok).canonical (hk.on ok) (hs.on ok) (fun i => i.property)
    exact y.congr (fun i => (dite_eq_left i.property).symm)
  exact empty.congr fun i => by simp [Shrink.proposed,i.property]

def solutions {k : ℕ} (v : Bits k → Bool) : Prefixes k := univ.filter fun t => v t

@[simp] theorem mem_solutions {k : ℕ} {v : Bits k → Bool} {a : Bits k} :
    a ∈ solutions v ↔ v a = true := by simp [solutions]

variable {v : ∀ i, Bits (k i) → Bool}

theorem Point.proposals (ev : Point e v) (comp : ListsOutputs)
    (ha : E e a) (hk : E e k) (ht : E e t) :
    ∃ L : ∀ i, Groups (k i), E e L ∧
      ∀ i, (Shrink.active (solutions (v i)) (t i)).card = a i →
        Shrink.active (solutions (v i)) (t i) ∈ L i := by
  let U := fun i => StringOf (a i) (k i)
  have rows := (ha.up U).decode (hk.up U) (inner e U)
  have good := rows.forall_mem (p:=fun x b => b ∈ solutions (v x.1))
    ((((ev.up U).over _).eval (item _ _)).test.iff fun _ => mem_solutions.symm)
  have proj := rows.active (ht.up U)
  let set := fun i (w : U i) => Shrink.active (Shrink.decode w) (t i)
  let check := fun i (w : U i) => decide ((∀ b ∈ Shrink.decode w, b ∈ solutions (v i)) ∧
    (set i w).card = a i)
  let read := fun i (w : U i) => Shrink.proposed (a i) (set i w)
  obtain ⟨F,fast,ok⟩ := comp (coordinates ha hk) (coordinates ha hk) check read
    (good.and (proj.card.eq (ha.up U))).decide ((ha.up U).proposed (hk.up U) proj)
  have spec (i : I) (z : U i) :
      (∃ w, check i w = true ∧ read i w = z) ↔ Project (solutions (v i)) (t i) (a i) z := by
    rw [project_witness]
    simp only [check,decide_eq_true_eq]
    constructor
    · rintro ⟨w,⟨all,eq⟩,rfl⟩
      exact ⟨w,fun _ h => all _ h,eq,dite_eq_left eq⟩
    rintro ⟨w,all,eq,rfl⟩
    exact ⟨w,⟨fun _ h => all h,eq⟩,dite_eq_left eq⟩
  have out := fast.image (f:=fun _ => Shrink.decode)
    ((ha.over F).decode (hk.over F) (item _ _))
  exact ⟨_,out,fun i h => mem_image.mpr ⟨_,ok i _ (fun z => (spec i z).trans (Shrink.unique _ _ h z)),decoded _ h⟩⟩

abbrev requests (k : ℕ) := Bits k × ℕ

def lookup {k : ℕ} (f : Lists k) (p : requests k) := f p.1 p.2

theorem Point.listing (ev : Point e v) (comp : ListsOutputs) (hk : E e k) :
    ∃ L : ∀ i, Lists (k i), Point e (fun i => lookup (L i)) ∧
      ∀ i, Correct (solutions (v i)) (L i) := by
  let D := fun i => requests (k i)
  have data := inner e D
  obtain ⟨L,fast,ok⟩ := (ev.up D).proposals comp data.snd (hk.up D) data.fst
  exact ⟨fun i t a => L ⟨i,t,a⟩,fast,fun i t => ok ⟨i,t,_⟩ rfl⟩

end Knowing.Fast
