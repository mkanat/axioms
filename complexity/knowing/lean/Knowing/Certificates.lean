import Knowing.ParityCost

/-!
# Procedures supplied with certificates

A successful run has to meet its specification on every input.
We can demand a successful run only under a promise. In one mode
the run has to work with the empty certificate. In the other it
may use an arbitrary polynomial number of bits.
-/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

abbrev Proofs (I : Type) := fun _ : I => Word

variable {I J : Type} {e : I → Word} {d : J → Word} {A B : I → Type}
  [∀ i, Code (A i)] [∀ i, Code (B i)] {cert : Bool} {p : I → Prop}
  {R : ∀ i, A i → Prop} {S : ∀ i, B i → Prop}

def Budget (cert : Bool) (n : ℕ) (w : Word) :=
  w.length ≤ n ∧ (cert = false → w = [])

def Can (cert : Bool) (e : I → Word) (p : I → Prop) {A : I → Type}
    [∀ i, Code (A i)] (R : ∀ i, A i → Prop) :=
  ∃ (f : ∀ i, Word → A i) (ok : I → Word → Bool) (b : I → ℕ),
    Point e f ∧ Point e ok ∧ Sized e b ∧
    (∀ i w, ok i w = true → R i (f i w)) ∧
    ∀ i, p i → ∃ w, Budget cert (b i) w ∧ ok i w = true

theorem Can.pure {f : ∀ i, A i} (h : E e f) (s : ∀ i, R i (f i)) :
    Can cert e p R :=
  ⟨fun i _ => f i,fun _ _ => true,_,h.up _,fixed true,constSized 0,
    fun i _ _ => s i,fun _ _ => ⟨[],⟨le_rfl,fun _ => rfl⟩,rfl⟩⟩

theorem Can.weaken {q : I → Prop} {R' : ∀ i, A i → Prop} (h : Can cert e p R)
    (a : ∀ i, q i → p i) (b : ∀ i x, R i x → R' i x) :
    Can cert e q R' := by
  obtain ⟨f,ok,u,t,v,s,r,w⟩ := h
  exact ⟨f,ok,u,t,v,s,fun i z yes => b i _ (r i z yes),fun i yes => w i (a i yes)⟩

theorem Can.map (h : Can cert e p R) {g : ∀ i, A i → B i} (t : Point e g)
    (s : ∀ i a, R i a → S i (g i a)) : Can cert e p S := by
  obtain ⟨f,ok,b,time,v,size,r,w⟩ := h
  exact ⟨fun i u => g i (f i u),ok,b,(t.up _).eval time,v,size,
    fun i u good => s _ _ (r i u good),w⟩

theorem Can.pull (h : Can cert e p R) (u : J → I) (t : E d (fun j => e (u j))) :
    Can cert d (fun j => p (u j)) (fun j => R (u j)) := by
  obtain ⟨f,ok,b,time,v,⟨p,hp⟩,r,w⟩ := h
  obtain ⟨q,hq⟩ := t.length_bound
  refine ⟨fun j => f (u j),fun j => ok (u j),fun j => b (u j),time.pull u t,v.pull u t,
    ⟨p.comp q,?_⟩,fun j => r (u j),fun j => w (u j)⟩
  intro j
  rw [Polynomial.eval_comp]
  exact (hp _).trans (p.monotone_eval_nat (hq j))

theorem Can.decides (h : Can false e p R) (a : ∀ i x, R i x → p i) : Test e p := by
  obtain ⟨f,ok,_,_,v,_,r,w⟩ := h
  refine (v.eval (fixed [])).test.iff fun i => ⟨fun h => a i _ (r _ _ h),?_⟩
  intro yes
  obtain ⟨z,⟨_,nil⟩,good⟩ := w i yes
  rwa [nil rfl] at good

theorem Can.proves (h : Can cert e p R) (a : ∀ i x, R i x → p i) : NPTest e p := by
  obtain ⟨f,ok,_,_,v,s,r,w⟩ := h
  refine verified (v:=fun i z => ok i z = true) (E.test v) s ?_
    (fun i z yes => a i _ (r _ _ yes))
  intro i yes
  obtain ⟨z,b,good⟩ := w i yes
  exact ⟨z,b.1,good⟩

/-- Pack the proofs for several calls together. -/
def packets {n : ℕ} (cert : Bool) (v : Fin n → Word) :=
  if cert then encodeBitChunks (List.ofFn v) else []

theorem packets_size {n b : ℕ} {v : Fin n → Word} (h : ∀ j, Budget cert b (v j)) :
    Budget cert (cells n b) (packets cert v) := by
  refine ⟨?_,fun e => by simp [packets,e]⟩
  cases cert with
  | false => simp [packets]
  | true =>
    have size := pack_le (List.ofFn v) b (by
      intro w hw
      obtain ⟨j,rfl⟩ := List.mem_ofFn.mp hw
      exact (h j).1)
    rw [List.length_ofFn] at size
    have eq : (pack (List.ofFn v)) = encodeBitChunks (List.ofFn v) := by
      simp [pack,show (put : Word → Word) = id from rfl]
    rwa [eq] at size

theorem packet_reader :
    ∃ g : Word → ℕ → Word,
      (∀ {X : Type} {a : X → Word} {u : X → Word} {j : X → ℕ},
        E a u → E a j → E a (fun x => g (u x) (j x))) ∧
      ∀ {cert n b} {v : Fin n → Word}, (∀ j, Budget cert b (v j)) →
        ∀ j : Fin n, g (packets cert v) j.val = v j := by
  obtain ⟨f,time,spec⟩ := decoder
  refine ⟨fun w i => (f w).getD i [],fun x y =>
    ((x.raw.map time).binary y.nat computableInPolyTime_bitChunks_getD).word,?_⟩
  intro cert n b v size j
  cases cert with
  | false =>
    have a : f [] = [[]] := spec []
    simp only [packets,Bool.false_eq_true,ite_false,a,(size j).2 rfl]
    cases j.val <;> simp
  | true =>
    simp only [packets,ite_true,spec]
    rw [List.getD_append _ _ _ _ (by simp)]
    simp [List.getD_eq_getElem?_getD]

end Knowing.Fast
