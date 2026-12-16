import Knowing.Comparator

/-!
# Batching the parity questions

Compile a single parity question first. It does not mention the arity.
A polynomial bound uniform in the mask then determines a logarithmic
batch size. This order avoids a circular bound on the query lengths.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Finset Batch
open scoped Classical

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]

theorem Sized.uniform {n : Sigma T → ℕ}
    (h : Sized (extra e T) n) {b : I → ℕ} (size : Sized e b)
    (le : ∀ i (x : T i), (put x).length ≤ b i) :
    ∃ u, E e u ∧ ∀ i x, n ⟨i,x⟩ ≤ u i := by
  obtain ⟨p,hp⟩ := h
  obtain ⟨q,hq⟩ := (sized_input e).duo size
  have ok : Sized e (fun i => (p.comp q).eval (e i).length) := ⟨_,fun _ => le_rfl⟩
  obtain ⟨u,time,bound⟩ := ok.majorant
  refine ⟨u,time,fun i x => (hp _).trans (le_trans ?_ (bound i))⟩
  rw [Polynomial.eval_comp]
  apply p.monotone_eval_nat
  apply le_trans _ (hq i)
  change (put (e i,x)).length ≤ _
  rw [pair_length]
  change 6*(e i).length + 3*(put x).length + 1 ≤ 6*(e i).length + 3*b i+1
  have := le i x
  omega

variable [∀ i, Fintype (T i)] {m : I → ℕ}

theorem Small.maskBound (d : Small e T) :
    ∃ b, Sized e b ∧ ∀ i (q : T i → Bool), (put q).length ≤ b i :=
  d.tableBound (U:=fun _ => Bool) (fixed univ)

theorem Small.column (d : Small e T) {c : ∀ i, T i → Masks (m i)}
    {j : ∀ i, Fin (m i)} (hc : E e c) (hj : E e j) :
    E e (fun i a => c i a (j i)) :=
  d.tabulate (((hc.up T).apply (inner e T)).apply (hj.up T))

theorem Small.batch (d : Small e T) (comp : ComparableSAT)
    {p : ∀ i, (T i → Bool) → Prop}
    (np : NPTest (extra e (fun i => T i → Bool)) (fun x => p x.1 x.2)) :
    ∃ m : I → ℕ, E e m ∧ Small e (fun i => Masks (m i)) ∧
      ∃ R : ∀ i, Hash.Reply (T i) (Masks (m i)), Point e R ∧
        ∀ i c, R i c ≠ fun j => decide (p i (fun a => c a j)) := by
  obtain ⟨k,hk,f,time,ok⟩ := comp
  obtain ⟨q,hq,truth⟩ := np.compile
  obtain ⟨_,size,le⟩ := d.maskBound
  obtain ⟨n,hn,all⟩ := hq.length_bound.uniform size le
  let m := fun i => Nat.clog 2 ((n i+2)^k)
  have large := (hn.add (fixed 2)).pow_const k
  have hm : E e m := large.clog
  refine ⟨m,hm,hm.masks large.round.bound,?_⟩
  let D := fun i => T i → Masks (m i)
  let count := fun x : Sigma D => m x.1
  let J := Σ x, Fin (count x)
  let t := indexed (extra e D) count
  let arg := fun y : J => (⟨y.1.1,fun a => y.1.2 a y.2⟩ : Σ i, T i → Bool)
  have dom : Small t (fun y => T y.1.1) := (d.sets.up D).ix count
  have u := dom.column ((inner e D).ix count) (atIndex _ _)
  have rows := hq.pull arg (((outer e D).ix count).pair u).write
  obtain ⟨a,compute,wrong⟩ := comparator_batch
    (q:=fun x j => q (arg ⟨x,j⟩)) time ok (hm.up D) rows
    (fun x => (Nat.lt_clog_iff_pow_lt (by decide)).mpr
      (by rw [pow_zero]; exact one_lt_pow₀ (by omega) hk.ne'))
    (fun x j => le_trans (Nat.pow_le_pow_left (Nat.add_le_add_right
      (all x.1 (arg ⟨x,j⟩).2) 2) k) (Nat.le_pow_clog (by decide) _))
  refine ⟨fun i c => a ⟨i,c⟩,compute,fun i c eq => wrong ⟨i,c⟩ ?_⟩
  refine eq.trans (funext fun j => Bool.eq_iff_iff.mpr ?_)
  rw [decide_eq_true_eq]
  exact (truth (arg ⟨⟨i,c⟩,j⟩)).symm


/-- For a unique projected output, listing works even when there are
many certificates for that output. The time bound is unconditional
once the comparator is given. -/
theorem Small.list_unique (d : Small e T) (comp : ComparableSAT)
    {S : ∀ i, Finset (T i) → Prop}
    (np : NPTest (extra e (fun i => T i → Bool))
      (fun x => ∃ a, S x.1 a ∧ parity a x.2 = true)) :
    ∃ L : ∀ i, Finset (Finset (T i)), E e L ∧
      ∀ i y, (∀ a, S i a ↔ a = y) → y ∈ L i := by
  obtain ⟨m,hm,hr,R,fast,wrong⟩ := d.batch comp
    (p:=fun i q => ∃ a, S i a ∧ parity a q = true) np
  refine ⟨fun i => Hash.outputs (R i),fast.shortlist d hm hr,fun i y unique => ?_⟩
  apply (Hash.shortlist _).2
  intro c eq
  apply wrong i c
  rw [eq]
  funext j
  rw [Hash.queries]
  exact Bool.eq_iff_iff.mpr (by simp [unique])

end Knowing.Fast
