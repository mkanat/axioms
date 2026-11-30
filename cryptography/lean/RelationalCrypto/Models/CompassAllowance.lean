import RelationalCrypto.Observer.CompassAllowance
import RelationalCrypto.Models.CompassChains

/-! Match an actually executed padded call to its public allowance. -/
open RelationalSpace RelationalTime
namespace RelationalCrypto.CompassProgram
open Intersections EvaluationCost

theorem allowance_length (mark : T) (initial : List T) (rounds : List R) :
    (allowance mark initial rounds).length = 2*rounds.length*(8*(initial.length+18*rounds.length)+1) := by
  simp [allowance,eightCopies,doubled,List.length_flatMap,List.map_const']
  ring

theorem inputAllowance_length (mark : T) (roles : List R) : (inputAllowance mark roles).length = 3 + roles.length := by
  simp [inputAllowance]; omega

private theorem remaining_length (xs : List T) (qs : List DifferenceTest) (fits : qs.length ≤ xs.length) :
    ∃ rest, remaining xs qs = some rest ∧ qs.length + rest.length = xs.length := by
  induction qs generalizing xs with
  | nil => exact ⟨xs,by cases xs <;> rfl,by simp⟩
  | cons q qs ih =>
    cases xs with
    | nil => simp at fits
    | cons x xs =>
      obtain ⟨rest,found,length⟩ := ih xs (by simpa using fits)
      exact ⟨rest,found,by simp; omega⟩

private theorem spend_equal (ask : Unit → Bool) (yes : ask () = true) (xs : List T) :
    spend ask xs = some (xs.map (fun _ => .equal)) := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [spend,yes,ih]

theorem pad_output (t : Frame M) (points : List t.Point) (qs : List DifferenceTest)
    (places : List T) (fits : qs.length ≤ places.length) :
    ∃ extra, pad places (Output.ofFrame t points qs) = some (Output.ofFrame t points (qs ++ extra)) ∧
      (∀ q ∈ extra, q = .equal) ∧ (qs ++ extra).length = places.length := by
  obtain ⟨rest,rem,length⟩ := remaining_length places qs fits
  let o := Ruler.origin t.catalog.steps
  let ask := fun () => inspect t.ops t.catalog (.equal,(o,o),(o,o))
  have yes : ask () = true := (equal_iff t.interp t.catalog _ _).mpr rfl
  refine ⟨rest.map (fun _ => .equal),?_,by simp,by simpa using length⟩
  unfold pad
  change (match remaining places qs with
    | none => none
    | some budget => match spend ask budget with
      | none => none
      | some extra => some (Output.ofFrame t points (qs ++ extra))) = _
  simp only [rem,spend_equal ask yes]

/-- Every completed call of the measured chain can be padded to exactly the
same public count at a fixed stock ceiling and depth, keeping its outputs. -/
theorem pad_chain (t : Frame M) (points : List t.Point) (qs : List DifferenceTest) (mark : T)
    (initial : List T) (rounds : List R) (N : ℕ) (covers : N ≤ initial.length)
    (work : qs.length ≤ 2*rounds.length*(8*(N+18*rounds.length)+1)) :
    ∃ padded, pad (allowance mark initial rounds) (Output.ofFrame t points qs) =
      some (Output.ofFrame t points padded) ∧
      padded.length = 2*rounds.length*(8*(initial.length+18*rounds.length)+1) := by
  have fits : qs.length ≤ (allowance mark initial rounds).length := by
    rw [allowance_length]
    exact work.trans (Nat.mul_le_mul_left _ (Nat.add_le_add_right (Nat.mul_le_mul_left 8
      (Nat.add_le_add_right covers _)) 1))
  obtain ⟨extra,done,_,size⟩ := pad_output t points qs _ fits
  exact ⟨qs ++ extra,done,size.trans (allowance_length ..)⟩

/-- A valid presentation supplies its interpretation and a public stock ceiling.
For fixed numbers of input roles and rounds, the padded evaluator returns the
requested components and the same completed inspection count on every run. -/
theorem presented_chain [DecidableEq S] [DecidableEq Alphabet] (mark separator : Alphabet)
    (words : List (List Alphabet)) (locations : List Location)
    (presented : List.Forall₂ (IntersectionPlacement.Presents mark separator) words locations)
    (rs : List (Round S K)) :
    ∃ (d : IntersectionPlacement.Drawing) (I : QuadraticTower.Interpretation d.ops),
      IntersectionPlacement.Drawing.seed.load mark separator words = some d ∧
      Function.Injective (coords I ∘ d.catalog.address) ∧
      d.inputs.map (coords I ∘ d.catalog.address) = locations.reverse ∧
      ∀ (f : S → Orientation d.catalog.Point) (state : S → d.catalog.Point) (keys : K → d.catalog.Point)
        (outputs : List S) (forward : Bool) (D : ℝ),
        let pos := coords I ∘ d.catalog.address
        (∀ i, ((f i).map pos).Valid) → (∀ i, ((f i).map pos).radius = D) →
        (∀ i, distanceSq (pos (state i)) (pos (f i).center) = D) →
        (∀ r ∈ rs, distanceSq (pos (keys r.anchor)) (pos (f r.driver).center) < D) →
        ∃ (t : Frame Unit) (ps : List t.Point) (qs : List DifferenceTest),
          ((chain rs f state keys outputs forward).run d.ops d.catalog id).bind
            (pad (allowance () (inputAllowance () words) rs)) = some (Output.ofFrame t ps qs) ∧
          ps.map t.pos = outputs.map (roundsValue (fun i => (f i).map pos) (pos ∘ keys) forward rs (pos ∘ state)) ∧
          qs.length = 2*rs.length*(8*(3+words.length+18*rs.length)+1) := by
  obtain ⟨d,loaded,I,inj,locations⟩ := IntersectionPlacement.Drawing.load_realizes presented
    IntersectionPlacement.Drawing.seed_realizes
  refine ⟨d,I,loaded,inj,by simpa using locations,?_⟩
  intro f state keys outputs forward D pos valid radii on inside
  let s : Frame Unit := ⟨_,d.ops,I,d.catalog,inj⟩
  obtain ⟨t,ps,qs,ran,whereAt,work⟩ := run_chain s rs f state keys outputs forward D valid radii on inside
  have size := ChordSwing.Scheduled.loaded_stock_bound mark separator words d loaded
  have fits : (heldPoints s.catalog.steps).length ≤ (inputAllowance () words).length := by
    rw [inputAllowance_length]; exact size
  obtain ⟨padded,finished,cost⟩ := pad_chain t ps qs () (inputAllowance () words) rs _ fits work
  refine ⟨t,ps,padded,?_,whereAt,by simpa only [inputAllowance_length] using cost⟩
  change ((chain rs f state keys outputs forward).run s.ops s.catalog id).bind _ = _
  rw [ran]; exact finished

end RelationalCrypto.CompassProgram
