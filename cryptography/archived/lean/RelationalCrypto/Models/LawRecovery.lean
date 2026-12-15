import RelationalCrypto.Models.Secrecy
import Mathlib.Data.Set.Function

/-! What a realized transcript determines in §4.3. Equality of bijections
means agreement at every input, even if two private descriptions differ. -/

namespace RelationalCrypto.LawRecovery
open Transcript

/-- The observation determines a quantity when all instances that reproduce
it give the same value as the actual instance. -/
def Determines (compatible : W → Prop) (quantity : W → V) (actual : W) : Prop :=
  ∀ w, compatible w → quantity w = quantity actual

theorem ambiguity_iff {compatible : W → Prop} {actual : W} (seen : compatible actual)
    (quantity : W → V) :
    ¬ Determines compatible quantity actual ↔
      ∃ u v, compatible u ∧ compatible v ∧ quantity u ≠ quantity v := by
  classical
  constructor
  · intro ambiguous
    obtain ⟨u, hu, different⟩ : ∃ u, compatible u ∧ quantity u ≠ quantity actual := by
      simpa [Determines] using ambiguous
    exact ⟨u, actual, hu, seen, different⟩
  · rintro ⟨u, v, hu, hv, different⟩ determined
    exact different ((determined u hu).trans (determined v hv).symm)

/-- Applies at any reached prefix, including the initial view and a pending
reply. Every rival that replays the view also follows the same adaptive run. -/
theorem transcript_ambiguity {initial : W → I} (ran : Reach initial respond next actual view) (quantity : W → V) :
    ¬ Determines (fun w => Replay initial respond w view) quantity actual ↔
      ∃ u v, Reach initial respond next u view ∧ Reach initial respond next v view ∧
        quantity u ≠ quantity v := by
  rw [ambiguity_iff (compatible := fun w => Replay initial respond w view) ran.replays]
  exact exists_congr fun _ => exists_congr fun _ =>
    and_congr ⟨ran.on_candidate, Reach.replays⟩ (and_congr_left' ⟨ran.on_candidate, Reach.replays⟩)

/-- A bijection is fixed precisely when every inverse image is fixed. A single
specified ciphertext asks for just one of these inverse images. -/
theorem bijection_iff_preimages (compatible : W → Prop) (law : W → (X ≃ Y)) (actual : W) :
    Determines compatible law actual ↔
      ∀ c, Determines compatible (fun w => (law w).symm c) actual := by
  constructor
  · intro determined c w hw
    exact congrArg (fun e : X ≃ Y => e.symm c) (determined w hw)
  · intro fixed w hw
    ext x
    apply (law actual).symm.injective
    simpa only [Equiv.symm_apply_apply] using (fixed (law w x) w hw).symm

/-- Express a verdict directly in terms of the inverses of the surviving laws. -/
theorem predicate_iff (law : W → (X ≃ Y)) (plain : W → X) (predicate : X → Bool)
    {compatible : W → Prop} {actual : W} (seen : compatible actual) (c : Y)
    (output : ∀ w, compatible w → law w (plain w) = c) :
    Determines compatible (fun w => predicate (plain w)) actual ↔
      ∀ w, compatible w → predicate ((law w).symm c) = predicate ((law actual).symm c) := by
  have inverse (w) (hw : compatible w) : (law w).symm c = plain w := by
    rw [← output w hw, Equiv.symm_apply_apply]
  exact forall_congr' fun w => forall_congr' fun hw => by rw [inverse w hw, inverse actual seen]

/-- For known input–output pairs, each distinct rival in the public family
must be separated from the actual law by at least one of the given inputs. -/
theorem known_pairs_iff (family : Set (X ≃ Y)) (inputs : Set X) (actual : X ≃ Y) :
    (∀ law ∈ family, inputs.EqOn (⇑law) actual → law = actual) ↔
      ∀ law ∈ family, law ≠ actual → ∃ x ∈ inputs, law x ≠ actual x := by
  classical
  constructor
  · intro identifies law member rival
    by_contra! agrees
    exact rival (identifies law member agrees)
  · intro distinguishes law member agrees
    by_contra rival
    obtain ⟨x, hx, diff⟩ := distinguishes law member rival
    exact diff (agrees hx)

/-- With only output positions supplied, a candidate bijection survives
exactly when its componentwise inverse tuple is admissible. -/
theorem ciphertexts_compatible_iff (law : X ≃ Y) (admissible : List X → Prop) (cs : List Y) :
    (∃ ms, admissible ms ∧ ms.map law = cs) ↔ admissible (cs.map law.symm) := by
  constructor
  · rintro ⟨ms, ok, rfl⟩
    simpa using ok
  · intro ok
    exact ⟨_, ok, by simp⟩

/-- Unrestricted hidden inputs leave every law in the family possible,
even if the observed list contains repetitions. -/
theorem ciphertexts_identify_iff (family : Set (X ≃ Y)) (cs : List Y) (actual : X ≃ Y) :
    (∀ law ∈ family, (∃ ms : List X, ms.map law = cs) → law = actual) ↔
      ∀ law ∈ family, law = actual := by
  constructor
  · exact fun identifies law member => identifies law member ⟨cs.map law.symm, by simp⟩
  · exact fun only law member _ => only law member

/-- On directly presented identities the equality verdict uses no Axiom 4
questions. Injectivity makes it the correct plaintext verdict for every law. -/
theorem equality_at_presentation [DecidableEq X] [DecidableEq Y] (law : X ≃ Y)
    (a b : X) (read : Q → Bool) :
    (RelationalTime.InspectionTree.verdict (decide (law a = law b))).run read =
      (decide (a = b), []) := by simp [RelationalTime.InspectionTree.run]

/-- Removing a public nonce transformation exposes plaintext equality under
the same underlying bijection, even if the nonces and outputs differ. -/
theorem removable_nonce_equality (law : X ≃ Y) (publicMap : N → Y ≃ Z) (n n' : N) (x x' : X) :
    (publicMap n).symm (publicMap n (law x)) = (publicMap n').symm (publicMap n' (law x')) ↔
      x = x' := by simp

/-- With all bijections admitted and only these pairs supplied, two unsampled
inputs are exactly the obstruction. Swapping them preserves every known pair. -/
theorem all_bijections_iff (inputs : Set X) (actual : X ≃ Y) :
    (∀ law : X ≃ Y, inputs.EqOn (⇑law) actual → law = actual) ↔ inputsᶜ.Subsingleton := by
  classical
  constructor
  · intro determines x hx y hy
    by_contra different
    let rival := (Equiv.swap x y).trans actual
    have agrees : inputs.EqOn (⇑rival) actual := by
      intro z hz
      have nx : z ≠ x := fun e => hx (e ▸ hz)
      have ny : z ≠ y := fun e => hy (e ▸ hz)
      simp [rival, Equiv.swap_apply_of_ne_of_ne nx ny]
    have eq := Equiv.congr_fun (determines rival agrees) x
    exact different (actual.injective (by simpa [rival] using eq.symm))
  · intro small law agrees
    ext x
    by_cases sampled : x ∈ inputs
    · exact agrees sampled
    · let y := actual.symm (law x)
      have image : actual y = law x := actual.apply_symm_apply _
      have unsampled : y ∉ inputs := by
        intro hy
        exact sampled (law.injective ((agrees hy).trans image) ▸ hy)
      exact image.symm.trans (congrArg actual (small unsampled sampled))

section Membership
variable {W I A R X : Type} {initial : W → I} {respond : W → View I (A × R) → A → R}
  {next : View I (A × R) → Next A} {actual : W} {view : View I (A × R)}

/-- Membership is certified by a reached view precisely when every bijection
that can replay it is in the tested family. The possible worlds here include
outsiders. The statement also applies to a sound negative verdict. -/
theorem membership_verdict_iff {law : W → Equiv.Perm X}
    (ran : Reach initial respond next actual view) (family : Set (Equiv.Perm X)) (verdict : Bool) :
    (∀ w, Reach initial respond next w view → (law w ∈ family ↔ verdict = true)) ↔
      ∀ w, Replay initial respond w view → (law w ∈ family ↔ verdict = true) :=
  forall_congr' fun _ => imp_congr_left ⟨Reach.replays, ran.on_candidate⟩

theorem failed_test_excludes {law : W → Equiv.Perm X} {family : Set (Equiv.Perm X)}
    (ran : Reach initial respond next actual view)
    (passes : View I (A × R) → Bool)
    (invariant : ∀ w v, Reach initial respond next w v → law w ∈ family → passes v = true)
    (failure : passes view = false) :
    ∀ w, Replay initial respond w view → law w ∉ family := by
  intro w compatible member
  exact Bool.noConfusion ((invariant w view (ran.on_candidate compatible) member).symm.trans failure)

end Membership

namespace ThreeCreations

/-- The original creation followed by two Axiom 2 extensions. -/
abbrev Stock := Option (Option Unit)
abbrev a : Stock := some (some ())
abbrev b : Stock := some none
abbrev c : Stock := none

/-- Read the identity in the single forward reply. -/
def passes (reply : Stock) := decide (reply = a)

private theorem listed (x : Stock) : x = a ∨ x = b ∨ x = c := by
  rcases x with _ | (_ | ⟨⟩) <;> simp [a,b,c]

/-- This one public query decides the property of belonging to the two-law
family, even though both laws produce exactly the same reply. -/
theorem passes_iff (e : Equiv.Perm Stock) :
    passes (e a) = true ↔ e = Equiv.refl Stock ∨ e = Equiv.swap b c := by
  rw [passes,decide_eq_true_eq]
  constructor
  · intro fixes
    have nb : e b ≠ a := fun eq => (by decide : b ≠ a) (e.injective (eq.trans fixes.symm))
    have nc : e c ≠ a := fun eq => (by decide : c ≠ a) (e.injective (eq.trans fixes.symm))
    have bc : e c ≠ e b := e.injective.ne (by decide : c ≠ b)
    rcases (listed (e b)).resolve_left nb with hb | hb
    · have hc := ((listed (e c)).resolve_left nc).resolve_left (hb ▸ bc)
      left
      apply Equiv.ext
      intro x
      rcases listed x with rfl | rfl | rfl <;> assumption
    · have hc := ((listed (e c)).resolve_left nc).resolve_right (hb ▸ bc)
      right
      apply Equiv.ext
      intro x
      rcases listed x with rfl | rfl | rfl
      · exact fixes
      · simpa only [Equiv.swap_apply_left] using hb
      · simpa only [Equiv.swap_apply_right] using hc
  · rintro (rfl | rfl) <;> rfl

/-- With the same observation and the singleton identity family, a member
and an outsider pass. Another outsider fails for both families. -/
theorem same_reply_different_families :
    Equiv.refl Stock ≠ Equiv.swap b c ∧
      (Equiv.refl Stock) a = (Equiv.swap b c) a ∧
      passes ((Equiv.refl Stock) a) = true ∧
      passes ((Equiv.swap b c) a) = true ∧ passes ((Equiv.swap a b) a) = false := by
  refine ⟨fun eq => ?_, rfl, rfl, rfl, rfl⟩
  exact (by decide : b ≠ c) (Equiv.congr_fun eq b)

end ThreeCreations
end RelationalCrypto.LawRecovery
