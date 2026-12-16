import Knowing.Registers

/-! # Supplying a bounded index to a polynomial-time procedure -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

variable {I : Type} {e : I → Word} {A : I → Type} [∀ i, Code (A i)]
  {a : ∀ i, A i} {p : I → Prop} {n : I → ℕ}

def extra (e : I → Word) (B : I → Type) [∀ i, Code (B i)] (x : Sigma B) : Word :=
  paired (e x.1,put x.2)

theorem outer (e : I → Word) (B : I → Type) [∀ i, Code (B i)] :
    E (extra e B) (fun x => e x.1) :=
  ⟨_,leftP,fun _ => left_spec _ _⟩

theorem inner (e : I → Word) (B : I → Type) [∀ i, Code (B i)] :
    E (extra e B) (fun x => x.2) :=
  ⟨_,rightP,fun _ => right_spec _ _⟩

theorem E.up (h : E e a) (B : I → Type) [∀ i, Code (B i)] :
    E (extra e B) (fun x => a x.1) := h.pull _ (outer _ _)

theorem Test.up (h : Test e p) (B : I → Type) [∀ i, Code (B i)] :
    Test (extra e B) (fun x => p x.1) := h.pull _ (outer _ _)

abbrev indexed (e : I → Word) (n : I → ℕ) := extra e (fun i => Fin (n i))

theorem E.ix (h : E e a) (n : I → ℕ) :
    E (indexed e n) (fun x => a x.1) := h.up _

theorem atIndex (e : I → Word) (n : I → ℕ) :
    E (indexed e n) (fun x => x.2) := inner _ _

theorem rawPair {X Γ : Type} {s : X → List Γ} {u v : X → Word}
    (h : ComputableInPolyTime s raw u) (g : ComputableInPolyTime s raw v) :
    ComputableInPolyTime s raw (fun x => paired (u x,v x)) := by
  obtain ⟨M⟩ := (h.prodMk g).comp to_paired
  exact ⟨{ M with outputsFun := fun i => M.outputsFun i }⟩

theorem unP : ComputableInPolyTime unaryUnit raw unary :=
  ((computableInPolyTime_id _).prodMk (constP false)).comp computableInPolyTime_list_replicate

abbrev stage := encodeProdList raw unaryUnit

theorem stageP : ComputableInPolyTime stage raw (fun x => paired (x.1,unary x.2)) :=
  rawPair fstP (sndP.comp unP)

theorem mapRange {T : Type} (g : Word × ℕ → T)
    (f : ∀ i, Fin (n i) → T)
    (h : ∀ i j, g (e i,(j : Fin (n i)).val) = f i j) (i : I) :
    (List.range (n i)).map (fun j => g (e i,j)) = List.ofFn (f i) := by
  apply List.ext_getElem
  · simp
  intro j hj _
  have v : j < n i := by simpa using hj
  simpa using h i ⟨j,v⟩

theorem columnsP {T Γ : Type} {u : T → List Γ} {f : ∀ i, Fin (n i) → T}
    (h : Reg (indexed e n) u (fun x => f x.1 x.2)) :
    ∃ g, ComputableInPolyTime stage u g ∧
      ∀ i j, g (e i,(j : Fin (n i)).val) = f i j := by
  obtain ⟨w,hw,ew⟩ := h
  exact ⟨_,stageP.comp hw,fun i j => ew ⟨i,j⟩⟩

theorem bits {f : ∀ i, Fin (n i) → Bool}
    (h : E e n) (j : E (indexed e n) (fun x => f x.1 x.2)) :
    E e (fun i => List.ofFn (f i)) := by
  obtain ⟨v,hv,ev⟩ := h.nat
  obtain ⟨g,hg,eg⟩ := columnsP (f:=f) j.bool
  refine ⟨_,hv.build_bool_list hg,fun i => ?_⟩
  rw [ev]; exact mapRange g f eg i

theorem flat {f : ∀ i, Fin (n i) → Word}
    (h : E e n) (j : E (indexed e n) (fun x => f x.1 x.2)) :
    E e (fun i => (List.ofFn (f i)).flatten) := by
  obtain ⟨v,hv,ev⟩ := h.nat
  obtain ⟨g,hg,eg⟩ := columnsP (f:=f) j.raw
  refine ⟨_,hv.build_flatMap_bool hg,fun i => ?_⟩
  rw [ev,List.flatMap_def]; exact congrArg List.flatten (mapRange g f eg i)

theorem chunks {f : ∀ i, Fin (n i) → Word}
    (h : E e n) (j : E (indexed e n) (fun x => f x.1 x.2)) :
    E e (fun i => encodeBitChunks (List.ofFn (f i))) := by
  obtain ⟨v,hv,ev⟩ := h.nat
  obtain ⟨g,hg,eg⟩ := columnsP (f:=f) j.raw
  obtain ⟨M⟩ := hv.build_bitChunks hg
  have p : ComputableInPolyTime raw raw (fun w =>
      encodeBitChunks ((List.range (v w)).map (fun j => g (w,j)))) :=
    ⟨{ M with outputsFun := fun i => M.outputsFun i }⟩
  refine ⟨_,p,fun i => ?_⟩
  rw [ev,mapRange g f eg]; rfl

end Knowing.Fast
