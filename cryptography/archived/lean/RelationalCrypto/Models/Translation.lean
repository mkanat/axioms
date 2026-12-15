import RelationalCrypto.Observer.Translation
import RelationalCrypto.Compatibility
import RelationalCrypto.Models.Secrecy
import RelationalSpace.Constructible.PlaneConstructions

open RelationalSpace

namespace RelationalCrypto.Translation
open Intersections
variable {S : Set (Pair ℝ)} (closed : Closed S)

def encrypt (o k m : S) : S :=
  ⟨along m (diff k o) 1,translate_mem closed o.property k.property m.property⟩

/-- Identification with the standard action of a displacement on a point. -/
theorem action (o k m : S) : (encrypt closed o k m).val = (k.val -ᵥ o.val : Pair ℝ) +ᵥ m.val := by
  change along m (diff k o) 1 = (k.val-o.val)+m.val
  ext <;> dsimp [along,diff] <;> ring

theorem encrypt_origin (o k : S) : encrypt closed o k o = k := by
  apply Subtype.ext
  rw [action]
  change (k.val - o.val) + o.val = k.val
  abel

theorem place_spec (s : Frame M) (inside : s.domain ⊆ S) (o k m : s.Point) :
    let here (a : s.Point) : S := ⟨s.pos a,inside ⟨a,rfl⟩⟩
    let out := place s.ops s.catalog o k m
    let pos := coords s.interp ∘ out.stage.address
    Function.Injective pos ∧ (∀ p, pos (out.old p) = s.pos p) ∧
      pos out.point = (encrypt closed (here o) (here k) (here m)).val := by
  obtain ⟨valid,old,result⟩ := Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) s.catalog
    (atParameter s.ops (s.catalog.address m) (delta s.ops (s.catalog.address k) (s.catalog.address o)) s.ops.one) s.unique
  exact ⟨valid,old,result.trans (by simp [encrypt,s.interp.one,Frame.pos])⟩

theorem midpoint_iff (o k m c : S) :
    directedPoint o c (1/2) = directedPoint m k (1/2) ↔ c = encrypt closed o k m := by
  rw [← Subtype.coe_inj]
  simp only [Prod.ext_iff, directedPoint, along, diff, encrypt]
  constructor <;> rintro ⟨h₁,h₂⟩ <;> constructor <;> linarith

theorem decrypt (o k m : S) : encrypt closed k o (encrypt closed o k m) = m := by
  apply Subtype.ext
  rw [action,action]
  change (o.val-k.val) + ((k.val-o.val)+m.val) = m.val
  abel

theorem unique_key (o m c : S) : ∃! k, encrypt closed o k m = c := by
  let key := encrypt closed m c o
  have works : encrypt closed o key m = c := by
    apply Subtype.ext
    rw [action,show key.val = _ from action closed m c o]
    change ((c.val-m.val)+o.val-o.val)+m.val = c.val
    abel
  refine ⟨key,works,?_⟩
  intro k ok
  have diff_eq := (Compatibility.unique_translation (V := Pair ℝ) m.val c.val).unique
    ((action closed o k m).symm.trans (congrArg Subtype.val ok))
    ((action closed o key m).symm.trans (congrArg Subtype.val works))
  exact Subtype.ext (vsub_left_injective _ diff_eq)

/-- A single output retains both verdicts of every initially nonconstant
plaintext predicate, including predicates parameterized by public references. -/
theorem single_output_verdicts (o c : S) (P : S → Bool) (both : ∀ v, ∃ m, P m = v) :
    ∀ v, ∃ m k, P m = v ∧ encrypt closed o k m = c := by
  intro v
  obtain ⟨m, verdict⟩ := both v
  obtain ⟨k, hit, _⟩ := unique_key closed o m c
  exact ⟨m, k, verdict, hit⟩

/-- When the public output is the origin, the private parameter and message
are equally far from it. -/
theorem origin_output (o k m : S) (hit : encrypt closed o k m = o) :
    distanceSq o.val m.val = distanceSq o.val k.val := by
  have mid := (midpoint_iff closed o k m o).mpr hit.symm
  have eq := Prod.mk.inj mid
  dsimp [directedPoint,along,diff] at eq
  obtain ⟨h₁,h₂⟩ := eq
  have hx : o.val.1-m.val.1 = -(o.val.1-k.val.1) := by linarith
  have hy : o.val.2-m.val.2 = -(o.val.2-k.val.2) := by linarith
  dsimp [distanceSq,form,diff]
  rw [hx,hy]
  ring

/-- A known pair (a,b) gives the displacement at every point. Applying it
backward from any ciphertext recovers its plaintext by the same placement. -/
theorem known_pair_recovery (o k a b : S) (known : encrypt closed o k a = b) :
    encrypt closed a b = encrypt closed o k ∧
      ∀ m, encrypt closed b a (encrypt closed o k m) = m := by
  have forward : encrypt closed a b = encrypt closed o k := by
    subst b
    funext x
    apply Subtype.ext
    simp only [action]
    change ((k.val - o.val + a.val) - a.val) + x.val = (k.val - o.val) + x.val
    abel
  exact ⟨forward, fun m => by simpa only [forward] using decrypt closed a b m⟩

theorem reused_iff (o m n c d : S) :
    Compatibility.Reused (encrypt closed o) m n c d ↔ n.val - m.val = d.val - c.val := by
  constructor
  · rintro ⟨k,rfl,rfl⟩
    rw [action,action]
    change _ = ((k.val-o.val)+n.val)-((k.val-o.val)+m.val)
    abel
  · intro eq
    obtain ⟨k, hc, _⟩ := unique_key closed o m c
    refine ⟨k,hc,Subtype.ext ?_⟩
    have first := (action closed o k m).symm.trans (congrArg Subtype.val hc)
    rw [action]
    change (k.val-o.val)+m.val=c.val at first
    change (k.val-o.val)+n.val=d.val
    calc
      _ = ((k.val-o.val)+m.val) + (n.val-m.val) := by abel
      _ = c.val + (d.val-c.val) := by rw [first,eq]
      _ = _ := by abel

theorem reuse_leaks (o k : S) {m n : S} (ne : m ≠ n) :
    let c := encrypt closed o k m
    let d := encrypt closed o k n
    (domainComparison S).Congruent (c,d) (m,n) ∧ domainParallel c d m n := by
  intro c d
  have dir : diff d c = diff n m := (reused_iff closed o m n c d).mp ⟨k,rfl,rfl⟩ |>.symm
  have distinct : c ≠ d := fun eq => ne (by simpa [c,d,decrypt] using congrArg (encrypt closed k o) eq)
  constructor
  · apply (domain_congruent ..).mpr
    apply (sq_eq_sq₀ dist_nonneg dist_nonneg).mp
    rw [dist_comm (euclidean c),dist_comm (euclidean m),euclidean_dist_sq,euclidean_dist_sq]
    exact congrArg form dir
  · apply (domainParallel_iff closed distinct ne).mpr
    rw [dir]; dsimp [det]; ring

/-- The ciphertext-only transcript starts with a presentation depending on
the output position alone. Postulate E permits all message–key pairs. -/
theorem regimeOne (o : S) (present : S → I) (publicReply : Transcript.Horizon → Transcript.View I (A × R) → A → R)
    (choose : P → Transcript.Horizon → Transcript.View I (A × R) → Transcript.Next A)
    (t : S → Bool) (both : ∀ b, ∃ m, t m = b) :
    (Transcript.Protocol.ciphertextOnly (fun w : S × S => present (encrypt closed o w.2 w.1)) publicReply choose).Unrecoverable (fun w => t w.1) := by
  apply Transcript.Protocol.ciphertextOnly_unrecoverable
  intro w value
  obtain ⟨m,hm⟩ := both value
  obtain ⟨k,hk,_⟩ := unique_key closed o m (encrypt closed o w.2 w.1)
  exact ⟨(m,k),congrArg present hk,hm⟩

include closed in
/-- Both disk verdicts have nonorigin witnesses in the generated plane.
Use the midpoint of the radius for the inside case and its endpoint for the rim. -/
private theorem disk_witnesses (o r : S) (nonzero : o ≠ r) (v : Bool) :
    ∃ m : S, m ≠ o ∧
      RelationalTime.DifferenceTest.answer (domainComparison S) (.less, (m,o), (o,r)) = v := by
  let := (domainComparison S).decidableLt
  have positive : 0 < dist (euclidean o) (euclidean r) :=
    dist_pos.mpr (fun eq => nonzero (Subtype.ext (euclidean_injective eq)))
  cases v with
  | false =>
    refine ⟨r, nonzero.symm, Bool.eq_false_iff.mpr (fun yes => ?_)⟩
    have h := of_decide_eq_true yes
    change dist (euclidean r) (euclidean o) < dist (euclidean o) (euclidean r) at h
    rw [dist_comm] at h
    exact lt_irrefl _ h
  | true =>
    let m : S := ⟨_, midpoint_mem closed o.property r.property⟩
    have dist_eq : dist (euclidean m) (euclidean o) = dist (euclidean o) (euclidean r) / 2 := by
      change dist (euclidean (directedPoint o r (1/2))) _ = _
      rw [midpoint_interpretation, dist_midpoint_left]
      norm_num [div_eq_inv_mul]
    refine ⟨m, ?_, decide_eq_true ?_⟩
    · intro eq
      rw [eq, dist_self] at dist_eq
      linarith
    · change dist (euclidean m) (euclidean o) < dist (euclidean o) (euclidean r)
      linarith

/-- Exact forward-call count for the disk task on a repeated nonorigin target.
At every public ciphertext both verdicts survive before a query. A single fresh
query at the origin supplies the input to a correct disk test on every instance. -/
theorem repeated_disk_one_call (o r : S) (nonzero : o ≠ r) :
    let verdict := fun m : S => RelationalTime.DifferenceTest.answer (domainComparison S) (.less,(m,o),(o,r))
    (∀ (c : S) (v : Bool), ∃ m k : S, m ≠ o ∧
      [m,m].map (encrypt closed o k) = [c,c] ∧ verdict m = v) ∧
    (∀ k m : S, m ≠ o → o ∉ [m,m] ∧
      verdict (encrypt closed (encrypt closed o k o) o (encrypt closed o k m)) = verdict m) := by
  intro verdict
  constructor
  · intro c v
    obtain ⟨m,hm,hv⟩ := disk_witnesses closed o r nonzero v
    obtain ⟨k,hk,_⟩ := unique_key closed o m c
    exact ⟨m,k,hm,by simp [hk],hv⟩
  · intro k m hm
    exact ⟨by simp [Ne.symm hm],by rw [encrypt_origin,decrypt]⟩

/-- From any ciphertext pair alone, the location of the first plaintext
relative to a public disk remains undecidable, including for repeated outputs.
The public initial presentation depends only on the two output positions. -/
theorem reused_disk_unrecoverable (o r : S) (nonzero : o ≠ r) (present : S × S → I)
    (publicReply : Transcript.Horizon → Transcript.View I (A × R) → A → R)
    (choose : P → Transcript.Horizon → Transcript.View I (A × R) → Transcript.Next A) :
    let output := fun w : (S × S) × S =>
      present (encrypt closed o w.2 w.1.1, encrypt closed o w.2 w.1.2)
    (Transcript.Protocol.ciphertextOnly output publicReply choose).Unrecoverable (fun w =>
      RelationalTime.DifferenceTest.answer (domainComparison S) (.less, (w.1.1,o), (o,r))) := by
  apply Transcript.Protocol.ciphertextOnly_unrecoverable
  rintro ⟨⟨a,b⟩,key⟩ v
  obtain ⟨m, _, verdict⟩ := disk_witnesses closed o r nonzero v
  obtain ⟨k, first, _⟩ := unique_key closed o m (encrypt closed o key a)
  let n := encrypt closed k o (encrypt closed o key b)
  exact ⟨((m,n),k), congrArg present (Prod.ext first (decrypt closed k o _)), verdict⟩

section PendingCall
open RelationalTime Transcript

private abbrev Question (P : Type) := DifferenceTest × (P × P) × (P × P)

/-- With all messages admissible, any first forward input can coincide with
the hidden target at this same public ciphertext. -/
theorem first_forward_may_hit (o c q : S) (reply : Reply S F) :
    ∃ k, encrypt closed o k q = c ∧
      ¬ Fresh id [q] [((.forward q : Action S S Unit), reply)] := by
  obtain ⟨k, output, _⟩ := unique_key closed o q c
  exact ⟨k, output, by rw [fresh_forward]; simp⟩

/-- For a single public target ciphertext, a completed inverse call at a
different position supplies a known pair and preserves forward freshness. -/
theorem off_target_inverse [DecidableEq S] (o k m b : S) (off : b ≠ encrypt closed o k m)
    (spent : List Unit) (visible : F) :
    let a := encrypt closed k o b
    Grade.permits .chosenInverse id [encrypt closed o k m] true (.inverse b : Action S S Unit) = true ∧
    Fresh id [m] [((.inverse b : Action S S Unit), Reply.completed a spent visible)] ∧
    encrypt closed a b = encrypt closed o k := by
  exact ⟨by simp [Grade.permits, off], by simp [Fresh],
    (known_pair_recovery closed o k _ b (decrypt closed k o b)).1⟩

/-- The first forward query is at the public origin. While the oracle repeats
the same public equality test, every nonorigin message still has a compatible
key, the same pending observation, and a fresh query. -/
theorem fixed_padding_keeps_plaintexts (o r c : S) (padding budget : List Unit)
    (waiting : budget.length < padding.length) (tail : S → List (Question S))
    (publicHistory : List Unit → F) (m : S) (admissible : m ≠ o) :
    ∃ k, encrypt closed o k m = c ∧
      (observeCall (some budget) (padding.map (fun _ => (.equal, (o,r), (o,r))) ++ tail k)
        (encrypt closed o k o) publicHistory).1 = .pending budget (publicHistory budget) ∧
      Fresh id [m] [((.forward o : Action S S Unit), (.pending budget (publicHistory budget) : Reply S F))] := by
  obtain ⟨k, encrypts, _⟩ := unique_key closed o m c
  refine ⟨k, encrypts, (pending_iff ..).mpr ⟨?_, rfl⟩, ?_⟩
  · simp only [List.length_append, List.length_map]
    omega
  · rw [fresh_forward]
    exact ⟨by simpa only [id_eq, List.mem_singleton] using admissible.symm, by simp [Fresh]⟩

/-- Two equal ciphertexts also permit both disk verdicts through the common
public delay. Both target entries are admissible and the origin query is fresh. -/
theorem pending_repeated_disk (o r c : S) (nonzero : o ≠ r) (padding budget : List Unit)
    (waiting : budget.length < padding.length) (tail : S → List (Question S))
    (publicHistory : List Unit → F) (v : Bool) :
    ∃ m k, DifferenceTest.answer (domainComparison S) (.less, (m,o), (o,r)) = v ∧
      [m,m].map (encrypt closed o k) = [c,c] ∧
      (observeCall (some budget) (padding.map (fun _ => (.equal, (o,r), (o,r))) ++ tail k)
        (encrypt closed o k o) publicHistory).1 = .pending budget (publicHistory budget) ∧
      Fresh id [m,m] [((.forward o : Action S S Unit), (.pending budget (publicHistory budget) : Reply S F))] := by
  obtain ⟨m, nonorigin, verdict⟩ := disk_witnesses closed o r nonzero v
  obtain ⟨k, output, pending, _⟩ :=
    fixed_padding_keeps_plaintexts closed o r c padding budget waiting tail publicHistory m nonorigin
  exact ⟨m, k, verdict, by simp [output], pending, by rw [fresh_forward]; simp [Fresh, nonorigin.symm]⟩

private theorem disk_answer_at_origin (o r k m : S) (admissible : m ≠ o)
    (atOrigin : encrypt closed o k m = o) :
    let read := DifferenceTest.answer (domainComparison S)
    read (.less, (o,k), (o,r)) = read (.less, (m,o), (o,r)) := by
  have tie := (reuse_leaks closed o k admissible).1
  rw [atOrigin, encrypt_origin] at tie
  have equiv := (domainComparison S).lt_congr tie
    ((domainComparison S).congruent_equivalence.refl (o,r))
  apply Bool.eq_iff_iff.mpr
  simpa only [DifferenceTest.answer, decide_eq_true_eq] using equiv

/-- The actual observation after the first inspection of the marker implementation. -/
noncomputable def markerReply (inside outside : P) (o r k : S) (tail : List (Question S)) :
    Reply S (Option P) :=
  let read := DifferenceTest.answer (domainComparison S)
  let test : Question S := (.less, (o,k), (o,r))
  let changes := fun (spent : List Unit) =>
    if spent.isEmpty then none else some (if read test then inside else outside)
  (observeCall (some [()]) (test :: (.equal, (o,r), (o,r)) :: tail)
    (encrypt closed o k o) changes).1

private theorem markerReply_eq (inside outside : P) (o r k : S) (tail : List (Question S)) :
    markerReply closed inside outside o r k tail = .pending [()] (some
      (if DifferenceTest.answer (domainComparison S) (.less, (o,k), (o,r)) then inside else outside)) := rfl

/-- With the ciphertext at the origin, the shift length is the distance from
the message to the origin. Read the identity of a marker presented after the
first inspection, while at least one further inspection still remains. -/
theorem pending_disk_verdict [DecidableEq P] (inside outside : P) (distinct : inside ≠ outside)
    (o r k m : S) (admissible : m ≠ o) (atOrigin : encrypt closed o k m = o)
    (tail : List (Question S)) :
    let reply := markerReply closed inside outside o r k tail
    (match reply with
      | .pending _ (some marker) => some (decide (marker = inside))
      | _ => none) = some (DifferenceTest.answer (domainComparison S) (.less, (m,o), (o,r))) := by
  dsimp only
  rw [markerReply_eq, disk_answer_at_origin closed o r k m admissible atOrigin]
  cases DifferenceTest.answer (domainComparison S) (.less, (m,o), (o,r)) <;> simp [distinct.symm]

/-- For either marker, exchange a nonorigin message with its shift point.
The two laws differ at the origin but produce the same ciphertext and the
same pending observation. Both messages are valid for the fresh origin query. -/
theorem marker_leaves_two_laws (inside outside : P) (o r : S) (nonzero : o ≠ r)
    (tail : S → List (Question S)) (v : Bool) :
    ∃ m k, m ≠ o ∧ k ≠ o ∧ encrypt closed o k ≠ encrypt closed o m ∧
      encrypt closed o k m = o ∧ encrypt closed o m k = o ∧
      markerReply closed inside outside o r k (tail k) = .pending [()] (some (if v then inside else outside)) ∧
      markerReply closed inside outside o r m (tail m) = .pending [()] (some (if v then inside else outside)) := by
  obtain ⟨m, nonorigin, verdict⟩ := disk_witnesses closed o r nonzero v
  obtain ⟨k, atOrigin, _⟩ := unique_key closed o m o
  have offset := (action closed o k m).symm.trans (congrArg Subtype.val atOrigin)
  change k.val - o.val + m.val = o.val at offset
  have reverse : encrypt closed o m k = o := by
    apply Subtype.ext
    rw [action]
    change m.val - o.val + k.val = o.val
    exact (show m.val - o.val + k.val = k.val - o.val + m.val by abel).trans offset
  have keyNonorigin : k ≠ o := by
    intro eq
    subst k
    exact nonorigin (by simpa using (encrypt_origin closed o m).symm.trans reverse)
  have different : k ≠ m := by
    rintro rfl
    apply nonorigin
    apply Subtype.ext
    obtain ⟨hx, hy⟩ := Prod.ext_iff.mp offset
    exact Prod.ext (by change k.val.1 - o.val.1 + k.val.1 = o.val.1 at hx; linarith)
      (by change k.val.2 - o.val.2 + k.val.2 = o.val.2 at hy; linarith)
  have sameOrder := (domainComparison S).lt_congr ((domainComparison S).reverse o m)
    ((domainComparison S).congruent_equivalence.refl (o,r))
  have swapped : DifferenceTest.answer (domainComparison S) (.less, (o,m), (o,r)) = v := by
    apply Eq.trans _ verdict
    apply Bool.eq_iff_iff.mpr
    simpa only [DifferenceTest.answer, decide_eq_true_eq] using sameOrder
  refine ⟨m, k, nonorigin, keyNonorigin, fun eq => different ?_, atOrigin, reverse, ?_, ?_⟩
  · simpa only [encrypt_origin] using congrFun eq o
  · rw [markerReply_eq, disk_answer_at_origin closed o r k m nonorigin atOrigin, verdict]
  · rw [markerReply_eq, swapped]

end PendingCall

end RelationalCrypto.Translation
