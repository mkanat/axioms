import ReasonProblem.Quantifiers.Base
import ReasonProblem.Higher.Trials

/-! Pulling back countable constructions uses just their answer
coordinates. Every collection of possible initial parts is countable. -/
namespace ReasonProblem.Quantifiers
open Possibility Higher Current
noncomputable section

def Map (f : Replies → Replies) := ∀ i, Built (fun x => f x i = true)

variable {f g : Replies → Replies}

theorem Continuous.map (h : Continuous f) : Map f :=
  fun i => seen ((Open.bit i true).pull h)

theorem Map.bit (h : Map f) (i : ℕ) (b : Bool) : Built (fun x => f x i = b) := by
  cases b
  · exact (h i).deny.change fun _ => Bool.eq_false_iff.symm
  exact h i

theorem Map.pre (h : Map f) (x : Replies) (n : ℕ) :
    Built (fun y => Prefix x (f y) n) := by
  apply (Generated.every (fun i : Fin n => fun y => f y i.val = x i.val)
    (fun i => h.bit i.val (x i.val))).change
  exact fun _ => ⟨fun k i u => (k ⟨i,u⟩).symm,fun k i => (k _ i.isLt).symm⟩

def rightAt (P : Replies → Prop) (i : ℕ × Count) :=
  ∀ x, memo x i.1 = i.2 → P x

theorem Map.open_preimage (h : Map f) {P : Replies → Prop} (m : Open P) :
    Built (fun x => P (f x)) := by
  let T := {i : ℕ × Count // rightAt P i}
  let _ : Countable Count := standard.injective.countable
  let D := fun (i : T) (x : Replies) => memo (f x) i.val.1 = i.val.2
  have built (i : T) : Built (D i) := by
    by_cases e : ∃ p, memo p i.val.1 = i.val.2
    · obtain ⟨p,t⟩ := e
      exact (h.pre p i.val.1).change (fun x => by rw [← same_memo]; exact
        ⟨fun a => a.symm.trans t,fun a => t.trans a.symm⟩)
    exact .evidence _ (fun x a => (e ⟨f x,a⟩).elim)
  apply (Generated.choices D built).change
  intro x
  refine ⟨fun ⟨i,e⟩ => i.property _ e,fun k => ?_⟩
  obtain ⟨n,r⟩ := m (f x) k
  exact ⟨⟨(n,memo (f x) n),fun y e => r y ((same_memo n).mp e.symm)⟩,rfl⟩

theorem Map.pull (h : Map f) {P : Replies → Prop} (m : Built P) :
    Built (fun x => P (f x)) := by
  induction m with
  | evidence P e => exact h.open_preimage e
  | deny _ ih => exact ih.deny
  | any D _ ih => exact .any _ ih

theorem Map.comp (a : Map f) (b : Map g) : Map (fun x => f (g x)) :=
  fun i => b.pull (a i)

theorem Map.pair (a : Map f) (b : Map g) : Map (fun x => Higher.join (f x) (g x)) := by
  intro i
  unfold Higher.join
  dsimp only
  split
  · exact a _
  exact b _

theorem range_test (J : Type) [Fintype J] :
    Built (fun p => ∃ s : ReasonSpace.Paper.Laws J, Higher.all s = p) := by
  have fits (n : ℕ) : Open (fun p => PossibleAt J p n) := by
    rintro p ⟨s,e⟩
    exact ⟨n,fun _ h => ⟨s,link (reverse h) e⟩⟩
  have passes (q : Completions.Question J) : Open (Witnessed q) := by
    rintro p ⟨b,n,h⟩
    exact ⟨n,fun _ k => ⟨b,n,fun _ a => h _ (link k a)⟩⟩
  exact ((Generated.every _ (fun n => seen (fits n))).both
    (Generated.every _ (fun q => seen (passes q)))).change fun p => (admitted J p).symm

end
end ReasonProblem.Quantifiers
