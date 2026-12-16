import Knowing.Inversions

/-! # Eliminating a negation from a disjunction of two blocks -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

variable {I J X Y : Type} {s b : ℕ} {B : Set (Signal X)} {U : Set (Signal Y)}
  {p : Signal X} {f : Signal Y} {o : X}

def Circuit (B : Set (Signal X)) (s b : ℕ) (p : Signal X) :=
  ∃ A, Code B s b A ∧ p ∈ A

def project (B : Set (Signal X)) (U : Set (Signal Y)) (r : X → Y) :=
  ∀ a ∈ U, (a ∘ r) ∈ B

theorem Circuit.pull (h : Circuit U s b f) (r : X → Y) (ok : project B U r)
    (eq : ∀ x, f (r x) ↔ p x) : Circuit B s b p := by
  obtain ⟨A,c,out⟩ := h
  obtain ⟨D,d,_,step⟩ := restrict c r ok
  have mem := step _ out
  rw [show f ∘ r = p from funext fun x => propext (eq x)] at mem
  exact ⟨_,d,mem⟩

def constants (B : Set (Signal X)) := ∀ c : Prop, (fun _ => c) ∈ B

def leastWire (B : Set (Signal X)) (o : X) := ∀ a ∈ B, ∀ x, a o → a x

def bundle (I : Type) (B : Set (Signal X)) : Set (Signal (I → X)) :=
  {f | (∃ c : Prop, f = fun _ => c) ∨ ∃ i : I, ∃ a ∈ B, f = fun x => a (x i)}

def copies (I : Type) (p : Signal X) : Signal (I → X) := fun x => ∃ i, p (x i)

theorem grow {A : Set (Signal Y)} (h : Gates U s A) {x y : Y} (le : ∀ a ∈ U, a x → a y) :
    ∀ a ∈ A, a x → a y := by
  induction h with
  | start => exact le
  | join op _ ha hb ih =>
    intro a hin
    rcases Set.mem_insert_iff.mp hin with rfl | old
    · cases op
      · exact Or.imp (ih _ ha) (ih _ hb)
      · exact And.imp (ih _ ha) (ih _ hb)
    exact ih _ old

theorem recover {A D : Set (Signal Y)} {g : Signal Y} {t u : ℕ}
    (pre : Code U t 0 D) (hg : g ∈ D)
    (post : Code (insert (fun y => ¬g y) D) u b A) (hf : f ∈ A)
    (r : X → Y) (hr : project B U r) (hc : constants B)
    (P : Signal X) (kept : P ∈ B ∨ P = g ∘ r)
    (val : Prop) (fixed : ∀ x, ¬ P x → (¬g (r x) ↔ val))
    (sound : ∀ x, P x → f (r x)) : Circuit B (t+u+1) b (f ∘ r) := by
  obtain ⟨D',d,sub,ok⟩ := restrict pre r hr
  have hp : P ∈ D' := kept.elim (fun h => sub h) (fun e => e.symm ▸ ok g hg)
  have matchAll : Agrees r (fun x => ¬ P x) (insert (fun y => ¬g y) D) D' := by
    intro a ha
    rcases Set.mem_insert_iff.mp ha with rfl | ha
    · exact ⟨_,sub (hc val),fixed⟩
    exact ⟨_,ok a ha,fun _ _ => Iff.rfl⟩
  obtain ⟨C,c,old,same⟩ := Inversions.extend post d matchAll
  obtain ⟨z,hz,e⟩ := same f hf
  refine ⟨_,.join false c (old hp) hz,?_⟩
  have eq : f ∘ r = binaryGate false P z := by
    funext i
    apply propext
    change f (r i) ↔ P i ∨ z i
    by_cases u : P i
    · exact iff_of_true (sound i u) (.inl u)
    · simpa [u] using e i u
  rw [eq]
  exact Set.mem_insert _ _

/-- Cruz's disjunction lemma, counting both sorts of gates in the size. -/
theorem half (hc : constants B) (low : leastWire B o) (off : ¬ p o)
    (w : X → X → Y) (eq : ∀ x y, f (w x y) ↔ p x ∨ p y)
    (l : ∀ y, project B U (fun x => w x y)) (r : ∀ x, project B U (w x))
    (h : Circuit U s (b+1) f) : Circuit B s b p := by
  obtain ⟨A,c,out⟩ := h
  obtain ⟨t,u,D,g,size,pre,hg,post⟩ := first c
  rw [← size]
  by_cases force : ∃ a, ¬p a ∧ g (w a o)
  · obtain ⟨a,no,yes⟩ := force
    have hit (x) : g (w a x) := grow (zero pre)
      (fun z hz => low _ (r a _ hz) x) _ hg yes
    have z := recover pre hg post out (w a) (r a) hc (fun _ => False)
      (.inl (hc _)) False (fun x _ => by simp [hit]) (fun _ bad => bad.elim)
    rwa [show f ∘ w a = p by funext y; simp [eq,no]] at z
  let u := fun x => w x o
  have take (x) (hx : g (u x)) : f (u x) := by
    rw [show u x = w x o from rfl,eq]
    exact Or.inl (Classical.byContradiction (fun h => force ⟨x,h,hx⟩))
  have z := recover pre hg post out u (l o) hc (g ∘ u)
    (.inr rfl) True (fun _ h => iff_true_intro h) take
  rwa [show f ∘ u = p by funext x; simp [u,eq,off]] at z

end Knowing.Packing
