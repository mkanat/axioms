import Knowing.CertificateLoop
import Knowing.DecisionLoop

/-! # Early termination and a final rejection test -/

noncomputable section
namespace Knowing.Fast
open Blocks
open scoped Classical

variable {I : Type} {e : I → Word} {cert : Bool} {A B : I → Type}
  [∀ i, Code (A i)] [∀ i, Code (B i)]
  {p : ∀ i, A i → Prop} {q : ∀ i, B i → Prop}

theorem Can.stage (h : Can cert (extra e A) (fun x => ¬p x.1 x.2)
    (A:=fun x => Stage (B x.1)) (fun x y => y.holds (q x.1) ↔ p x.1 x.2)) :
    Can cert (extra e (fun i => Stage (A i))) (fun x => ¬x.2.holds (p x.1))
      (A:=fun x => Stage (B x.1)) (fun x y => y.holds (q x.1) ↔ x.2.holds (p x.1)) := by
  obtain ⟨f,ok,_,time,test,⟨u,le⟩,sound,supply⟩ := h
  let D := fun i => Stage (A i)
  let W := Proofs (Sigma D)
  let Z := fun x : Sigma W => A x.1.1
  let run : ∀ x : Sigma D, Word → Stage (B x.1) := fun x w => x.2.bind (fun a => f ⟨x.1,a⟩ w)
  let good := fun (x : Sigma D) (w : Word) => ¬x.2.holds (fun a => ¬ok ⟨x.1,a⟩ w = true)
  let tag := fun x : Sigma Z => (⟨x.1.1.1,x.2⟩ : Sigma A)
  have addr := ((((outer e D).up W).up Z).pair (inner _ Z)).write
  let action : ∀ x : Sigma W, Z x → Stage (B x.1.1) := fun x a => f ⟨x.1.1,a⟩ x.2
  have move : Point (extra (extra e D) W) action :=
    (time.pull tag addr).eval ((inner _ W).up Z)
  have valid := (test.pull tag addr).eval ((inner _ W).up Z)
  have prev := (inner e D).up W
  have all : Test (extra (extra e D) W) (fun x => good x.1 x.2) :=
    (prev.holds (p:=fun x a => ¬ok ⟨x.1.1,a⟩ x.2 = true) valid.test.not).not
  refine ⟨run,fun x w => decide (good x w),fun x => u.eval (extra e D x).length,
    E.bind (e:=extra (extra e D) W) (A:=Z) (B:=fun x => B x.1.1) (g:=action) prev move,
    all.decide,⟨u,fun _ => le_rfl⟩,?_,?_⟩
  · rintro ⟨i,_|a⟩ w result
    · rfl
    have accept := of_decide_eq_true result
    exact sound ⟨i,a⟩ w (not_not.mp accept)
  rintro ⟨i,b|a⟩ no
  · exact ⟨[],⟨Nat.zero_le _,fun _ => rfl⟩,decide_eq_true no⟩
  obtain ⟨w,⟨size,nil⟩,yes⟩ := supply ⟨i,a⟩ no
  refine ⟨w,⟨(size.trans (le _)).trans (u.monotone_eval_nat ?_),nil⟩,
    decide_eq_true (not_not.mpr yes)⟩
  change (put (e i,a)).length ≤ (put (e i,Stage.next a)).length
  rw [pair_length,pair_length]
  change 6*(e i).length+3*(put a).length+1 ≤
    6*(e i).length + 3*(put (true,put a)).length+1
  rw [pair_length]
  change _ ≤ 6*(e i).length + 3*(6*1+3*(put a).length+1)+1
  omega

theorem Can.finish {goal : I → Prop}
    (h : Can cert e (fun i => ¬goal i) (A:=A) (fun i x => p i x ↔ goal i))
    (test : Test (extra e A) (fun x => p x.1 x.2)) :
    Can cert e (fun i => ¬goal i) (A:=fun _ => Bool) (fun i _ => ¬goal i) := by
  obtain ⟨f,ok,b,time,read,size,sound,supply⟩ := h
  have judge : Point e (fun i x => decide (p i x)) := test.decide
  have t := (E.test read).and (((judge.up _).eval time).test.not)
  refine ⟨fun _ _ => false,fun i w => decide (ok i w = true ∧ ¬decide (p i (f i w)) = true),
    b,fixed false,t.decide,size,?_,?_⟩
  · intro i w h
    obtain ⟨pass,negative⟩ := of_decide_eq_true h
    exact fun yes => negative (decide_eq_true ((sound i w pass).mpr yes))
  intro i no
  obtain ⟨w,cost,pass⟩ := supply i no
  exact ⟨w,cost,decide_eq_true ⟨pass,fun yes => no ((sound i w pass).mp (of_decide_eq_true yes))⟩⟩

end Knowing.Fast
