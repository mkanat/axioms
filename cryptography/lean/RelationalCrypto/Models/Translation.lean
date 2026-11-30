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

section PendingCall
open RelationalTime Transcript

private abbrev Question (P : Type) := DifferenceTest × (P × P) × (P × P)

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

/-- With the ciphertext at the origin, the shift length is the distance from
the message to the origin. Read the identity of a marker presented after the
first inspection, while at least one further inspection still remains. -/
theorem pending_disk_verdict [DecidableEq P] (inside outside : P) (distinct : inside ≠ outside)
    (o r k m : S) (admissible : m ≠ o) (atOrigin : encrypt closed o k m = o)
    (tail : List (Question S)) :
    let read := DifferenceTest.answer (domainComparison S)
    let test : Question S := (.less, (o,k), (o,r))
    let changes := fun (spent : List Unit) =>
      if spent.isEmpty then none else some (if read test then inside else outside)
    let reply := (observeCall (some [()]) (test :: (.equal, (o,r), (o,r)) :: tail)
      (encrypt closed o k o) changes).1
    (match reply with
      | .pending _ (some marker) => some (decide (marker = inside))
      | _ => none) = some (read (.less, (m,o), (o,r))) := by
  have tie := (reuse_leaks closed o k admissible).1
  rw [atOrigin, encrypt_origin] at tie
  have equiv := (domainComparison S).lt_congr tie
    ((domainComparison S).congruent_equivalence.refl (o,r))
  have same : DifferenceTest.answer (domainComparison S) (.less, (o,k), (o,r)) =
      DifferenceTest.answer (domainComparison S) (.less, (m,o), (o,r)) := by
    apply Bool.eq_iff_iff.mpr
    simpa only [DifferenceTest.answer, decide_eq_true_eq] using equiv
  dsimp only
  rw [← same]
  cases DifferenceTest.answer (domainComparison S) (.less, (o,k), (o,r)) <;>
    simp [observeCall, debit, Ne.symm distinct]

end PendingCall

end RelationalCrypto.Translation
