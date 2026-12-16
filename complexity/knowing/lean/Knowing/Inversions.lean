import Knowing.Gates

/-! # Counting actual NOT gates in shared Boolean circuits

Deleting the first negation can leave the rest of the circuit correct
only on part of its domain. Keep the old test as an additional wire.
The circuit size counts every operation, including negations.
-/

namespace Knowing.Inversions

inductive Code {X : Type} (base : Set (Signal X)) : ℕ → ℕ → Set (Signal X) → Prop
  | start : Code base 0 0 base
  | join {s b A x y} (conj : Bool)
      (h : Code base s b A) (hx : x ∈ A) (hy : y ∈ A) :
      Code base (s+1) b (insert (binaryGate conj x y) A)
  | inv {s b A x} (h : Code base s b A) (hx : x ∈ A) :
      Code base (s+1) (b+1) (insert (fun v => ¬x v) A)

variable {X Y : Type} {base A : Set (Signal X)} {s b : ℕ}

theorem zero (h : Code base s 0 A) : Gates base s A := by
  generalize eq : 0 = b at h
  induction h with
  | start => exact .start
  | join op _ hx hy ih => exact .join op (ih eq) hx hy
  | inv => contradiction

theorem first (h : Code base s (b+1) A) :
    ∃ t u B g, t + u + 1 = s ∧ Code base t 0 B ∧ g ∈ B ∧
      Code (insert (fun v => ¬g v) B) u b A := by
  generalize eq : b+1 = k at h
  induction h generalizing b with
  | start => contradiction
  | join op _ hx hy ih =>
    obtain ⟨t,u,B,g,e,c,mem,r⟩ := ih eq
    exact ⟨_,_,_,_,by show t + (u+1) + 1 = _; omega,c,mem,.join op r hx hy⟩
  | @inv s k D f h hf ih =>
    obtain rfl := Nat.succ.inj eq
    cases b with
    | zero => exact ⟨s,0,D,f,by omega,h,hf,.start⟩
    | succ b =>
      obtain ⟨t,u,B,g,e,c,mem,r⟩ := ih (b:=b) rfl
      exact ⟨t,u+1,B,g,by omega,c,mem,.inv r hf⟩

def Agrees (r : Y → X) (P : Y → Prop) (A : Set (Signal X)) (B : Set (Signal Y)) :=
  ∀ a ∈ A, ∃ b ∈ B, ∀ y, P y → (a (r y) ↔ b y)

theorem extend {src B : Set (Signal Y)} {t : ℕ} {P : Y → Prop} {r : Y → X}
    (code : Code base s b A) (initial : Code src t 0 B) (ok : Agrees r P base B) :
    ∃ C, Code src (t+s) b C ∧ B ⊆ C ∧ Agrees r P A C := by
  induction code with
  | start => exact ⟨B,initial,Set.Subset.rfl,ok⟩
  | @join s b D x y op _ hx hy ih =>
    obtain ⟨C,c,sub,sim⟩ := ih
    obtain ⟨x',hx',ex⟩ := sim x hx
    obtain ⟨y',hy',ey⟩ := sim y hy
    refine ⟨_,.join op c hx' hy',sub.trans (Set.subset_insert _ _),?_⟩
    intro z hz
    rcases Set.mem_insert_iff.mp hz with rfl | hz
    · refine ⟨_,Set.mem_insert _ _,fun i hi => ?_⟩
      cases op <;> simp [binaryGate,ex i hi,ey i hi]
    obtain ⟨z',hz',eq⟩ := sim z hz
    exact ⟨_,Set.mem_insert_of_mem _ hz',eq⟩
  | @inv s b D x _ hx ih =>
    obtain ⟨C,c,sub,sim⟩ := ih
    obtain ⟨x',hx',ex⟩ := sim x hx
    refine ⟨_,.inv c hx',sub.trans (Set.subset_insert _ _),?_⟩
    intro z hz
    rcases Set.mem_insert_iff.mp hz with rfl | hz
    · exact ⟨_,Set.mem_insert _ _,fun i hi => not_congr (ex i hi)⟩
    obtain ⟨z',hz',eq⟩ := sim z hz
    exact ⟨_,Set.mem_insert_of_mem _ hz',eq⟩

theorem restrict {src : Set (Signal Y)} (h : Code base s b A) (r : Y → X)
    (hr : ∀ f ∈ base, (f ∘ r) ∈ src) :
    ∃ B, Code src s b B ∧ src ⊆ B ∧ ∀ f ∈ A, (f ∘ r) ∈ B := by
  obtain ⟨B,c,sub,sim⟩ := extend (P := fun _ => True) (r:=r) h (Code.start (base:=src))
    (fun a ha => ⟨_,hr a ha,fun _ _ => Iff.rfl⟩)
  rw [Nat.zero_add] at c
  refine ⟨B,c,sub,fun f hf => ?_⟩
  obtain ⟨b,hb,e⟩ := sim f hf
  rwa [show f ∘ r = b from funext fun i => propext (e i trivial)]

/-- Where the retained wire is true, the old NOT value is constant.
Where it is false, we know the intended answer is false. -/
theorem bypass {src : Set (Signal Y)} {B : Set (Signal X)} {g f : Signal X} {t u : ℕ}
    (pre : Code base t 0 B) (hg : g ∈ B)
    (post : Code (insert (fun v => ¬g v) B) u b A) (hf : f ∈ A)
    (r : Y → X) (hr : ∀ a ∈ base, (a ∘ r) ∈ src)
    (constants : ∀ p : Prop, (fun _ => p) ∈ src)
    (P : Signal Y) (available : P ∈ src ∨ P = g ∘ r)
    (val : Prop) (fixed : ∀ i, P i → (¬g (r i) ↔ val)) (yes : ∀ i, f (r i) → P i) :
    ∃ C, Code src (t+u+1) b C ∧ f ∘ r ∈ C := by
  obtain ⟨D,d,sub,ok⟩ := restrict pre r hr
  have hp : P ∈ D := available.elim (fun h => sub h) (fun e => e.symm ▸ ok g hg)
  have matchAll : Agrees r P (insert (fun v => ¬g v) B) D := by
    intro a ha
    rcases Set.mem_insert_iff.mp ha with rfl | ha
    · exact ⟨_,sub (constants val),fixed⟩
    exact ⟨_,ok a ha,fun _ _ => Iff.rfl⟩
  obtain ⟨C,c,old,same⟩ := extend post d matchAll
  obtain ⟨o,ho,e⟩ := same f hf
  refine ⟨_,.join true c (old hp) ho,?_⟩
  have eq : f ∘ r = binaryGate true P o := by
    funext i
    exact propext ⟨fun h => ⟨yes i h,(e i (yes i h)).mp h⟩,
      fun h => (e i h.1).mpr h.2⟩
  rw [eq]
  exact Set.mem_insert _ _

end Knowing.Inversions
