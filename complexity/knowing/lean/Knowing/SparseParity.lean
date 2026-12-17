import Knowing.ParityPrinter

/-! # Eliminating a sparse parity oracle with many possible addresses -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Fast Blocks Batch Hash
open Computability ComplexityTheory

variable {L : Limits} {D : Word → Bool}

theorem adjusted {m j : ℕ} {w : Requests m} {y : Masks m}
    {z : Word → Bool} {f : Printer} {a : ℕ → Finset Word}
    (size : ∀ n, (a n).card ≤ L.k n)
    (ans : ∀ i, y i + z (w i) = evaluate (f (w i)) (a (w i).length)) :
    FitsOn (f ∘ w) (bucket w j) (L.k j) (y + z ∘ w) := by
  refine ⟨a j,size j,fun i hi => ?_⟩
  have eq := ans i
  rw [show (w i).length = j from (mem_filter.mp hi).2] at eq
  exact eq

theorem excludes {A₀ : Word → Bool} (h : Via L D)
    (hard : PolyTimeManyOneReducible raw raw (language A₀) (language D)) :
    ¬ AcceptsSmallBias A₀ := by
  obtain ⟨g,cost,eq⟩ := hard
  have fast : E raw g := ⟨g,cost,fun _ => rfl⟩
  obtain ⟨n,len,bound⟩ := fast.maxLength
  obtain ⟨p,clock,cap⟩ := L.cap
  let m := fun i => (n i+1)*p (n i)
  have hm : E unary m := len.succ.mul (clock.pull _ len.write)
  obtain ⟨f,hf,z,hz,a,size,width,ans⟩ := h
  let B := fun i => Requests (m i) × Masks (m i)
  let A : ∀ i, B i → Bool := fun i x => screen L (n i) f z (g ∘ x.1) x.2
  have time : Point unary A := by
    let t := fun x : Sigma B => m x.1
    have w := ((inner unary B).fst.ix t).apply (atIndex _ _)
    have read := functions (g:=fun x : Sigma B => g ∘ x.2.1) (hm.up B) (fast.pull _ w)
    exact screen_time L (hm.up B) (len.up B) hf hz read (inner unary B).snd
  have yes : Passes A₀ A := by
    intro i q le
    have valid : ∀ j, ((g ∘ q) j).length ≤ n i := fun j => bound i _ (le j)
    have ok := setting L (q:=g ∘ q) (cap (n i)) width valid (le_refl (m i))
    have truth (x) : A₀ x + z (g x) = evaluate (f (g x)) (a (g x).length) := by
      have same : A₀ x = D (g x) := Bool.eq_iff_iff.mpr (eq x)
      rw [same,ans]
    have okY := adjusted (L:=L) (w:=g ∘ q) (y:=A₀ ∘ q) (z:=z) (f:=f)
      (j:=busiest (g ∘ q) (n i)) size (fun u => truth (q u))
    dsimp only [A,screen]
    exact fits ok okY
  intro different
  obtain ⟨t,_,pos,X,_,bias,all⟩ := different _ _ hm (fixed 2)
  obtain ⟨i,_,q,le,accept⟩ := all A time yes 0
  have valid : ∀ j, (g (q j)).length ≤ n i := fun j => bound i _ (le j)
  have ok := setting L (q:=g ∘ q) (cap (n i)) width valid (le_refl (m i))
  obtain ⟨j,no⟩ := reject (J:=Fin (t i)) (by simpa using pos i) (bias i) ok (z ∘ (g ∘ q))
  have impossible := accept j
  dsimp only [A,screen] at impossible
  exact Bool.false_ne_true (no.symm.trans impossible)

theorem collapse (h : Via L D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP :=
  Classical.byContradiction fun diff => excludes h hard (accepted_iff.mpr diff)

theorem easy (h : D ∈ P) (L : Limits) : Via L D := by
  refine ⟨fun _ => ∅,fixed ∅,D,(input raw).runBool h,fun _ => ∅,
    fun _ => by simp,fun _ => by simp,fun x => ?_⟩
  simp [evaluate,BooleanRing.add_self]

theorem complete_iff (c : IsNPComplete raw (language D)) (L : Limits) :
    Via L D ↔ P = NP :=
  ⟨fun h => collapse h (c.2 _ Book.complete.1),
    fun same => easy (same.symm ▸ (np_iff D).mpr c.1) L⟩

theorem sat_iff (L : Limits) : Via L FormulaSAT.sat ↔ P = NP :=
  complete_iff Tape.formula.complete L

end Knowing.SparseParity
