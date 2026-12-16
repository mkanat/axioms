import Knowing.ProbeRounds
import Knowing.LabelColumns
import Knowing.CertificateRows

/-! # Guessing nested tables and verifying all calls on binary tapes -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {V W : Type} {e : V → Word} {u : W → Word} {T A B : V → Type}
    [∀ i, Code (T i)] [∀ i, Code (A i)] [∀ i, Code (B i)]

/-- A total reader. Every entry of the indicated type has some short description. -/
def Readable (e : V → Word) (A : V → Type) [∀ i, Code (A i)] :=
  ∃ (f : ∀ i, Word → A i) (b : V → ℕ), Point e f ∧ Sized e b ∧
    ∀ i (a : A i), ∃ w, Budget true (b i) w ∧ f i w = a

theorem Readable.pull (h : Readable e A) (j : W → V) (cost : E u (fun i => e (j i))) :
    Readable u (fun i => A (j i)) := by
  obtain ⟨f,b,r,⟨p,le⟩,all⟩ := h
  obtain ⟨q,bound⟩ := cost.length_bound
  refine ⟨_,_,r.pull j cost,show Sized u (fun i => b (j i)) from ⟨p.comp q,?_⟩,
    fun i => all (j i)⟩
  intro i
  rw [Polynomial.eval_comp]
  exact (le _).trans (p.monotone_eval_nat (bound i))

theorem Readable.up (h : Readable e A) (B : V → Type) [∀ i, Code (B i)] :
    Readable (extra e B) (fun x => A x.1) := h.pull Sigma.fst (outer e B)

theorem Readable.sizes (h : Readable e A) :
    ∃ b, Sized e b ∧ ∀ i (a : A i), (put a).length ≤ b i := by
  obtain ⟨f,b,r,sz,all⟩ := h
  obtain ⟨p,le⟩ := r.write.length_bound
  obtain ⟨q,cover⟩ := (sized_input e).duo sz
  refine ⟨_,⟨p.comp q,fun _ => le_rfl⟩,fun i a => ?_⟩
  obtain ⟨w,⟨short,_⟩,rfl⟩ := all i a
  apply (le ⟨i,w⟩).trans
  rw [Polynomial.eval_comp]
  apply p.monotone_eval_nat
  apply le_trans _ (cover i)
  change (put (e i,w)).length ≤ _
  rw [pair_length]
  change 6*(e i).length + 3*w.length+1 ≤ 6*(e i).length+3*b i+1
  omega

theorem Readable.pair (x : Readable e A) (y : Readable e B) :
    Readable e (fun i => A i × B i) := by
  obtain ⟨f,b,v,len,onto⟩ := x
  obtain ⟨g,c,w,sz,all⟩ := y
  obtain ⟨read,fast,correct⟩ := packet_reader
  let argument := inner e (Proofs V)
  have left := (v.up (Proofs V)).eval (fast argument (fixed 0))
  have right := (w.up (Proofs V)).eval (fast argument (fixed 1))
  refine ⟨fun i a => (f i (read a 0),g i (read a 1)),_,left.pair right,
    (constSized 2).cells (len.add sz),?_⟩
  intro i z
  obtain ⟨l,hl,el⟩ := onto i z.1
  obtain ⟨r,hr,er⟩ := all i z.2
  have fit (j : Fin 2) : Budget true (b i + c i) (![l,r] j) := by
    refine ⟨?_,by simp⟩
    fin_cases j
    · exact hl.1.trans (Nat.le_add_right ..)
    exact hr.1.trans (Nat.le_add_left ..)
  refine ⟨_,packets_size fit,?_⟩
  exact Prod.ext ((congrArg (f i) (correct fit 0)).trans el)
    ((congrArg (g i) (correct fit 1)).trans er)

theorem Readable.table [∀ i, Fintype (T i)] (x : Readable e A) (keys : Small e T) :
    Readable e (fun i => T i → A i) := by
  obtain ⟨f,b,cost,size,onto⟩ := x
  obtain ⟨g,fast,correct⟩ := packet_reader
  let slot := fun i (w : Word) (j : T i) => g w ((orderAll (T i)).symm j).val
  let out := fun i (w : Word) (j : T i) => f i (slot i w j)
  let W := Proofs V
  let D := fun x : Sigma W => T x.1
  have d : Small (extra e W) D := keys.sets.up _
  have ext : Small (extra (extra e W) D) (fun x => T x.1.1) := d.sets.up D
  have arg := fast ((inner e W).up D) (ext.indexOf (inner _ _)).val
  refine ⟨out,_,d.tabulate (((cost.up W).up D).eval arg),keys.card.bound.cells size,?_⟩
  intro i h
  choose z short ok using fun j : T i => onto i (h j)
  have bound (k) := short (orderAll (T i) k)
  refine ⟨_,packets_size (v:=fun k => z (orderAll (T i) k)) bound,?_⟩
  funext j
  unfold out slot
  rw [correct (v:=fun k => z (orderAll (T i) k)) bound,Equiv.apply_symm_apply]
  exact ok _

theorem bitReader : Readable e (fun _ => Bool) := by
  have h := inner e (Proofs V)
  exact ⟨fun _ w => w.getD 0 false,_,h.bit (fixed 0),constSized 1,fun _ v =>
    ⟨[v],⟨by simp,by simp⟩,rfl⟩⟩

theorem treeReader [∀ i, Fintype (A i)] [∀ i, Fintype (B i)]
    (x : Readable e T) (j : Small e A) (z : Small e B) (d : ℕ) :
    Readable e (fun i => Tree (A i) (B i) (T i) d) := by
  induction d with
  | zero => exact x
  | succ n ih => exact ih.table (j.pair z)

end Knowing.RoundProof
