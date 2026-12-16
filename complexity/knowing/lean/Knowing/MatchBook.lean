import Knowing.Line
import Knowing.Projection

/-!
# All continuations of a matching book

No promise is made about the pins on the private prefix flags. A choice of
one position specifies an entire line, so those pins too are checked locally.
Any numbering of the finite targets works.
-/

namespace Knowing.Matching

variable {n k : ℕ}

def book (w : Labels k n) : Formula n :=
  (List.ofFn (id : Fin k → Fin k)).flatMap (fun i => line w (false,i)) ++
  (List.ofFn (id : Fin k → Fin k)).flatMap (fun j => line w (true,j))

theorem book_iff (hk : 0 < k) (w : Labels k n) (v : Fin n → Bool) :
    (∀ c ∈ book w, holds v c) ↔ ∀ l : Line k, ∃ j, pattern w l v j := by
  simp only [book, List.forall_mem_append, List.forall_mem_flatMap, List.mem_ofFn,
    id_eq, exists_eq, forall_const, line_spec hk]
  exact ⟨fun ⟨r,c⟩ => by rintro ⟨(_|_),i⟩; exact r i; exact c i,
    fun h => ⟨fun i => h (false,i), fun i => h (true,i)⟩⟩

def admits (w : Labels k n) (ρ : Pins n) (l : Line k) (j : Fin k) :=
  (∀ i b, ρ (w (edge l i)) = some b → (i = j ↔ b = true)) ∧
  (∀ t : Fin (k-1), ∀ b, ρ (w (.inr (l,t))) = some b → (j.val ≤ t.val ↔ b = true))

def visible (w : Labels k n) (ρ : Pins n) : Graph (Fin k) :=
  fun i j => admits w ρ (false,i) j ∧ admits w ρ (true,j) i

private theorem admit_of_pattern {w : Labels k n} {ρ : Pins n} {v : Fin n → Bool}
    (pins : extendsPins ρ v) {l : Line k} {j : Fin k} (p : pattern w l v j) :
    admits w ρ l j :=
  ⟨fun i b e => (p.1 i).symm.trans (by rw [pins _ b e]),
    fun t b e => (p.2 t).symm.trans (by rw [pins _ b e])⟩

private def choice (π : Equiv.Perm (Fin k)) (l : Line k) :=
  if l.1 then π.symm l.2 else π l.2

private def valuation (w : Labels k n) (π : Equiv.Perm (Fin k)) (x : Fin n) : Bool :=
  match w.symm x with
  | .inl (i,j) => decide (j = π i)
  | .inr (l,t) => decide ((choice π l).val ≤ t.val)

private theorem chosen (w : Labels k n) (π : Equiv.Perm (Fin k)) (l : Line k) :
    pattern w l (valuation w π) (choice π l) := by
  constructor
  · intro i
    rcases l with ⟨(_|_),j⟩
    · simp [valuation, edge, choice]
    · simp [valuation, edge, choice, Equiv.eq_symm_apply, eq_comm]
  · intro t
    simp [valuation]

private theorem pins_of_visible {w : Labels k n} {ρ : Pins n} {π : Equiv.Perm (Fin k)}
    (edges : ∀ i, visible w ρ i (π i)) : extendsPins ρ (valuation w π) := by
  have ok (l : Line k) : admits w ρ l (choice π l) := by
    rcases l with ⟨(_|_),i⟩
    · exact (edges i).1
    · simpa [choice] using (edges (π.symm i)).2
  intro x b e
  apply Bool.eq_iff_iff.mpr
  obtain ⟨⟨i,j⟩|⟨l,t⟩, rfl⟩ := w.surjective x
  · exact ((chosen w π (false,i)).1 j).trans ((ok (false,i)).1 j b e)
  · exact ((chosen w π l).2 t).trans ((ok l).2 t b e)

theorem sat_iff (hk : 0 < k) (w : Labels k n) (ρ : Pins n) :
    sat (book w) ρ ↔ perfect (visible w ρ) := by
  constructor
  · rintro ⟨v, pins, ok⟩
    choose pick law using (book_iff hk w v).mp ok
    let f := fun i => pick (false,i)
    have inverse (i) : i = pick (true,f i) :=
      ((law (true,f i)).1 i).mp (((law (false,i)).1 (f i)).mpr rfl)
    have inj : Function.Injective f := by
      intro i j e
      exact (inverse i).trans (by rw [e, ← inverse j])
    refine ⟨Equiv.ofBijective f ⟨inj, Finite.surjective_of_injective inj⟩, fun i => ?_⟩
    change visible w ρ i (f i)
    exact ⟨admit_of_pattern pins (law (false,i)),
      admit_of_pattern pins (show pattern w (true,f i) v i by
        convert law (true,f i) using 1; exact inverse i)⟩
  · rintro ⟨π, edges⟩
    exact ⟨valuation w π, pins_of_visible edges,
      (book_iff hk w _).mpr fun l => ⟨_, chosen w π l⟩⟩

open Classical in
noncomputable def edgePins (w : Labels k n) (g : Graph (Fin k)) : Pins n := fun x =>
  match w.symm x with
  | .inl (i,j) => if g i j then none else some false
  | .inr _ => none

theorem visible_edges (w : Labels k n) (g : Graph (Fin k)) :
    visible w (edgePins w g) = g := by
  funext i j
  apply propext
  constructor
  · intro e
    by_contra h
    have wrong := e.1.1 j false (by simp [edgePins, edge, h])
    exact Bool.false_ne_true (wrong.mp rfl)
  · intro h
    constructor
    · constructor
      · intro t b e
        by_cases he : t = j
        · simp [edgePins, edge, he, h] at e
        · simp [edgePins, edge] at e
          simp [he, e.2]
      · simp [edgePins]
    · constructor
      · intro t b e
        by_cases he : t = i
        · simp [edgePins, edge, he, h] at e
        · simp [edgePins, edge] at e
          simp [he, e.2]
      · simp [edgePins]

theorem all_pins (hk : 0 < k) (w : Labels k n) (ρ : Pins n) :
    possible (book w) ρ (some false) ↔ perfect (visible w ρ) :=
  (negative_iff ..).trans (sat_iff hk w ρ)

theorem edge_slice (hk : 0 < k) (w : Labels k n) (g : Graph (Fin k)) :
    possible (book w) (edgePins w g) (some false) ↔ perfect g := by
  rw [all_pins hk, visible_edges]

end Knowing.Matching
