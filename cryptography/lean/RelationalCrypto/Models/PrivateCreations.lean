import RelationalSpace.Constructible.MarkedPlane

/-! A geometric instance of the observer views specified in §3. At each
stage the sender sees its whole catalog. Every other observer can inspect all
the original public creations. An auxiliary placement has no public event
unless the sender presents it. -/

open RelationalSpace

namespace RelationalCrypto.PrivateCreations
open RatioPlane

/-- All primitive answers on a fixed set of visible creations. -/
@[ext] structure View (P : Type) where
  identity : P → P → Bool
  less : P × P → P × P → Bool
  equal : P × P → P × P → Bool

def view {M P : Type} (s : Stage M) (shown : P → s.Point) : View P where
  identity a b := decide (shown a = shown b)
  less a b := s.less (shown a.1, shown a.2) (shown b.1, shown b.2)
  equal a b := s.equal (shown a.1, shown a.2) (shown b.1, shown b.2)

/-- Applies at every prefix of a private placement history. It preserves each
public position and each primitive answer about the public frame. -/
theorem frame_through_placements {M : Type} (s : Stage M) (valid : s.Valid)
    (history : List (Address M)) :
    let after := s.insertAll sameAddress history
    (∀ p, Stage.coords after.stage (after.old p) = s.coords p) ∧
      view after.stage after.old = view s id := by
  let after := s.insertAll sameAddress history
  obtain ⟨_, old, _⟩ := Catalog.insertAll_spec Address.coords sameAddress sameAddress_iff s history valid
  have position (p : s.Point) : Stage.coords after.stage (after.old p) = s.coords p := old p
  have injective : Function.Injective after.old := by
    intro a b eq
    apply valid
    rw [← position a, ← position b, eq]
  change _ ∧ view after.stage after.old = view s id
  refine ⟨position, View.ext ?_ ?_ ?_⟩
  · funext a b
    exact decide_eq_decide.mpr injective.eq_iff
  · funext a b
    apply Bool.eq_iff_iff.mpr
    simp only [view, Stage.less_iff, position, id_eq]
  · funext a b
    apply Bool.eq_iff_iff.mpr
    simp only [view, Stage.equal_iff, position, id_eq]

private def baseMidpoint : Address Unit :=
  (⟨[()], [], (), [()]⟩, Record.blank ())

private theorem seed_valid : equilateralSeed.Valid := by
  have base : seedBase.Valid := Stage.fromGrid_valid _ (Ruler.uniform_valid _ _)
  exact (seedBase.third_spec _ _ base).1

/-- Both histories have the whole equilateral seed as public frame. Only the
history in which the sender creates its base midpoint has an additional label.
The public inspection answers are identical in the two histories. -/
theorem hidden_midpoint :
    let seed := equilateralSeed
    let after := seed.insertAll sameAddress [baseMidpoint]
    view after.stage after.old = view seed id ∧
      (∃ p : after.stage.Point, ∀ q, p ≠ after.old q) ∧
      ¬ ∃ p : seed.Point, ∀ q : seed.Point, p ≠ id q := by
  refine ⟨(frame_through_placements equilateralSeed seed_valid [baseMidpoint]).2, ?_, ?_⟩
  · refine ⟨none, ?_⟩
    intro q
    change (none : Option equilateralSeed.Point) ≠ some q
    simp
  · rintro ⟨p, outside⟩
    exact outside p rfl

end RelationalCrypto.PrivateCreations
