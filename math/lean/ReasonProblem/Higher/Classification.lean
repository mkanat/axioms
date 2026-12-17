import ReasonProblem.Higher.Execution

/-! The table can depend on the entire family of tasks. Once chosen
it is independent of the supplied row and input. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Completions Evidence Possibility Selection Decision
noncomputable section

variable {Q W : Type} (c : Catalogue Q) (read : W → Q → Prop × Prop)

theorem observable_run (t : Replies) {S : Type} (r : Rule I S) (a : S) (b : Bool) :
    Observable read (fun w => Returns answer r (stored c read t w) a b) := by
  intro x h
  obtain ⟨qs,k⟩ := replay h
  obtain ⟨n,e⟩ := finite_bundle qs
  obtain ⟨l,g⟩ := forward c read n
  exact ⟨l,fun y m => k _ (e _ _ _ _ (fun _ _ => rfl) (g x y m))⟩

def Rows (F : Count → Bool → W → Prop) (a : Count) := F (rest a) (head a)

theorem row (F : Count → Bool → W → Prop) (i : Count) (b : Bool) :
    Rows F (front b i) = F i b := by simp [Rows,rest_front,head_front]

def Performs (F : Count → Bool → W → Prop) (t : Replies) {S : Type} (r : Rule I S)
    (z : Count → S) :=
  ∀ i b x, Returns answer r (stored c read t x) (z i) b ↔ F i b x

def Possible (F : Count → Bool → W → Prop) :=
  ∃ (t : Replies) (S : Type) (r : Rule I S) (z : Count → S), Performs c read F t r z

def Eligible (F : Count → Bool → W → Prop) :=
  (∀ i b, Observable read (F i b)) ∧ ∀ i b x, F i b x → ¬F i (!b) x

theorem sufficient {F : Count → Bool → W → Prop} (e : Eligible read F) :
    Performs c read F (guide c read (Rows F)) program start := by
  intro i b x
  have at_bit (d : Bool) :
      Accepts (stored c read (guide c read (Rows F)) x) (front d i) ↔ F i d x := by
    rw [recognizes,row]
    exact ⟨here,e.1 i d x⟩
  exact ⟨fun h => (at_bit b).mp (sound h),
    fun h => wins ((at_bit b).mpr h) (mt (at_bit _).mp (e.2 i b x h))⟩

theorem necessary {F : Count → Bool → W → Prop} (a : Possible c read F) :
    Eligible read F := by
  obtain ⟨t,S,r,z,h⟩ := a
  constructor
  · intro i b
    have e := observable_run c read t r (z i) b
    simpa only [show (fun w => Returns answer r (stored c read t w) (z i) b) =
      F i b from funext fun x => propext (h i b x)] using e
  intro i b x u v
  have q := unique_answer ((h i b x).mpr u) ((h _ _ _).mpr v)
  cases b <;> contradiction

theorem classification (F : Count → Bool → W → Prop) :
    Possible c read F ↔ Eligible read F :=
  ⟨necessary c read,fun e => ⟨_,_,_,_,sufficient c read e⟩⟩

theorem fixed (F : Count → Bool → W → Prop) (e : Possible c read F) :
    ∃ s : World, premise s ∧ coded s ∧ Performs c read F (decode s) program start :=
  ⟨_,initial_preference (guide c read (Rows F)),⟨_,rfl⟩,
    by rw [recovered]; exact sufficient c read (necessary c read e)⟩

def yesOnly (P : W → Prop) (_ : Count) (b : Bool) (x : W) := b = true ∧ P x
def both (P : W → Prop) (_ : Count) (b : Bool) (x : W) := b = true ↔ P x

@[simp] theorem yesOnly_true (P : W → Prop) (i : Count) : yesOnly P i true = P := by
  funext x
  simp [yesOnly]

@[simp] theorem both_true (P : W → Prop) (i : Count) : both P i true = P := by
  funext x
  simp [both]

@[simp] theorem both_false (P : W → Prop) (i : Count) :
    both P i false = (fun x => ¬P x) := by
  funext x
  simp [both]

theorem recognition (P : W → Prop) :
    Possible c read (yesOnly P) ↔ Observable read P := by
  rw [classification]
  constructor
  · intro h
    simpa [yesOnly] using h.1 zero true
  intro h
  constructor
  · intro _ b
    cases b
    · exact fun _ a => (Bool.false_ne_true a.1).elim
    simpa [yesOnly] using h
  intro _ b _ y n
  cases b
  · exact Bool.false_ne_true y.1
  exact Bool.false_ne_true n.1

theorem decision (P : W → Prop) :
    Possible c read (both P) ↔ Observable read P ∧ Observable read (fun w => ¬P w) := by
  rw [classification]
  constructor
  · intro h
    exact ⟨by simpa [both] using h.1 zero true,by simpa [both] using h.1 zero false⟩
  intro h
  constructor
  · intro _ b
    cases b
    · simpa [both] using h.2
    simpa [both] using h.1
  intro _ b _ y n
  have e := y.trans n.symm
  cases b <;> simp at e

end
end ReasonProblem.Higher
