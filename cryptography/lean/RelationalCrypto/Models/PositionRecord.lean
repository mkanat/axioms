import RelationalCrypto.Observer.PositionMessage
import RelationalCrypto.Observer.InspectionWork
import RelationalSpace.Constructible.PlaneConstructions
import RelationalSpace.Constructible.GeneratedPlane

open RelationalSpace

namespace RelationalCrypto.Communication
open Intersections QuadraticTower

/-- When the public instruction identifies the midpoint, its congruence
verdict and a direct inspection agree. The two execution traces differ. -/
theorem supplied_midpoint_verdict {S : Set (Pair ℝ)} (closed : Closed S) (o b : S) :
    let m : S := ⟨_,midpoint_mem closed o.property b.property⟩
    let read := RelationalTime.DifferenceTest.answer (domainComparison S)
    (RelationalTime.checkCongruence (m,o) (m,b)).run read = (true,[(.equal,(m,o),(m,b))]) ∧
      (RelationalTime.InspectionTree.verdict true).run read = (true,[]) := by
  intro m read
  have tie := ((domain_midpoint_iff closed o b m).mpr (midpoint_interpretation o b)).2
  have spec := RelationalTime.checkCongruence_spec (domainComparison S) (m,o) (m,b)
  exact ⟨Prod.ext (spec.1.mpr tie) spec.2,rfl⟩

/-- With the four addresses already available in a common catalog, the exact
record operations answer either geometric question without a local inspection.
Asking the same question directly appends one inspection to the trace. -/
theorem supplied_records_verdict (s : Frame M) (test : RelationalTime.DifferenceTest)
    (p q : s.Point × s.Point) :
    let record := match test with
      | .less => less s.ops s.catalog p q
      | .equal => equal s.ops s.catalog p q
    let read := RelationalTime.DifferenceTest.answer (comparison s.interp s.catalog s.unique)
    let direct := RelationalTime.InspectionTree.inspect (test,p,q) .verdict
    (RelationalTime.InspectionTree.verdict record).run read = (record,[]) ∧
      direct.run read = (record,[(test,p,q)]) := by
  refine ⟨rfl,?_⟩
  refine Prod.ext ?_ rfl
  apply Bool.eq_iff_iff.mpr
  cases test with
  | less =>
    change decide (less s.ops s.catalog p q = true) = true ↔ less s.ops s.catalog p q = true
    exact decide_eq_true_iff
  | equal =>
    let C := comparison s.interp s.catalog s.unique
    let : Decidable (C.Congruent p q) := C.decidableCongruent p q
    change decide (C.Congruent p q) = true ↔ equal s.ops s.catalog p q = true
    rw [decide_eq_true_eq,equal_iff s.interp]
    change (¬ less s.ops s.catalog p q = true) ∧ (¬ less s.ops s.catalog q p = true) ↔ _
    rw [less_iff s.interp,less_iff s.interp,not_lt,not_lt]
    exact ⟨fun h => le_antisymm h.2 h.1,fun eq => ⟨eq.ge,eq.le⟩⟩

/-- Interpretation of a finite description. A real point appears only on the
verification side of the correspondence. -/
inductive Describes : {D : Type} → (D → ℝ) → Description D → Pair ℝ → Prop where
  | point {D : Type} (v : D → ℝ) (p : Pair D) : Describes v (.point p) (v p.1, v p.2)
  | radical {D : Type} {v : D → ℝ} {r : D} {rest : Description (D × D)} {x}
      (positive : 0 < v r)
      (more : Describes (fun p => v p.1 + v p.2 * Real.sqrt (v r)) rest x) :
      Describes v (.radical r rest) x

theorem readMarks_val {C M : Type} {A : Arithmetic C} (I : Interpretation A) (r : RatioPlane.Record M) :
    I.val (readMarks A r) = (r.value : ℝ) := by
  have sum (xs : List M) : I.val (markSum A xs) = xs.length := by
    induction xs with
    | nil => simp [markSum,I.zero]
    | cons _ xs ih => simp [markSum,I.add,I.one,ih,add_comm]
  simp [readMarks,sub,I.mul,I.add,I.neg,I.inv,sum,RatioPlane.Record.value,
    RatioPlane.Record.denominator, div_eq_mul_inv, sub_eq_add_neg]

theorem replay_exact {D : Type} {v : D → ℝ} {record : Description D} {x : Pair ℝ}
    (spec : Describes v record x) {C M : Type} {A : Arithmetic C} (I : Interpretation A)
    (s : Catalog M (Pair C)) (unique : Function.Injective (coords I ∘ s.address))
    (read : D → C) (agrees : ∀ d, I.val (read d) = v d) :
    ∃ out, replay record A s read = some out ∧ ∃ J : Interpretation out.ops,
      Function.Injective (coords J ∘ out.catalog.address) ∧
      (∀ p, coords J (out.catalog.address (out.old p)) = coords I (s.address p)) ∧
      coords J (out.catalog.address out.point) = x := by
  induction spec generalizing C with
  | point v p =>
    obtain ⟨inj,old,here⟩ := Catalog.insert_spec (coords I) _ (same_iff I) s (read p.1,read p.2) unique
    exact ⟨_,rfl,I,inj,old,here.trans (Prod.ext (agrees _) (agrees _))⟩
  | @radical D v r rest x positive _ ih =>
    have pos : 0 < I.val (read r) := (agrees r) ▸ positive
    let J := adjoinValues (read r) I pos
    have kept (p : s.Point) : coords J ((s.map (lift A)).address p) = coords I (s.address p) :=
      coords_lift I (read r) pos _
    have inj := lift_catalog_injective I s (read r) pos unique
    have readPair (d : D × D) : J.val (read d.1,read d.2) = v d.1 + v d.2 * Real.sqrt (v r) := by
      change I.val _ + I.val _ * Real.sqrt (I.val _) = _
      rw [agrees,agrees,agrees]
    obtain ⟨out,run,K,distinct,old,here⟩ := ih J _ inj _ readPair
    refine ⟨⟨out.Coeff,out.ops,out.catalog,out.old,out.point⟩,?_,K,distinct,fun p => (old p).trans (kept p),here⟩
    simp [replay, (I.pos _).mpr pos, run]

/-- Every coefficient table built by a run from the seed has a finite prefix
that interprets its entries using the original seed marks. -/
private theorem describe_from_run {s : Frame Unit} (h : Frame.Run Frame.seed s) :
    ∀ (rest : Description s.Coeff) x, Describes s.interp.val rest x →
      ∃ record : Description (RatioPlane.Record Unit), Describes Frame.seed.interp.val record x := by
  induction h with
  | start => exact fun rest _ spec => ⟨rest,spec⟩
  | @step t _ i ih =>
    intro rest x spec
    have pos := (construct_spec t.interp t.catalog i.left i.right t.unique i.out i.performed).choose
    exact ih (.radical i.out.radicand rest) x (.radical pos spec)

/-- A finite public description exists for every position constructible from the
shared seed. It can be read in any recipient's catalog in the same seed frame. -/
theorem generated_has_description {x : Pair ℝ} (h : x ∈ generated Frame.seed.domain) :
    ∃ record : Description (RatioPlane.Record Unit), Describes Frame.seed.interp.val record x := by
  obtain ⟨s,run,p,rfl⟩ := (Frame.reachable_iff Frame.seed x).mpr h
  exact describe_from_run run (.point (s.catalog.address p)) (s.pos p) (.point _ _)

theorem receive_in_frame {M : Type} (s : Frame M) {record : Description (RatioPlane.Record Unit)}
    {x : Pair ℝ} (spec : Describes Frame.seed.interp.val record x) :
    ∃ out, replay record s.ops s.catalog (readMarks s.ops) = some out ∧ ∃ J : Interpretation out.ops,
      Function.Injective (coords J ∘ out.catalog.address) ∧
      (∀ p, coords J (out.catalog.address (out.old p)) = s.pos p) ∧ coords J (out.catalog.address out.point) = x :=
  replay_exact spec s.interp s.catalog s.unique _ (readMarks_val s.interp)

namespace PositionMessage

private theorem description_unique {D : Type} {v : D → ℝ} {d : Description D} {x y : Pair ℝ}
    (hx : Describes v d x) (hy : Describes v d y) : x = y := by
  induction hx with
  | point => cases hy; rfl
  | radical _ _ ih => cases hy with | radical _ inner => exact ih inner

theorem recognizes_iff {D C : Type} {A : Arithmetic C} (I : Interpretation A) (d : Description D)
    (v : D → ℝ) (read : D → C) (agree : ∀ a, I.val (read a) = v a) (x : Pair C) :
    recognizes d A read x = true ↔ Describes v d (coords I x) := by
  induction d generalizing C with
  | point p =>
    rw [recognizes, same_iff I]
    change (I.val (read p.1), I.val (read p.2)) = _ ↔ _
    rw [agree,agree]
    have onlyPoint {y : Pair ℝ} (h : Describes v (.point p) y) : (v p.1,v p.2) = y := by cases h; rfl
    exact ⟨fun eq => eq ▸ Describes.point v p,onlyPoint⟩
  | radical r rest ih =>
    by_cases pos : 0 < v r
    · have hr : 0 < I.val (read r) := (agree r) ▸ pos
      let J := adjoinValues (read r) I hr
      have pair (p : _ × _) : J.val (read p.1,read p.2) = v p.1 + v p.2 * Real.sqrt (v r) := by
        change I.val _ + I.val _ * Real.sqrt (I.val _) = _
        rw [agree,agree,agree]
      simp only [recognizes,(I.pos _).mpr hr,Bool.true_and]
      rw [ih J _ _ pair, show coords J (lift A x) = _ from coords_lift I (read r) hr x]
      exact ⟨.radical pos,fun h => by cases h with | radical _ inner => exact inner⟩
    · have no : A.pos (read r) = false := Bool.eq_false_iff.mpr (fun h => pos (agree r ▸ (I.pos _).mp h))
      simp only [recognizes,no,Bool.false_and,Bool.false_eq_true,false_iff]
      intro h
      cases h with | radical h _ => exact pos h

theorem accepts_iff {C : Type} {A : Arithmetic C} (I : Interpretation A) (x : Pair C) (w : List Token) :
    accepts A x w = true ↔ ∃ d, decode w = some d ∧ Describes Frame.seed.interp.val d (coords I x) := by
  cases h : decode w with
  | none => simp [accepts,h]
  | some d =>
    simp only [accepts,h,Option.some.injEq,exists_eq_left',recognizes_iff I d Frame.seed.interp.val _ (readMarks_val I)]
    exact Iff.rfl

private theorem find_accepts {accept : List Token → Bool} {ws} {d w : List Token}
    (h : firstThrough accept ws d = some w) : accept w = true := by
  induction d generalizing ws with
  | nil => exact List.find?_some h
  | cons _ more ih =>
    cases found : ws.find? accept with
    | some v => simp [firstThrough,found] at h; exact h ▸ List.find?_some found
    | none => apply ih; simpa [firstThrough,found] using h

private theorem search_of_firstThrough {accept : List Token → Bool} {layer} {depth word : List Token}
    (found : firstThrough accept layer depth = some word) : search accept layer = some word := by
  induction depth generalizing layer with
  | nil => rw [search.eq_1, show layer.find? accept = some word from found]
  | cons t more ih =>
    rw [search.eq_1]
    cases hit : layer.find? accept with
    | some w => simpa [firstThrough, hit] using found
    | none => exact ih (by simpa [firstThrough, hit] using found)

private theorem enough_depth {accept : List Token → Bool} {ws : List (List Token)}
    (suffix : List Token) {w : List Token} (held : w ∈ ws) (good : accept (suffix ++ w) = true) :
    ∃ result, firstThrough accept ws suffix = some result := by
  induction suffix using List.reverseRecOn generalizing w ws with
  | nil =>
    cases found : ws.find? accept with
    | some r => exact ⟨r,found⟩
    | none => exact ((List.find?_eq_none.mp found w held) good).elim
  | append_singleton init last ih =>
    have mem : last :: w ∈ nextWords ws := by
      apply List.mem_flatMap.mpr
      exact ⟨w,held,by cases last <;> simp⟩
    obtain ⟨r,hr⟩ := ih mem (by simpa [List.append_assoc] using good)
    have sameDepth (a b : List Token) (eq : a.length = b.length) (layer : List (List Token)) :
        firstThrough accept layer a = firstThrough accept layer b := by
      induction a generalizing layer b with
      | nil => have : b = [] := List.length_eq_zero_iff.mp eq.symm; subst b; rfl
      | cons head tail step =>
        cases b with
        | nil => simp at eq
        | cons head' tail' =>
          simp only [List.length_cons, Nat.add_right_cancel_iff] at eq
          simp only [firstThrough, step tail' eq (nextWords layer)]
    rw [sameDepth (init ++ [last]) (last :: init) (by simp) ws]
    cases found : ws.find? accept with
    | some v => exact ⟨v,by simp [firstThrough,found]⟩
    | none => exact ⟨r,by simp [firstThrough,found,hr]⟩

/-- The sender can compute a public word even when its original description
contains private intermediate choices. The search returns a valid description. -/
theorem publicWord_exact {C : Type} {A : Arithmetic C} (I : Interpretation A) (x : Pair C)
    (known : Description (RatioPlane.Record Unit)) (valid : Describes Frame.seed.interp.val known (coords I x)) :
    ∃ w, publicWord A x known = some w ∧ ∃ d, decode w = some d ∧ Describes Frame.seed.interp.val d (coords I x) := by
  have good := (accepts_iff I x (encode known)).mpr ⟨known,decode_encode known,valid⟩
  obtain ⟨w,found⟩ := enough_depth (ws := [[]]) (w := []) (encode known) List.mem_cons_self (by simpa using good)
  exact ⟨w,found,(accepts_iff I x w).mp (find_accepts found)⟩

private theorem first_agrees (accept : List Token → Bool) (ws : List (List Token))
    (a b : List Token) {p q} (ha : firstThrough accept ws a = some p) (hb : firstThrough accept ws b = some q) :
    p = q := by
  cases h : ws.find? accept with
  | some w =>
    have result (d : List Token) : firstThrough accept ws d = some w := by cases d <;> simp [firstThrough,h]
    exact Option.some.inj (ha.symm.trans ((result a).trans ((result b).symm.trans hb)))
  | none =>
    cases a with
    | nil => simp [firstThrough,h] at ha
    | cons _ a =>
      cases b with
      | nil => simp [firstThrough,h] at hb
      | cons _ b =>
        exact first_agrees accept (nextWords ws) a b (by simpa [firstThrough,h] using ha) (by simpa [firstThrough,h] using hb)
termination_by a.length

/-- Two senders in the same frame produce exactly the same word for a position,
even with different coefficient records, private catalogs, and search bounds. -/
theorem publicWord_agrees {C E : Type} {A : Arithmetic C} {B : Arithmetic E}
    (I : Interpretation A) (J : Interpretation B) (x : Pair C) (y : Pair E) (samePos : coords I x = coords J y)
    (d e : Description (RatioPlane.Record Unit)) {p q} (hp : publicWord A x d = some p)
    (hq : publicWord B y e = some q) : p = q := by
  have same : accepts A x = accepts B y := by
    funext w; apply Bool.eq_iff_iff.mpr
    rw [accepts_iff I,accepts_iff J,samePos]
  unfold publicWord at hp hq
  rw [same] at hp
  exact first_agrees _ _ _ _ hp hq

/-- The public presentations coincide exactly when the two local positions
coincide in the shared frame. The actual send procedures need no search bound. -/
theorem sendPosition_eq_iff {M N : Type} (s : Frame M) (t : Frame N) (p : s.Point) (q : t.Point)
    (hp : s.pos p ∈ generated Frame.seed.domain) (hq : t.pos q ∈ generated Frame.seed.domain) :
    sendPosition s.ops (s.catalog.address p) = sendPosition t.ops (t.catalog.address q) ↔
      s.pos p = t.pos q := by
  obtain ⟨d, hd⟩ := generated_has_description hp
  obtain ⟨e, he⟩ := generated_has_description hq
  obtain ⟨w, sw, a, aw, ax⟩ := publicWord_exact s.interp (s.catalog.address p) d hd
  obtain ⟨v, tv, b, bv, byPos⟩ := publicWord_exact t.interp (t.catalog.address q) e he
  rw [sendPosition, sendPosition, search_of_firstThrough sw, search_of_firstThrough tv, Option.some.injEq]
  constructor
  · rintro rfl
    cases Option.some.inj (aw.symm.trans bv)
    exact description_unique ax byPos
  · intro same
    exact publicWord_agrees s.interp t.interp _ _ same d e sw tv

/-- A sender can specify every reachable point using just the two shared
creation roles. The receiver needs no label or construction history private to
the sender. Positions in both catalogs are interpreted in the ordered seed. -/
theorem exchange {M N : Type} (sender : Frame M) (recipient : Frame N) (p : sender.Point)
    (publicDomain : sender.pos p ∈ generated Frame.seed.domain)
    (mark separator : recipient.Point) (distinct : mark ≠ separator) :
    ∃ word, sendPosition sender.ops (sender.catalog.address p) = some word ∧
      ∃ out, receive recipient.ops recipient.catalog mark separator (present mark separator word) = some out ∧
        ∃ J : Interpretation out.ops, Function.Injective (coords J ∘ out.catalog.address) ∧
          (∀ q, coords J (out.catalog.address (out.old q)) = recipient.pos q) ∧
          coords J (out.catalog.address out.point) = sender.pos p := by
  obtain ⟨bound,spec⟩ := generated_has_description publicDomain
  obtain ⟨word,sent,d,parsed,exactPos⟩ := publicWord_exact sender.interp (sender.catalog.address p) bound spec
  obtain ⟨out,copy,info⟩ := receive_in_frame recipient exactPos
  exact ⟨word,search_of_firstThrough sent,out,by simp [receive,observe_present _ _ distinct,parsed,copy],info⟩

end PositionMessage
end RelationalCrypto.Communication
