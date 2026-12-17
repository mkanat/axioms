import ReasonProblem.Diagrams.LegalStock

/-! Creation can always give a new individual a fresh label. This is a naming
convention on the current stock. It needs no index into a sequence of earlier
decisions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

inductive Inside : Sign → Sign → Prop where
  | here (x) : Inside x x
  | left {t x} (y) : Inside t x → Inside t (fork x y)
  | right {t y} (x) : Inside t y → Inside t (fork x y)

variable {t x y z s i j : Sign}

theorem Inside.trans (u : Inside x y) (v : Inside y z) : Inside x z := by
  induction v with
  | here => exact u
  | left _ _ h => exact .left _ h
  | right _ _ h => exact .right _ h

theorem Inside.atTip (h : Inside t tip) : t = tip := by
  have k : ∀ {a b}, Inside a b → b = tip → a = tip := by
    intro a b g
    cases g with
    | here => exact id
    | left | right => exact fun e => (Raw.apart _ _ e.symm).elim
  exact k h rfl

theorem Inside.atFork (h : Inside t (fork x y)) :
    t = fork x y ∨ Inside t x ∨ Inside t y := by
  have k : ∀ {u v}, Inside u v → v = fork x y → u = fork x y ∨ Inside u x ∨ Inside u y := by
    intro u v g
    cases g with
    | here => exact Or.inl
    | left _ p => exact fun e => .inr (.inl ((Raw.parts e).1 ▸ p))
    | right _ p => exact fun e => .inr (.inr ((Raw.parts e).2 ▸ p))
  exact k h rfl

theorem finite (s : Sign) :
    (∀ y, ¬Inside (fork s y) s) ∧ (∀ x, ¬Inside (fork x s) s) := by
  induction s with
  | tip =>
    constructor <;> exact fun _ h => Raw.apart _ _ h.atTip.symm
  | fork a b l r =>
    have k : ∀ t, Inside (fork a b) t → ¬Inside t a ∧ ¬Inside t b :=
      fun _ h => ⟨fun v => l.1 b (h.trans v),fun v => r.2 a (h.trans v)⟩
    constructor
    · intro y h
      rcases h.atFork with e|p|p
      · exact l.1 b ((Raw.parts e).1.symm ▸ .here a)
      · exact (k _ (.left y (.here _))).1 p
      exact (k _ (.left y (.here _))).2 p
    intro x h
    rcases h.atFork with e|p|p
    · exact r.2 a ((Raw.parts e).2.symm ▸ .here b)
    · exact (k _ (.right x (.here _))).1 p
    exact (k _ (.right x (.here _))).2 p

theorem Listed.occurs (h : Listed s i) : ∃ x y, s = fork x y ∧ (Inside i x ∨ Inside i y) := by
  induction h with
  | here => exact ⟨_,_,rfl,.inl (.here _)⟩
  | more _ _ h =>
    obtain ⟨_,_,rfl,l|r⟩ := h
    · exact ⟨_,_,rfl,.inr (.left _ l)⟩
    exact ⟨_,_,rfl,.inr (.right _ r)⟩

theorem initially (i : Sign) : ¬Listed tip i := by
  intro h
  obtain ⟨_,_,e,_⟩ := h.occurs
  exact Raw.apart _ _ e

theorem fresh (s : Sign) : ¬Listed s s := by
  intro h
  obtain ⟨a,b,rfl,p⟩ := h.occurs
  exact p.elim ((finite a).1 b) ((finite b).2 a)

theorem creation (s : Sign) :
    ∃ i, ¬Listed s i ∧ Listed (fork i s) i ∧ ∀ j, Listed s j → Listed (fork i s) j :=
  ⟨s,fresh s,.here _ _,fun _ => .more _⟩

end Space

end ReasonProblem.Diagrams.Reflection
