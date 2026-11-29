import RelationalCrypto.Observer.Ruler

/-! Finitely many creations carrying construction records. Changing the form of
a record leaves its creation in place. Insertion checks all existing creations. -/

namespace RelationalCrypto

universe u v w

structure Catalog (M : Type u) (A : Type v) where
  steps : List M
  address : Ruler.Point steps → A
  mark : M

namespace Catalog

variable {M : Type u} {A : Type v} {B : Type w}
abbrev Point (s : Catalog M A) := Ruler.Point s.steps

def map (s : Catalog M A) (f : A → B) : Catalog M B :=
  ⟨s.steps, fun p => f (s.address p), s.mark⟩

structure Placement (s : Catalog M A) where
  stage : Catalog M A
  old : s.Point → stage.Point
  point : stage.Point

def insert (s : Catalog M A) (same : A → A → Bool) (r : A) : Placement s :=
  match Ruler.findPoint s.steps (fun p => same (s.address p) r) with
  | some p => ⟨s, id, p⟩
  | none =>
    let addr : Option s.Point → A := fun p => p.elim r s.address
    ⟨⟨s.mark :: s.steps, addr, s.mark⟩, some, none⟩

structure Placements (s : Catalog M A) where
  stage : Catalog M A
  old : s.Point → stage.Point
  points : List stage.Point

def insertAll (s : Catalog M A) (same : A → A → Bool) : List A → Placements s
  | [] => ⟨s, id, []⟩
  | r :: rest =>
    let first := s.insert same r
    let more := first.stage.insertAll same rest
    ⟨more.stage, more.old ∘ first.old, more.old first.point :: more.points⟩

end Catalog
end RelationalCrypto
