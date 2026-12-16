import Knowing.MasksCost

/-! # Preparing collision requests and computing the charge of a column -/

noncomputable section
namespace Knowing.Fast
open Blocks Finset Batch
open scoped Classical

instance : Code Unit := ⟨fun _ => [],by intro a b _; exact Subsingleton.elim ..⟩

instance {A B : Type} [Code A] [Code B] : Code (Σ _ : A, B) where
  put z := put (z.1,z.2)
  inj := by
    rintro ⟨a,b⟩ ⟨u,v⟩ eq
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Code.inj eq)
    rfl

variable {I : Type} {e : I → Word} {T L : I → Type} [∀ i, Code (T i)] [∀ i, Code (L i)]
  {s : ∀ i, Finset (L i)} {a : ∀ i, T i}

theorem E.components {x : ∀ i, Σ _ : L i, T i} (h : E e x) :
    E e (fun i => ((x i).1,(x i).2)) := h

theorem E.sigma (h : E e s) {f : ∀ i, L i → Finset (T i)}
    (k : E (inside e s) (fun x => f x.1 x.2.val)) :
    E e (fun i => (s i).sigma (f i)) := by
  let g := fun i (l : L i) (t : T i) => (⟨l,t⟩ : Σ _ : L i, T i)
  let u := fun x : Σ i, ↥(s i) => f x.1 x.2.val
  have m := h.biUnion (f:=fun i l => (f i l).image (g i l))
    (k.image (f:=fun x t => g x.1 x.2.val t)
      (show E (inside (inside e s) u) (fun z => g z.1.1 z.1.2.val z.2.val) from
        ((item e s).over u).pair (item _ _)))
  exact m.congr fun _ => by ext ⟨a,b⟩; simp [g]

theorem E.erase [∀ i, DecidableEq (T i)] {u : ∀ i, Finset (T i)}
    (h : E e u) (k : E e a) : E e (fun i => (u i).erase (a i)) :=
  (h.diff k.one).congr fun _ => by ext; simp [and_comm]

abbrev Request (L T : Type) := Σ _ : L, Finset T × Finset T

variable {r : I → ℕ} {R : ∀ i, Finset (Request (L i) (T i))}
  {z : ∀ i, Request (L i) (T i)}

theorem E.same (h : E e a) (k : E e z) :
    Test e (fun i => Hash.same (fun j => j.2.1) (fun j => j.2.2) (a i) (z i)) :=
  (k.components.snd.fst.mem h).equiv (k.components.snd.snd.mem h)

theorem E.bad [∀ i, Fintype (T i)] {c : ∀ i, T i → Masks (r i)}
    (h : E e r) (hc : E e c) (ha : E e a) (k : E e z) :
    E e (fun i => Hash.bad (c i) (fun j => j.2.1) (fun j => j.2.2) (a i) (z i)) := by
  have x := k.components.snd.fst
  have y := k.components.snd.snd
  have u := h.label hc (x.erase ha)
  have v := h.label hc (y.erase ha)
  exact (x.mem ha).choose (h.maskSub v u) (h.maskSub u v)



theorem Small.rare {G : I → Type} [∀ i, Code (G i)]
    [∀ i, AddCommGroup (G i)] [∀ i, Fintype (G i)]
    {f : ∀ i, L i → G i} (d : Small e G) (h : E e s)
    (k : E (inside e s) (fun x => f x.1 x.2.val)) :
    E e (fun i => Hash.choose (s i) (f i)) := by
  let B := fun i => (univ : Finset (G i))
  let U := fun x : Σ i, ↥(B i) => s x.1
  have val := k.pull (fun y : Σ x, ↥(U x) => ⟨y.1.1,y.2⟩)
    (((outer e (fun i => ↥(B i))).over U).pair (item _ _)).write
  have count := ((h.over B).filter (p:=fun x j => f x.1 j = x.2.val)
    (val.eq ((item _ _).over _))).card
  exact d.sets.argmin (fun _ => univ_nonempty)
    (f:=fun i g => ((s i).filter (fun j => f i j = g)).card) count

theorem E.pickColumn [∀ i, Fintype (T i)] {c : ∀ i, T i → Masks (r i)}
    (h : E e r) (hr : Small e (fun i => Masks (r i))) (hc : E e c) (ha : E e a)
    (req : E e R) :
    E e (fun i => Hash.choose
      ((R i).filter (fun j => ¬ Hash.same (fun p => p.2.1) (fun p => p.2.2) (a i) j))
      (Hash.bad (c i) (fun p => p.2.1) (fun p => p.2.2) (a i))) := by
  let F := fun i (j : Request (L i) (T i)) =>
    ¬ Hash.same (fun p => p.2.1) (fun p => p.2.2) (a i) j
  have active := req.filter (p:=F) ((ha.over R).same (item e R)).not
  let U := fun i => (R i).filter (F i)
  let f := fun i => Hash.bad (c i) (fun j : Request (L i) (T i) => j.2.1) (fun j => j.2.2) (a i)
  exact hr.rare (f:=f) active ((h.over U).bad (hc.over U) (ha.over U) (item _ _))

theorem Small.update [∀ i, Fintype (T i)] [∀ i, DecidableEq (T i)]
    {c : ∀ i, T i → L i} {g : ∀ i, L i} (d : Small e T)
    (hc : E e c) (ha : E e a) (hg : E e g) :
    E e (fun i => Function.update (c i) (a i) (g i)) := by
  apply d.tabulate
  apply (((inner e T).eq (ha.up T)).choose (hg.up T) ((hc.up T).apply (inner e T))).congr
  intro x
  by_cases u : x.2 = a x.1 <;> simp [u]

theorem Small.oneColumn [∀ i, Fintype (T i)]
    {c : ∀ i, T i → Masks (r i)}
    (d : Small e T) (h : E e r) (hr : Small e (fun i => Masks (r i)))
    (hc : E e c) (ha : E e a) (req : E e R) :
    E e (fun i => Function.update (c i) (a i) (Hash.choose
      ((R i).filter (fun j => ¬ Hash.same (fun p => p.2.1) (fun p => p.2.2) (a i) j))
      (Hash.bad (c i) (fun p => p.2.1) (fun p => p.2.2) (a i)))) :=
  d.update hc ha (h.pickColumn hr hc ha req)

end Knowing.Fast
