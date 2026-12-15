import ReasonComputer.Machine

/-! Executable reader. Any presentation of the finite stock gives the
same answer. The only oracle in this file is comparison of individuals. -/
namespace ReasonComputer
open ReasonComputation ReasonSpace.Paper.Display

variable {I : Type} (q : I → I → I → Bool)

def originTest [DecidableEq I] (all : List I) (o : I) : Bool :=
  (all.any fun r => all.all fun z => q r z o) &&
  (all.any fun j => decide (j ≠ o) &&
    (all.all fun z => decide (z = o) || q o j z) &&
    (all.all fun z => decide (z = j) || q j o z))

def signs : List Sign :=
  [none,some none,some (some .D),some (some .C),some (some .B),some (some .A)]

theorem sign_mem (a : Sign) : a ∈ signs := by
  rcases a with _|(_|(_|_|_|_)) <;> simp [signs]

def scan (k : Sign → I) (s : I × Tape) (x : I) : I × Tape :=
  let a := signs.find? fun a => q s.1 (k a) x && q s.1 x (k a)
  (x,a.getD none :: s.2)

def parseLine (xs : List I) : Option ((Sign → I) × I × Tape) :=
  match xs.reverse with
  | a :: b :: c :: d :: bar :: bang :: _ :: t :: ys =>
    let k : Sign → I
      | none => bang
      | some none => bar
      | some (some .A) => a
      | some (some .B) => b
      | some (some .C) => c
      | some (some .D) => d
    some (k,ys.foldl (scan q k) (t,[]))
  | _ => none

def inspect [DecidableEq I] (all : List I) : Option ((Sign → I) × I × Tape) := do
  let o ← all.find? (originTest q all)
  parseLine q (all.mergeSort fun i j => q o j i)

/-- On valid displays none means stop. Any pair is the key and tip to
use in the two midpoint questions. -/
def move [DecidableEq I] (all : List I) : Option (I × I) := do
  let (k,t,w) ← inspect q all
  let a ← tick w
  return (k a,t)

variable {d : Board} {w : Tape} (ask : d.labels → d.labels → d.labels → Bool)
  (truth : ∀ i j k, ask i j k = true ↔ sees d i j k)

include truth

theorem parse_correct {k : Sign → d.labels} {t : d.labels}
    {xs : List d.labels} {v : Tape}
    (sp : Spell (sees d) k (t :: xs) v)
    (m : (t :: xs).map d.drawing = marks w) :
    parseLine ask (t :: xs) = some (k,t,v) := by
  induction w generalizing t xs v with
  | nil =>
    obtain ⟨rfl,_,_⟩ := spell_sound sp m
    cases sp
    simp [parseLine]
    funext a
    rcases a with _|(_|(_|_|_|_)) <;> rfl
  | cons a w ih =>
    obtain ⟨rfl,keys,g⟩ := spell_sound sp m
    cases sp with
    | @symbol x y ys _ _ old l r =>
      rw [marks,List.map_cons,List.cons.injEq] at m
      have tail := ih old m.2
      have hy := (spell_sound old m.2).2.2
      have hit : signs.find? (fun b => ask y (k b) t && ask y t (k b)) = some a := by
        cases eq : signs.find? (fun b => ask y (k b) t && ask y t (k b)) with
        | none =>
          have no := List.find?_eq_none.mp eq a (sign_mem a)
          exact (no (Bool.and_eq_true _ _ |>.mpr ⟨(truth ..).mpr l,(truth ..).mpr r⟩)).elim
        | some b =>
          have yes := List.find?_some eq
          simp only [Bool.and_eq_true,truth] at yes
          exact congrArg some ((tie k keys hy g b).mp yes)
      have step : parseLine ask (t :: y :: ys) =
          (parseLine ask (y :: ys)).map fun s => (s.1,scan ask s.1 s.2 t) := by
        have len := spell_size _ old
        unfold parseLine
        rw [List.reverse_cons]
        generalize he : (y :: ys).reverse = u
        have size : 8 ≤ u.length := by rw [← he,List.length_reverse,len]; omega
        rcases u with _|⟨i,_|⟨j,_|⟨l,_|⟨n,_|⟨b,_|⟨e,_|⟨f,_|⟨v,s⟩⟩⟩⟩⟩⟩⟩⟩ <;>
          simp at size
        simp [List.foldl_append]
      rw [step,tail]; simp [scan,hit]

variable [DecidableEq d.labels] {all : List d.labels}

theorem test_correct (full : ∀ i, i ∈ all) (o : d.labels) :
    originTest ask all o = true ↔ Origin (sees d) o := by
  simp only [originTest,Bool.and_eq_true,List.any_eq_true,List.all_eq_true,Bool.or_eq_true,
    decide_eq_true_eq,truth,full,true_and,true_implies,Origin]
  simp only [ne_eq,imp_iff_not_or,not_not,and_assoc]

theorem inspect_correct (full : ∀ i, i ∈ all) (once : all.Nodup) (h : Prints d w) :
    ∃ k t, inspect ask all = some (k,t,w) ∧ Reading (sees d) k t w := by
  obtain ⟨k,t,xs,ord,sp⟩ := reading_exists h
  let o := k (some (some .A))
  have init : all.find? (originTest ask all) = some o := by
    cases eq : all.find? (originTest ask all) with
    | none =>
      exact ((List.find?_eq_none.mp eq o (full o)) ((test_correct ask truth full o).mpr ord.1)).elim
    | some i =>
      have a := (test_correct ask truth full i).mp (List.find?_some eq)
      exact congrArg some (d.verifies.1 (((origin_iff h i).mp a).trans
        ((origin_iff h o).mp ord.1).symm))
  have p := (order_iff h _ _).mp ord
  let le := fun i j => ask o j i
  have eq (i j) : le i j = true ↔ d.drawing j ≤ d.drawing i := by
    have m (x) := (h _).mp ⟨x,rfl⟩
    simp only [le,truth,sees,compare_correct d.verifies,o,p.1,Real.dist_eq,zero_sub,abs_neg,
      abs_of_nonneg (nonneg (m i)),abs_of_nonneg (nonneg (m j))]
  have perm := List.mergeSort_perm all le
  have sorted := List.pairwise_mergeSort (le := le)
    (fun a b c g l => (eq a c).mpr (((eq b c).mp l).trans ((eq a b).mp g)))
    (fun a b => by simp only [Bool.or_eq_true,eq]; exact le_total ..) all
  have target : (t :: xs).Pairwise (fun a b => le a b = true) := by
    refine ord.2.2.imp fun {a b} g => (eq a b).mpr (le_of_not_ge ?_)
    exact fun u => g ((truth ..).mp ((eq b a).mpr u))
  have nd : (t :: xs).Nodup := by
    refine ord.2.2.imp fun {a b} g h => ?_
    subst b
    exact g ((truth ..).mp ((eq a a).mpr le_rfl))
  have same : all.mergeSort le = t :: xs := by
    refine List.Perm.eq_of_pairwise (fun a b _ _ s u =>
      d.verifies.1 (le_antisymm ((eq b a).mp u) ((eq a b).mp s))) sorted target
      (perm.trans ?_)
    exact (List.perm_ext_iff_of_nodup once nd).mpr (fun i => iff_of_true (full i) (ord.2.1 i))
  refine ⟨k,t,?_,xs,ord,sp⟩
  rw [inspect,init]
  change parseLine ask (all.mergeSort le) = _
  rw [same]
  exact parse_correct ask truth sp p.2

theorem move_correct (full : ∀ i, i ∈ all) (once : all.Nodup) (h : Prints d w)
    (i j : d.labels) : move ask all = some (i,j) ↔ Choose d i j := by
  obtain ⟨k,t,g,r⟩ := inspect_correct ask truth full once h
  rw [move,g]
  change (tick w).bind (fun a => some (k a,t)) = some (i,j) ↔ _
  constructor
  · intro m
    cases u : tick w with
    | none => simp [u] at m
    | some a =>
      simp only [u,Option.bind_some,Option.some.injEq,Prod.mk.injEq] at m
      exact m.1 ▸ m.2 ▸ (show Choose d (k a) t from ⟨_,_,_,r,u,rfl⟩)
  · intro m
    obtain ⟨a,u,_⟩ := (choice_iff h i j).mp m
    have eq := unique_choice h (show Choose d (k a) t from ⟨_,_,_,r,u,rfl⟩) m
    simp [u,eq.1,eq.2]

theorem stop_correct (full : ∀ i, i ∈ all) (once : all.Nodup) (h : Prints d w) :
    move ask all = none ↔ Stop d (read w) := by
  obtain ⟨k,t,g,r⟩ := inspect_correct ask truth full once h
  rw [move,g]
  change (tick w).bind (fun a => some (k a,t)) = none ↔ _
  constructor
  · intro m
    refine ⟨_,_,_,r,?_,rfl⟩
    cases u : tick w with
    | none => rfl
    | some => simp [u] at m
  · rintro ⟨v,_,_,s,e,_⟩
    cases (reading_sound h s).1
    rw [e]; rfl

end ReasonComputer
