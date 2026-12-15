import ReasonAlgorithm.Description
import ReasonRepresentation

noncomputable section
namespace ReasonDescription
open ReasonAlgorithm ReasonRepresentation ReasonRelationships

/-- If no fixed candidate meets every budget then every fixed listing
limit eventually fails and stays infeasible. This applies to any predicate
on procedures and sizes, including joint R,F,C bounds. -/
theorem escape {P : Type} (decode : List Bool → Option P) (meets : P → ℕ → Prop) :
    (¬ ∃ l p, Description.Fits decode l p ∧ ∀ n, meets p n) ↔
      ∀ l, ∃ N : ℕ, ∀ M ≥ N, ¬ ∃ p, Description.Fits decode l p ∧
        ∀ n ≤ M, meets p n := by
  constructor
  · intro h l
    have bad (p : P) (ok : Description.Fits decode l p) : ∃ n, ¬ meets p n := by
      by_contra! all
      exact h ⟨l,p,ok,all⟩
    obtain ⟨N,hn⟩ := Description.obstruction meets decode l bad
    refine ⟨N,?_⟩
    rintro M le ⟨p,hp,good⟩
    obtain ⟨n,small,no⟩ := hn p hp
    exact no (good n (small.trans le))
  · rintro h ⟨l,p,hp,all⟩
    obtain ⟨N,no⟩ := h l
    exact no N le_rfl ⟨p,hp,fun n _ => all n⟩

namespace Control
variable {S A Y : Type}

/-- A state names a continuation with all directly usable control data.
Allow arbitrary answers and forget placement constraints in this upper
bound on reachable reports. Loops and shared successors are allowed. -/
inductive Cmd (S A Y : Type)
  | stop (y : Y)
  | ask (branch : A → S)
  | write (f c : ℕ) (next : S)

inductive Path (code : S → Cmd S A Y) :
    S → (ℕ → A) → ℕ → ℕ → ℕ → Y → Prop
  | stop {s a y} : code s = .stop y → Path code s a 0 0 0 y
  | ask {s a b r f c y} : code s = .ask b →
      Path code (b (a 0)) (fun i => a (i+1)) r f c y →
      Path code s a (r+1) f c y
  | write {s a t r f c y u v} : code s = .write u v t →
      Path code t a r f c y → Path code s a r (u+f) (v+c) y

variable {code : S → Cmd S A Y}

theorem same {s a r f c y} (p : Path code s a r f c y)
    {b t g d z} (q : Path code s b t g d z) (agree : ∀ i < r, a i = b i) : y = z := by
  induction p generalizing b t g d z with
  | stop cmd => cases q <;> grind
  | ask cmd _ ih =>
    cases q with
    | ask cmd' q =>
      rw [cmd] at cmd'
      cases cmd'
      rw [← agree 0 (by omega)] at q
      exact ih q fun i hi => agree (i+1) (by omega)
    | _ => grind
  | write cmd _ ih =>
    cases q with
    | write cmd' q =>
      rw [cmd] at cmd'
      cases cmd'
      exact ih q agree
    | _ => grind

/-- A report is counted only if some finite path actually reaches it.
The start state may depend on both a program address and other retained
control, with no assumptions about the encoding of either. -/
def reached {K D : Type} (code : S → Cmd S A Y) (start : K → D → S)
    (R F C : ℕ) (y : Y) :=
  ∃ k d a r f c, Path code (start k d) a r f c y ∧ r ≤ R ∧ f ≤ F ∧ c ≤ C

theorem capacity {K D : Type} [Fintype K] [Fintype D] [Fintype A] [Fintype Y]
    (code : S → Cmd S A Y) (start : K → D → S) (R F C : ℕ) :
    Nat.card {y // reached code start R F C y} ≤
      Fintype.card K * Fintype.card D * Fintype.card A ^ R := by
  classical
  let I := {y // reached code start R F C y}
  choose k d a r f c ok using fun y : I => y.property
  let key (y : I) : (K × D) × (Fin R → A) := ((k y,d y), fun i => a y i)
  have inj : Function.Injective key := by
    intro y z eq
    obtain ⟨⟨ek,ed⟩,ea⟩ := (show (k y = k z ∧ d y = d z) ∧
        (fun i : Fin R => a y i) = (fun i : Fin R => a z i) by simpa [key] using eq)
    have q := (ok z).1
    rw [← ek, ← ed] at q
    apply Subtype.ext
    exact same (ok y).1 q fun i hi => congrFun ea ⟨i,hi.trans_le (ok y).2.1⟩
  rw [Nat.card_eq_fintype_card]
  simpa using Fintype.card_le_of_injective key inj

/-- Direct listings, with one position per address as a minimum charge. -/
theorem literal [Fintype Y] {L d : ℕ}
    (code : S → Cmd S Ordering Y) (start : Fin L → Fin d → S) (R F C : ℕ) :
    Nat.card {y // reached code start R F C y} ≤ L*d*3^R := by
  have card : Fintype.card Ordering = 3 := by decide
  simpa [card] using capacity code start R F C

end Control

namespace Reports
open ReasonSpace.Paper
variable {n : ℕ} {I J Q Y K : Type}

abbrev Input (n : ℕ) := Signs (Fin n)

/-- The actual question on the given system of Similarity relationships. -/
def ask (s : Laws (Labels n)) (q : Question n) : Ordering := by
  classical
  exact if ¬s.r q.a q.c q.b then .lt else if ¬s.r q.a q.b q.c then .gt else .eq

theorem drawn (q : Question n) {u : Space n} (v : ReasonAlgorithm.Valid u) :
    ask (system u v.1) q = answer q u := by
  have rev := weak (n:=n) ⟨q.a,q.c,q.b,q.legal.rev⟩ u v
  have fwd := weak q u v
  simp only [Question.gap] at rev fwd
  simp only [ask,answer,Question.gap,rev,fwd,not_le,sub_pos,sub_neg]

/-- Replace every occurrence of a question by one individual read on the
same drawings for the entire prescription, including every later reader. -/
def restrictTree (p : Q → I) (a : Signs I → Q → Ordering) :
    Tree Q Y → Test I Y
  | .stop y => .stop y
  | .ask q k => .ask (p q) fun b => restrictTree p a (k (a (fun _ => b) q))

theorem restricted (p : Q → I) (a : Signs I → Q → Ordering)
    (depends : ∀ q x z, x (p q) = z (p q) → a x q = a z q)
    (t : Tree Q Y) (x : Signs I) :
    Test.run x (restrictTree p a t) = Tree.run (a x) t ∧
    (Test.path x (restrictTree p a t)).length = Tree.reads (a x) t := by
  induction t with
  | stop => exact ⟨rfl,rfl⟩
  | ask q k ih =>
    have e : a (fun _ => x (p q)) q = a x q := depends q _ _ rfl
    simp only [restrictTree,Test.run,Test.path,Tree.run,Tree.reads,e,List.length_cons]
    exact ⟨(ih _).1,congrArg Nat.succ (ih _).2⟩

/-- Compile sign tests into ordinary Similarity questions. -/
def ordinary : Test (Fin n) Y → Tree (Fin n) Y
  | .stop y => .stop y
  | .ask i k => .ask i fun a => ordinary (k (decide (a = .lt)))

theorem ordinary_ok (t : Test (Fin n) Y) (x : Input n) (a : Fin n → Ordering)
    (signs : ∀ i, a i = if x i then .lt else .gt) :
    Tree.run a (ordinary t) = Test.run x t ∧
    Tree.reads a (ordinary t) = (Test.path x t).length := by
  induction t with
  | stop => exact ⟨rfl,rfl⟩
  | ask i k ih =>
    have e : decide (a i = .lt) = x i := by rw [signs]; cases x i <;> decide
    simp [ordinary,Tree.run,Tree.reads,Test.run,Test.path,e,ih]

/-- Enumerate the specified roles. Updating the mathematical label of
a leaf installs the continuation when compiling, with no runtime lookup. -/
def collect [DecidableEq I] : List I → Test I (Signs I)
  | [] => .stop (fun _ => false)
  | i::is => .ask i fun b =>
    (collect is).bind fun x => .stop (Function.update x i b)

theorem collected [DecidableEq I] (l : List I) (x : Signs I) :
    (Test.path x (collect l)).length = l.length ∧
    ∀ i ∈ l, Test.run x (collect l) i = x i := by
  induction l with
  | nil => simp [collect,Test.path]
  | cons i is ih =>
    simp only [collect,Test.path,Test.run,Test.bind_laws,List.length_cons,List.append_nil]
    refine ⟨by rw [ih.1],?_⟩
    intro j hj
    by_cases eq : j = i
    · simp [eq]
    · simp [eq,ih.2 j ((List.mem_cons.mp hj).resolve_left eq)]

/- An entry is a complete fixed choice of one reader per requested
report. No report receives any of the others' answers. -/
variable [Fintype J]

def covers (f : Input n → J → Bool) (r : ℕ) (menu : K → J → Test (Fin n) Bool) :=
  ∀ x, ∃ k, (∀ j, Test.run x (menu k j) = f x j) ∧
    (∑ j, (Test.path x (menu k j)).length) ≤ r

def Joint (g : Input n → Y) (f : Input n → J → Bool) (b : ℕ) (qs : Q → Question n)
    (first : Tree Q (Y × K)) (rest : K → J → Tree Q Bool) :=
  ∀ (s : Laws (Labels n)) (x : Input n),
    (∀ i, ask s (individual i) = if x i then .lt else .gt) →
    let a := fun q => ask s (qs q)
    let out := Tree.run a first
    out.1 = g x ∧ (∀ j, Tree.run a (rest out.2 j) = f x j) ∧
    Tree.reads a first + (∑ j, Tree.reads a (rest out.2 j)) ≤ b

def Possible (K : Type) (g : Input n → Y) (f : Input n → J → Bool) (b : ℕ) :=
  ∃ (m : ℕ) (qs : Fin m → Question n) (first : Tree (Fin m) (Y × K))
    (rest : K → J → Tree (Fin m) Bool), Joint g f b qs first rest


abbrev Works (f : Input n → J → Bool) (b : ℕ) (qs : Q → Question n)
    (first : Tree Q (Bool × K)) (rest : K → J → Tree Q Bool) :=
  Joint parity f b qs first rest

abbrev Feasible (K : Type) (f : Input n → J → Bool) (b : ℕ) :=
  Possible K parity f b

def Budget (g : Input n → Y) (f : Input n → J → Bool) (b : ℕ)
    (start : Test (Fin n) (Y × K)) (menu : K → J → Test (Fin n) Bool) :=
  ∀ x, (Test.run x start).1 = g x ∧
    (∀ j, Test.run x (menu (Test.run x start).2 j) = f x j) ∧
    (Test.path x start).length +
      (∑ j, (Test.path x (menu (Test.run x start).2 j)).length) ≤ b

/-- Remove Collections simultaneously on both sides of the handoff.
The first and all later questions may depend on the whole pattern. -/
theorem reduction [NeZero n] (g : Input n → Y) (f : Input n → J → Bool) (b : ℕ) :
    Possible K g f b ↔ ∃ t m, Budget g f b (K:=K) t m := by
  constructor
  · intro ok
    obtain ⟨m,qs,first,rest,valid⟩ := ok
    obtain ⟨u,real,ind,one⟩ := one_sign qs
    choose p hp using one
    let a (x : Input n) (q : Fin m) := answer (qs q) (u x)
    let start := restrictTree p a first
    let menu (k : K) (j : J) := restrictTree p a (rest k j)
    have works (x : Input n) :
        (Test.run x start).1 = g x ∧
        (∀ j, Test.run x (menu (Test.run x start).2 j) = f x j) ∧
        (Test.path x start).length +
          (∑ j, (Test.path x (menu (Test.run x start).2 j)).length) ≤ b := by
      have h := valid (system (u x) (real x).1) x fun i => by rw [drawn _ (real x),ind]
      simp only [drawn _ (real x)] at h
      simp only [start,menu,restricted p a hp]
      exact h
    exact ⟨start,menu,works⟩
  · rintro ⟨t,m,ok⟩
    refine ⟨n,individual,ordinary t,fun k j => ordinary (m k j),?_⟩
    intro s x signs
    let a := fun i => ask s (individual i)
    have first := ordinary_ok t x a signs
    have later (k j) := ordinary_ok (m k j) x a signs
    simp only [a] at first later
    simp only [first,later]
    exact ok x

theorem necessary [NeZero n] {f : Input n → J → Bool} {b : ℕ}
    (ok : Feasible K f b) :
    n ≤ b ∧ ∃ menu : K → J → Test (Fin n) Bool, covers f (b-n) menu := by
  obtain ⟨start,menu,works⟩ := (reduction ..).mp ok
  let odd := start.bind fun y => Test.stop y.1
  have pays (x : Input n) : n ≤ (Test.path x start).length := by
    have right : ∀ x, Test.run x odd = parity x := by
      intro z
      simp only [odd,Test.bind_laws,Test.run,(works z).1]
    simpa [odd,Test.bind_laws,Test.path] using Test.all_reads odd right x
  let z : Input n := fun _ => false
  refine ⟨(pays z).trans ((Nat.le_add_right _ _).trans (works z).2.2),menu,?_⟩
  intro x
  obtain ⟨_,correct,cap⟩ := works x
  exact ⟨_,correct,by have := pays x; omega⟩

theorem sufficient {f : Input n → J → Bool} {b : ℕ} (enough : n ≤ b)
    (menu : K → J → Test (Fin n) Bool) (ok : covers f (b-n) menu) :
    Feasible K f b := by
  classical
  choose route works using ok
  let scan := collect (List.finRange n)
  let first := scan.bind fun x => Test.stop (parity x,route x)
  refine ⟨n,individual,ordinary first,fun k j => ordinary (menu k j),?_⟩
  intro s x signs
  let a := fun i => ask s (individual i)
  have found : Test.run x scan = x :=
    funext fun i => (collected (List.finRange n) x).2 _ (by simp)
  have cnt : (Test.path x scan).length = n := by simpa using (collected (List.finRange n) x).1
  have run (t : Test (Fin n) Bool) := ordinary_ok t x a signs
  have entry := ordinary_ok first x a signs
  obtain ⟨correct,cap⟩ := works x
  simp only [a] at run entry
  simp only [entry,first,Test.bind_laws,Test.run,Test.path,List.append_nil,found,cnt,run]
  exact ⟨trivial,correct,by omega⟩

theorem criterion [NeZero n] (f : Input n → J → Bool) (b : ℕ) :
    Feasible K f b ↔ n ≤ b ∧ ∃ menu : K → J → Test (Fin n) Bool, covers f (b-n) menu :=
  ⟨necessary,fun ⟨le,menu,ok⟩ => sufficient le menu ok⟩

def queries (t : Test I Bool) : Bool :=
  match t with
  | .stop _ => false
  | .ask .. => true

def active (ts : J → Test I Bool) := Finset.univ.filter fun j => queries (ts j)

theorem paid (ts : J → Test I Bool) (x : Signs I) :
    (active ts).card ≤ ∑ j, (Test.path x (ts j)).length := by
  unfold active
  calc
    _ = ∑ j, if queries (ts j) then 1 else (0 : ℕ) := by rw [← Finset.sum_filter]; simp
    _ ≤ _ := by
      apply Finset.sum_le_sum
      intro j _
      cases ts j <;> simp [queries,Test.path]

section Recovery
open scoped Classical

/-- The signs forced by knowing only which continuation was selected. -/
def Settled (t : Test (Fin n) (Y × K)) (k : K) (i : Fin n) :=
  ∃ b : Bool, ∀ x, (Test.run x t).2 = k → x i = b

def known (t : Test (Fin n) (Y × K)) (k : K) :=
  Finset.univ.filter (Settled t k)

theorem inspected (t : Test (Fin n) (Y × K)) (x : Input n) :
    known t (Test.run x t).2 ⊆ (Test.path x t).toFinset := by
  intro i hi
  obtain ⟨b,hb⟩ := (Finset.mem_filter.mp hi).2
  by_contra missing
  have eq : Test.run x t = Test.run (ReasonRepresentation.flip x i) t := by
    apply Test.agrees
    intro j hj
    have ne : j ≠ i := fun e => missing (List.mem_toFinset.mpr (e ▸ hj))
    simp [ReasonRepresentation.flip,ne]
  have h := (hb (ReasonRepresentation.flip x i) (congrArg Prod.snd eq.symm)).trans (hb x rfl).symm
  simp [ReasonRepresentation.flip] at h

/-- Every reader for a sign which is still variable must start with a read. -/
theorem unmet {t : Test (Fin n) (Y × K)} {m : K → Fin n → Test (Fin n) Bool}
    {g : Input n → Y} {b : ℕ} (ok : Budget g (fun x => x) b t m) (k : K) :
    (known t k)ᶜ ⊆ active (m k) := by
  intro i hi
  simp only [active,Finset.mem_filter,Finset.mem_univ,true_and]
  cases e : m k i with
  | ask => rfl
  | stop v =>
    exfalso
    apply Finset.mem_compl.mp hi
    refine Finset.mem_filter.mpr ⟨Finset.mem_univ _,v,?_⟩
    intro x hx
    have h := (ok x).2.1 i
    rw [hx,e] at h
    exact h.symm

def localReader (t : Test (Fin n) (Y × K)) (k : K) (i : Fin n) :
    Test (Fin n) Bool :=
  if h : Settled t k i then .stop h.choose else .ask i Test.stop

theorem local_ok (t : Test (Fin n) (Y × K)) (x : Input n) (i : Fin n) :
    Test.run x (localReader t (Test.run x t).2 i) = x i := by
  unfold localReader
  split
  · rename_i h
    exact (h.choose_spec x rfl).symm
  · rfl

theorem local_bill (t : Test (Fin n) (Y × K)) (x : Input n) (k : K) :
    (∑ i, (Test.path x (localReader t k i)).length) = n-(known t k).card := by
  calc
    _ = ∑ i : Fin n, if i ∈ (known t k)ᶜ then 1 else (0 : ℕ) := by
      apply Finset.sum_congr rfl
      intro i _
      unfold localReader
      split <;> rename_i h <;> simp [Test.path,known,h]
    _ = _ := by
      rw [← Finset.sum_filter,show Finset.univ.filter (fun i => i ∈ (known t k)ᶜ) =
        (known t k)ᶜ from by ext; simp]
      simp [Finset.card_compl]

/-- The first report can be any function. For each first procedure,
the count of unsettled signs is the exact remaining work on every input. -/
theorem recovery [NeZero n] (g : Input n → Y) (b : ℕ) :
    Possible K g (fun x => x) b ↔
      ∃ t : Test (Fin n) (Y × K), ∀ x,
        (Test.run x t).1 = g x ∧
        (Test.path x t).length + (n-(known t (Test.run x t).2).card) ≤ b := by
  rw [reduction]
  constructor
  · rintro ⟨t,m,ok⟩
    refine ⟨t,fun x => ⟨(ok x).1,?_⟩⟩
    have h := (Finset.card_le_card (unmet ok (Test.run x t).2)).trans (paid _ x)
    rw [Finset.card_compl,Fintype.card_fin] at h
    exact le_trans (Nat.add_le_add_left h _) (ok x).2.2
  · rintro ⟨t,ok⟩
    refine ⟨t,localReader t,fun x => ⟨(ok x).1,local_ok t x,?_⟩⟩
    rw [local_bill]
    exact (ok x).2

theorem floor_bound [NeZero n] {g : Input n → Y} {b : ℕ}
    (ok : Possible K g (fun x => x) b) : n ≤ b := by
  obtain ⟨t,h⟩ := (recovery ..).mp ok
  let x : Input n := fun _ => false
  have read := (Finset.card_le_card (inspected t x)).trans (List.toFinset_card_le _)
  have cap := (h x).2
  omega

/-- A record specifies the preferences on this path, marking
unasked positions by none. -/
def record (t : Test (Fin n) Y) (x : Input n) (i : Fin n) :=
  if i ∈ Test.path x t then some (x i) else none

def tag : Test (Fin n) Y → Test (Fin n) (Y × (Fin n → Option Bool))
  | .stop y => .stop (y,fun _ => none)
  | .ask i f => .ask i fun b => (tag (f b)).bind fun y =>
    .stop (y.1,Function.update y.2 i (some b))

theorem tag_run (t : Test (Fin n) Y) (x : Input n) :
    Test.run x (tag t) = (Test.run x t,record t x) ∧
    Test.path x (tag t) = Test.path x t := by
  induction t with
  | stop => simp [tag,Test.run,Test.path]; funext i; simp [record,Test.path]
  | ask i f ih =>
    simp only [tag,Test.run,Test.path,Test.bind_laws,ih,List.append_nil]
    refine ⟨Prod.ext rfl ?_,trivial⟩
    funext j
    by_cases e : j = i <;> simp [e,Function.update,record,Test.path]

/-- Exact criterion for attaining the floor. The bound on distinct
records refers to actual inputs, with no count of unreachable branches. -/
theorem no_rereads [NeZero n] [Fintype K] (g : Input n → Y) :
    Possible K g (fun x => x) n ↔
    ∃ t : Test (Fin n) Y, (∀ x, Test.run x t = g x) ∧
      (∀ x, (Test.path x t).toFinset.card = (Test.path x t).length) ∧
      Nat.card (Set.range (record t)) ≤ Fintype.card K := by
  rw [recovery]
  constructor
  · rintro ⟨t,ok⟩
    let leaf (x : Input n) := (Test.run x t).2
    let a := t.bind fun y => Test.stop y.1
    have path (x : Input n) : Test.path x a = Test.path x t := by
      simp [a,Test.bind_laws,Test.path]
    have key (x : Input n) : known t (leaf x) = (Test.path x a).toFinset := by
      rw [path]
      apply Finset.eq_of_subset_of_card_le (inspected t x)
      have cap := (ok x).2
      have := List.toFinset_card_le (Test.path x t)
      omega
    refine ⟨a,fun x => by simp [a,Test.bind_laws,Test.run,(ok x).1],?_,?_⟩
    · intro x
      rw [← key,path]
      have cap := (ok x).2
      have := (Finset.card_le_card (inspected t x)).trans (List.toFinset_card_le _)
      unfold leaf
      omega
    · have same (x z : Input n) (e : leaf x = leaf z) : record a x = record a z := by
        funext i
        have eq := (key x).symm.trans ((congrArg (known t) e).trans (key z))
        have mem : i ∈ Test.path z a ↔ i ∈ Test.path x a := by
          simpa using (show i ∈ (Test.path z a).toFinset ↔ i ∈ (Test.path x a).toFinset by rw [eq])
        simp only [record,mem]
        split
        · rename_i used
          have force : i ∈ known t (leaf x) := by rw [key]; simpa using used
          obtain ⟨b,hb⟩ := (Finset.mem_filter.mp force).2
          rw [hb x rfl,hb z e.symm]
        · rfl
      choose x hx using fun y : Set.range (record a) => y.property
      have inj : Function.Injective (fun i => leaf (x i)) := by
        intro i j e
        exact Subtype.ext ((hx i).symm.trans ((same _ _ e).trans (hx j)))
      rw [Nat.card_eq_fintype_card]
      exact Fintype.card_le_of_injective _ inj
  · rintro ⟨a,answer,once,cap⟩
    rw [Nat.card_eq_fintype_card] at cap
    obtain ⟨enc⟩ := Function.Embedding.nonempty_of_card_le cap
    let default := enc ⟨record a (fun _ => false),Set.mem_range_self _⟩
    let pick (v : Fin n → Option Bool) :=
      if h : v ∈ Set.range (record a) then enc ⟨v,h⟩ else default
    let t := (tag a).bind fun y => Test.stop (y.1,pick y.2)
    have out (x : Input n) : Test.run x t = (g x,enc ⟨record a x,Set.mem_range_self _⟩) := by
      simp [t,Test.bind_laws,tag_run,Test.run,answer,pick]
    refine ⟨t,fun x => ⟨by rw [out],?_⟩⟩
    have sub : (Test.path x a).toFinset ⊆ known t (Test.run x t).2 := by
      intro i hi
      refine Finset.mem_filter.mpr ⟨Finset.mem_univ _,x i,?_⟩
      intro z eq
      simp only [out] at eq
      have e : record a z = record a x := congrArg Subtype.val (enc.injective eq)
      have v := congrFun e i
      simp only [record,ite_eq_left (List.mem_toFinset.mp hi)] at v
      split at v <;> simp_all only [Option.some.injEq,reduceCtorEq]
    have le := Finset.card_le_card sub
    rw [once] at le
    have upper : (Test.path x a).length ≤ n := by
      rw [← once]
      simpa using Finset.card_le_univ (Test.path x a).toFinset
    simp only [t,Test.bind_laws,Test.path,tag_run,List.append_nil] at *
    omega

def anyA (x : Input n) := decide (∃ i, x i = true)

def witness (o : Option (Fin n)) : Input n := fun i => decide (some i = o)

theorem distinguish (t : Test (Fin n) Bool) (ok : ∀ x, Test.run x t = anyA x) :
    Function.Injective (fun o => record t (witness o)) := by
  have hit (i : Fin n) : i ∈ Test.path (witness (some i)) t := by
    by_contra miss
    have e : Test.run (witness (some i)) t = Test.run (witness none) t := by
      apply Test.agrees
      intro j hj
      have ne : j ≠ i := by rintro rfl; contradiction
      simp [witness,ne]
    simp [ok,anyA,witness] at e
  have unique (i : Fin n) o (e : record t (witness (some i)) = record t (witness o)) :
      some i = o := by
    have h := congrFun e i
    simp only [record,ite_eq_left (hit i)] at h
    split at h <;> simp [witness] at h
    exact h
  rintro (_|i) (_|j) h
  · rfl
  · exact (unique j _ h.symm).symm
  · exact unique i _ h
  · exact unique i _ h

def findA : List (Fin n) → Test (Fin n) Bool
  | [] => .stop false
  | i::is => .ask i fun b => if b then .stop true else findA is

theorem find_spec (l : List (Fin n)) (x : Input n) (nd : l.Nodup) :
    (Test.run x (findA l) = true ↔ ∃ i ∈ l, x i = true) ∧
    (Test.path x (findA l)).Sublist l ∧
    ∃ o, record (findA l) x = record (findA l) (witness o) ∧
      ∀ i, o = some i → i ∈ l := by
  induction l with
  | nil =>
    refine ⟨by simp [findA,Test.run],List.Sublist.refl _,none,?_,by simp⟩
    funext i; simp [record,findA,Test.path]
  | cons i l ih =>
    obtain ⟨ok,sub,o,eq,mem⟩ := ih (List.nodup_cons.mp nd).2
    by_cases yes : x i = true
    · refine ⟨by simp [findA,Test.run,yes],?_,some i,?_,by simp⟩
      · simp [findA,Test.path,yes]
      · funext j
        by_cases e : j = i <;> simp [record,findA,Test.path,yes,witness,e]
    · have no : witness o i = false := by
        by_contra! h
        have same : o = some i := by simpa [witness,eq_comm] using h
        exact (List.nodup_cons.mp nd).1 (mem i same)
      refine ⟨?_,?_,o,?_,fun j hj => List.mem_cons_of_mem _ (mem j hj)⟩
      · simp [findA,Test.run,yes,ok]
      · simpa [findA,Test.path,yes] using sub.cons_cons i
      · funext j
        by_cases e : j = i
        · simp [record,findA,Test.path,e,yes,no]
        · simpa [record,findA,Test.path,yes,no,e] using congrFun eq j

theorem any_threshold [NeZero n] [Fintype K] :
    Possible K (anyA (n:=n)) (fun x => x) n ↔ n+1 ≤ Fintype.card K := by
  rw [no_rereads]
  constructor
  · rintro ⟨t,ok,_,cap⟩
    let key (o : Option (Fin n)) : Set.range (record t) := ⟨_,Set.mem_range_self (witness o)⟩
    have inj : Function.Injective key := fun _ _ h => distinguish t ok (congrArg Subtype.val h)
    rw [Nat.card_eq_fintype_card] at cap
    simpa using (Fintype.card_le_of_injective key inj).trans cap
  · intro enough
    let l := List.finRange n
    have spec := fun x => find_spec l x (List.nodup_finRange _)
    refine ⟨findA l,?_,?_,?_⟩
    · intro x
      apply Bool.eq_iff_iff.mpr
      simpa [anyA,l] using (spec x).1
    · intro x
      exact List.toFinset_card_of_nodup ((List.nodup_finRange _).sublist (spec x).2.1)
    · let key (o : Option (Fin n)) : Set.range (record (findA l)) :=
        ⟨_,Set.mem_range_self (witness o)⟩
      have onto : Function.Surjective key := by
        rintro ⟨_,x,rfl⟩
        obtain ⟨o,h,_⟩ := (spec x).2.2
        exact ⟨o,Subtype.ext h.symm⟩
      rw [Nat.card_eq_fintype_card]
      exact (Fintype.card_le_of_surjective key onto).trans (by simpa using enough)

end Recovery

/-- X indexes any selection of inputs with pairwise different required
report vectors. The cover is derived from correctness on actual systems. -/
theorem distinct_reports [NeZero n] [Fintype K] {f : Input n → J → Bool} {b : ℕ}
    (ok : Feasible K f b) {X : Type} [Fintype X] (sample : X → Input n)
    (diff : Function.Injective (fun i => f (sample i))) :
    Fintype.card X ≤ Fintype.card K * 2^(b-n) := by
  classical
  obtain ⟨_,ts,cov⟩ := necessary ok
  choose k right cost using fun i => cov (sample i)
  let A (k : K) := active (ts k)
  have small (i : X) : (A (k i)).card ≤ b-n := (paid _ _).trans (cost i)
  let part (k : K) := if (A k).card ≤ b-n then A k else ∅
  let key (i : X) : Σ k : K, ↥(part k) → Bool :=
    ⟨k i,fun j => f (sample i) j.val⟩
  have inj : Function.Injective key := by
    intro i l eq
    have e : k i = k l := congrArg Sigma.fst eq
    have same (u v : K)
        (h : (⟨u,fun j => f (sample i) j.val⟩ : Σ k : K, ↥(part k) → Bool) =
          ⟨v,fun j => f (sample l) j.val⟩) :
        ∀ j ∈ part u, f (sample i) j = f (sample l) j := by
      obtain ⟨rfl,h'⟩ := Sigma.mk.inj h
      intro j hj
      exact congrFun (eq_of_heq h') ⟨j,hj⟩
    apply diff
    funext j
    change f (sample i) j = f (sample l) j
    by_cases a : j ∈ A (k i)
    · exact same _ _ eq j (by simpa [part,small] using a)
    · have fixed : queries (ts (k i) j) = false := by simpa [A,active] using a
      rw [← right i j,← right l j,← e]
      cases t : ts (k i) j with
      | stop => rfl
      | ask => simp [t,queries] at fixed
  have cap := Fintype.card_le_of_injective key inj
  rw [Fintype.card_sigma] at cap
  apply cap.trans
  calc
    _ ≤ ∑ _k : K, 2^(b-n) := by
      apply Finset.sum_le_sum
      intro u _
      simp only [Fintype.card_fun,Fintype.card_bool,Fintype.card_coe]
      apply Nat.pow_le_pow_right (by decide)
      unfold part
      split <;> simp_all only [Finset.card_empty,Nat.zero_le]
    _ = _ := by simp

/-- Retain h signs in the choice of entry. Ask the other r individuals
independently. The prefix assignment is compiled into the first stage. -/
theorem keep [Fintype K] (h r : ℕ) (room : 2^h ≤ Fintype.card K) :
    Feasible K (fun x : Input (h+r) => x) (h+r+r) := by
  have card : Fintype.card (Input h) ≤ Fintype.card K := by
    simpa [Input,Signs] using room
  obtain ⟨enc⟩ := Function.Embedding.nonempty_of_card_le card
  let dec := Function.invFun enc
  let front (k : K) (i : Fin h) : Test (Fin (h+r)) Bool := .stop (dec k i)
  let back (i : Fin r) : Test (Fin (h+r)) Bool := .ask (Fin.natAdd h i) Test.stop
  let menu (k : K) := Fin.append (front k) back
  apply sufficient (by omega) menu
  intro x
  let part : Input h := fun i => x (Fin.castAdd r i)
  refine ⟨enc part,?_,?_⟩
  · intro j
    refine Fin.addCases (m:=h) (n:=r) ?_ ?_ j
    · intro i
      have e : dec (enc part) = part := Function.leftInverse_invFun enc.injective _
      simp [menu,front,Test.run,e]; rfl
    · intro i
      simp [menu,back,Test.run]
  · rw [Fin.sum_univ_add]
    simp [menu,front,back,Test.path]

theorem exact_budget [NeZero n] [Fintype K] (b : ℕ) :
    Feasible K (fun x : Input n => x) b ↔
      n ≤ b ∧ 2^n ≤ Fintype.card K * 2^(b-n) := by
  constructor
  · intro ok
    have card := distinct_reports ok (fun x => x) (fun _ _ eq => eq)
    exact ⟨(necessary ok).1,by simpa [Input,Signs] using card⟩
  · rintro ⟨le,cap⟩
    let r := min n (b-n)
    let h := n-r
    have sum : h+r = n := by unfold h r; omega
    have room : 2^h ≤ Fintype.card K := by
      by_cases l : b-n ≤ n
      · have e : b-n = r := by unfold r; omega
        rw [e,← sum,pow_add] at cap
        exact Nat.le_of_mul_le_mul_right cap (by positivity)
      · have nz : Fintype.card K ≠ 0 := by
          intro e
          rw [e,zero_mul] at cap
          exact (by positivity : 0 < (2:ℕ)^n).not_ge cap
        rw [show h = 0 by unfold h r; omega,pow_zero]
        omega
    have a := keep h r room
    rw [sum] at a
    obtain ⟨m,q,t,u,works⟩ := a
    refine ⟨m,q,t,u,?_⟩
    intro s x hx
    obtain ⟨correct,right,price⟩ := works s x hx
    exact ⟨correct,right,price.trans (by unfold r; omega)⟩


/-- The result for a budget of 2^h possible entries, including alignment
of the first report and the cost of all the readers on the same input. -/
theorem powers [NeZero n] (h b : ℕ) :
    Feasible (Fin (2^h)) (fun x : Input n => x) b ↔
      n ≤ b ∧ 2*n ≤ b+h := by
  rw [exact_budget,Fintype.card_fin,← pow_add,Nat.pow_le_pow_iff_right (by decide : 1 < 2)]
  omega

/-- One question in the second stage can report a specified sign. -/
theorem single [NeZero n] (i : Fin n) :
    Feasible Unit (fun x : Input n => fun _ : Unit => x i) (n+1) := by
  apply sufficient (by omega) (fun _ _ => Test.ask i Test.stop)
  intro x
  exact ⟨(),fun _ => rfl,by simp [Test.path]⟩

/-- Asking for parity again with only one possible continuation loses
all the first stage's work. -/
theorem again [NeZero n] (b : ℕ) :
    Feasible Unit (fun x : Input n => fun _ : Unit => parity x) b ↔ 2*n ≤ b := by
  constructor
  · intro ok
    obtain ⟨_,menu,cov⟩ := necessary ok
    have right (x : Input n) : Test.run x (menu () ()) = parity x :=
      (cov x).choose_spec.1 ()
    let x : Input n := fun _ => false
    have le := Test.all_reads _ right x
    obtain ⟨⟨⟩,_,cap⟩ := cov x
    simp at cap le
    have : n ≤ b-n := le.trans cap
    omega
  · intro le
    let t := (collect (List.finRange n)).bind fun x => Test.stop (parity x)
    apply sufficient (by omega) (fun _ _ => t)
    intro x
    have e : Test.run x (collect (List.finRange n)) = x :=
      funext fun i => (collected (List.finRange n) x).2 _ (by simp)
    refine ⟨(),?_,?_⟩
    · intro j
      simp [t,Test.bind_laws,Test.run,e]
    · simp [t,Test.bind_laws,Test.path,(collected (List.finRange n) x).1]
      omega

theorem pass_parity [NeZero n] :
    Feasible Bool (fun x : Input n => fun _ : Unit => parity x) n := by
  apply sufficient le_rfl (fun k _ => Test.stop k)
  exact fun x => ⟨parity x,fun _ => rfl,by simp [Test.path]⟩

theorem eight :
    Feasible (Fin 16) (fun x : Input 8 => x) 12 ∧
    ¬ Feasible (Fin 15) (fun x : Input 8 => x) 12 ∧
    ¬ Feasible (Fin 16) (fun x : Input 8 => x) 11 := by
  simp only [exact_budget,Fintype.card_fin]
  decide

end Reports

namespace Literal
open Reports
variable {n h : ℕ}

abbrev State (h : ℕ) := Bool × Input h
structure Table (n h : ℕ) where
  next : Fin n → State h → Bool → State h
  report : Input h → Fin n → Bool → Bool

/-- The width is written in unary with a terminator. One body position
for each successor bit and each of the two possible local reports. -/
abbrev Field (n h : ℕ) :=
  (Fin n × State h × Bool × Option (Fin h)) ⊕ (Input h × Fin n × Bool)

def body (t : Table n h) : Field n h → Bool
  | .inl (i,s,b,none) => (t.next i s b).1
  | .inl (i,s,b,some j) => (t.next i s b).2 j
  | .inr (a,i,b) => t.report a i b

def listing (t : Table n h) :=
  List.replicate h true ++ [false] ++
    List.ofFn (fun i => body t ((Fintype.equivFin (Field n h)).symm i))

def bits (n h : ℕ) := h+1 + n*2^h*(4*(h+1)+2)

theorem size (t : Table n h) : (listing t).length = bits n h := by
  simp [listing,bits,Field,State,Input,Signs]
  ring

theorem distinct : Function.Injective (listing (n:=n) (h:=h)) := by
  intro t u eq
  unfold listing at eq
  have e := List.ofFn_injective (List.append_cancel_left eq)
  have same (j : Field n h) : body t j = body u j := by
    simpa using congrFun e (Fintype.equivFin _ j)
  have next : t.next = u.next := by
    funext i s b
    exact Prod.ext (same (.inl (i,s,b,none))) (funext fun j => same (.inl (i,s,b,some j)))
  have report : t.report = u.report := by
    funext a i b
    exact same (.inr (a,i,b))
  cases t; cases u
  congr

theorem increasing {l : ℕ} (le : h ≤ l) : bits n h ≤ bits n l := by
  unfold bits
  exact Nat.add_le_add (by omega)
    (Nat.mul_le_mul (Nat.mul_le_mul_left n (Nat.pow_le_pow_right (by decide) le)) (by omega))

/-- Literal successor addresses in a fixed order. No table is input data. -/
def scan (t : Table n h) : List (Fin n) → State h → Test (Fin n) (State h)
  | [], s => .stop s
  | i::is, s => .ask i fun b => scan t is (t.next i s b)

def start (t : Table n h) := scan t (List.finRange n) (false,fun _ => false)

def following (t : Table n h) (a : Input h) (i : Fin n) : Test (Fin n) Bool :=
  if t.report a i false = t.report a i true then .stop (t.report a i false)
  else .ask i fun b => .stop (t.report a i b)

def Solves (t : Table n h) (b : ℕ) :=
  Works (fun x : Input n => x) b individual (ordinary (start t))
    (fun a i => ordinary (following t a i))

theorem lower [NeZero n] (t : Table n h) (r : ℕ) (ok : Solves t (n+r)) : n ≤ h+r := by
  have works : Feasible (Input h) (fun x : Input n => x) (n+r) :=
    ⟨n,individual,ordinary (start t),fun a i => ordinary (following t a i),ok⟩
  have e := ((exact_budget _).mp works).2
  simpa [Input,Signs,Fintype.card_fun,← pow_add,Nat.pow_le_pow_iff_right] using e

/-- Compute parity in the first component and remember the first h signs
in the choice of successor. Unseen positions always have fixed defaults. -/
def remember (h r : ℕ) : Table (h+r) h where
  next i s b := (s.1 ^^ b, fun j => if Fin.castAdd r j = i then b else s.2 j)
  report a := Fin.append (fun i _ => a i) (fun _ b => b)

theorem walked (h r : ℕ) (x : Input (h+r)) (l : List (Fin (h+r))) (s : State h) :
    let t := scan (remember h r) l s
    (Test.path x t).length = l.length ∧
    (Test.run x t).1.toNat = (s.1.toNat + (l.map fun i => (x i).toNat).sum)%2 ∧
    ∀ j, (Test.run x t).2 j =
      if Fin.castAdd r j ∈ l then x (Fin.castAdd r j) else s.2 j := by
  induction l generalizing s with
  | nil =>
    simp only [scan,Test.run,Test.path]
    cases e : s.1 <;> simp
  | cons i l ih =>
    simp only [scan,Test.path,Test.run,List.length_cons,List.map_cons,List.sum_cons]
    obtain ⟨len,odd,part⟩ := ih ((remember h r).next i s (x i))
    refine ⟨by rw [len],?_,?_⟩
    · rw [odd]
      simp only [remember]
      cases s.1 <;> cases x i <;> simp; omega
    · intro j
      rw [part]
      simp only [remember,List.mem_cons]
      split_ifs <;> grind

theorem scan_spec (h r : ℕ) (x : Input (h+r)) :
    Test.run x (start (remember h r)) =
      (parity x,fun j => x (Fin.castAdd r j)) ∧
    (Test.path x (start (remember h r))).length = h+r := by
  obtain ⟨len,p,sign⟩ := walked h r x (List.finRange _) (false,fun _ => false)
  rw [← List.sum_toFinset _ (List.nodup_finRange _), List.toFinset_finRange] at p
  simp only [Bool.toNat_false,zero_add] at p
  refine ⟨Prod.ext ?_ (funext fun i => by simpa [start] using sign i),by simpa [start] using len⟩
  simp only [start,parity,← p]
  cases (Test.run x (scan (remember h r) (List.finRange _) (false,fun _ => false))).1 <;> rfl

theorem upper (h r : ℕ) : Solves (remember h r) (h+r+r) := by
  intro s x signs
  let a := fun i => Reports.ask s (individual i)
  have run (t : Test (Fin (h+r)) Bool) := ordinary_ok t x a signs
  have entry := ordinary_ok (start (remember h r)) x a signs
  simp only [a] at run entry
  simp only [entry,scan_spec,run,true_and]
  constructor
  · intro i
    refine Fin.addCases (m:=h) (n:=r) ?_ ?_ i
    · intro j; simp [following,remember,Test.run]
    · intro j; simp [following,remember,Test.run]
  · rw [Fin.sum_univ_add]
    simp [following,remember,Test.path]

theorem bit_budget (h r L : ℕ) [NeZero (h+r)] :
    (∃ (l : ℕ) (t : Table (h+r) l), (listing t).length ≤ L ∧ Solves t (h+r+r)) ↔
      bits (h+r) h ≤ L := by
  constructor
  · rintro ⟨l,t,short,ok⟩
    rw [size] at short
    have := lower t r ok
    exact (increasing (by omega : h ≤ l)).trans short
  · intro le
    exact ⟨h,remember h r,by rwa [size],upper h r⟩

theorem eight_bits :
    bits 8 0 = 49 ∧ bits 8 2 = 451 ∧ bits 8 4 = 2821 ∧
    bits 8 6 = 15367 ∧ bits 8 8 = 77833 := by decide

/-- A second convention for exactly the same tables. A tag selects a
literal listing or the fixed successor rule of §6.2 with a unary width. -/
abbrev Full (n : ℕ) := Σ l, Table n l
abbrev Writing (n : ℕ) := Full n ⊕ Fin (n+1)

def write : Writing n → List Bool
  | .inl t => false :: listing t.2
  | .inr i => true :: (List.replicate i.val true ++ [false])

theorem unambiguous : Function.Injective (write (n:=n)) := by
  rintro (⟨i,t⟩|i) (⟨j,u⟩|j) eq
  · have e : listing t = listing u := (List.cons.inj eq).2
    have len := congrArg List.length e
    rw [size,size] at len
    have strict : StrictMono (bits n) := by
      intro a b lt
      exact Nat.add_lt_add_of_lt_of_le (by omega : a+1 < b+1)
        (Nat.mul_le_mul (Nat.mul_le_mul_left n (Nat.pow_le_pow_right (by decide) lt.le))
          (by omega))
    obtain rfl := strict.injective len
    rw [distinct e]
  · simp [write] at eq
  · simp [write] at eq
  · have len := congrArg List.length eq
    simp [write] at len
    rw [Fin.ext len]

def expandRule (h r : ℕ) (eq : h+r = n) : Full n :=
  eq ▸ (⟨h,remember h r⟩ : Full (h+r))

def expand : Writing n → Full n
  | .inl t => t
  | .inr i => expandRule i.val (n-i.val) (Nat.add_sub_of_le (by omega))

def rule (h r : ℕ) : Writing (h+r) := .inr ⟨h,by omega⟩

theorem expanded (h r : ℕ) :
    expand (rule h r) = (⟨h,remember h r⟩ : Full (h+r)) := by
  have aux (b : ℕ) (e : h+b = h+r) :
      expandRule h b e = (⟨h,remember h r⟩ : Full (h+r)) := by
    have : b = r := by omega
    subst b
    rfl
  exact aux (h+r-h) _

theorem width (w : Writing n) : (expand w).1 + 2 ≤ (write w).length := by
  cases w with
  | inl t => simp [expand,write,size,bits]
  | inr i =>
    have fst (a b : ℕ) (e : a+b = n) : (expandRule a b e).1 = a := by
      subst n; rfl
    simp [expand,write,fst]

/-- Expansion changes the available length. Every test of the actual
procedure is preserved, including joint bounds on the same runs. -/
theorem expansion (w : Writing n) (le : (write w).length ≤ h+2) :
    (listing (expand w).2).length ≤ bits n h := by
  rw [size]
  exact increasing (by have := width w; omega)

def literal (t : Full n) := listing t.2

theorem literal_injective : Function.Injective (literal (n:=n)) := by
  intro t u e
  exact Sum.inl.inj (unambiguous (show write (.inl t) = write (.inl u) from
    congrArg (false :: ·) e))

open Prescription in
theorem two_conventions {T : Type} (correct : Full n → Prop) (pass : Full n → T → Prop)
    (h L : ℕ) :
    Matches (eligible write (correct ∘ expand)) (eligible literal correct)
      (h+2) (bits n h) (pass ∘ expand) pass ∧
    Matches (eligible literal correct) (eligible write (correct ∘ expand))
      L (L+1) pass (pass ∘ expand) := by
  constructor
  · exact expansion_matches unambiguous literal_injective expand correct pass expansion
  · intro t ht
    obtain ⟨le,ok⟩ := (fits_eligible literal_injective _ _ _).mp ht
    refine ⟨.inl t,(fits_eligible unambiguous _ _ _).mpr ⟨?_,ok⟩,fun _ h => h⟩
    exact Nat.succ_le_succ le

theorem rule_budget (h r L : ℕ) [NeZero (h+r)] :
    (∃ w : Writing (h+r), (write w).length ≤ L ∧ Solves (expand w).2 (h+r+r)) ↔
      h+2 ≤ L := by
  constructor
  · rintro ⟨w,le,ok⟩
    have := lower _ r ok
    have := width w
    omega
  · intro le
    exact ⟨rule h r,by simp [write,rule]; omega,by rw [expanded]; exact upper h r⟩

theorem six_positions :
    write (rule 4 4) = [true,true,true,true,true,false] ∧
    (listing (expand (rule 4 4)).2).length = 2821 ∧ Solves (expand (rule 4 4)).2 12 := by
  rw [expanded,size]
  exact ⟨rfl,rfl,upper 4 4⟩

end Literal
end ReasonDescription

namespace ReasonDescription.Search
open ReasonAlgorithm ReasonRelationships ReasonRepresentation ReasonSpace.Paper Reports
variable {n : ℕ}

/-- Rank the first visits to individuals, discarding any gaps. -/
theorem compress (f : Fin n → ℕ) (inj : Function.Injective f) :
    ∃ e : Equiv.Perm (Fin n), ∀ i, (e i).val ≤ f i := by
  let s := Finset.univ.image f
  have card : s.card = n := by simp [s,Finset.card_image_of_injective _ inj]
  let g := s.orderEmbOfFin card
  have on (i : Fin n) : ∃ j, g j = f i := by
    change f i ∈ Set.range ⇑(s.orderEmbOfFin card)
    rw [Finset.range_orderEmbOfFin]
    simp [s]
  choose a ha using on
  have mono (i : Fin n) : i.val ≤ g i := by
    obtain ⟨j,h⟩ := i
    induction j with
    | zero => exact Nat.zero_le _
    | succ j ih =>
      exact Nat.succ_le_of_lt ((ih (by omega)).trans_lt (g.strictMono (by simp)))
  have ia : Function.Injective a := by
    intro i j eq
    exact inj (by rw [← ha,← ha j,eq])
  exact ⟨Equiv.ofBijective a (Fintype.bijective_iff_injective_and_card a |>.mpr ⟨ia,rfl⟩),
    fun i => (mono (a i)).trans_eq (ha i)⟩

def noA : Input n := fun _ => false

/-- Up to the first positive answer, the two runs take the same branches. -/
theorem diverge (t : Test (Fin n) Bool) (x : Input n)
    (ne : Test.run x t ≠ Test.run noA t) :
    ∃ i, x i = true ∧ i ∈ Test.path noA t ∧
      (Test.path noA t).idxOf i < (Test.path x t).length := by
  induction t with
  | stop => exact (ne rfl).elim
  | ask i k ih =>
    by_cases yes : x i = true
    · exact ⟨i,yes,by simp [Test.path],by simp [Test.path]⟩
    have neg : x i = false := by simpa using yes
    obtain ⟨j,hj,mem,lt⟩ := ih false (by simpa [Test.run,noA,neg] using ne)
    have diff : i ≠ j := by rintro rfl; contradiction
    exact ⟨j,hj,by simpa [Test.path,noA,diff,Ne.symm diff] using mem,
      by simpa [Test.path,noA,neg,List.idxOf_cons,diff] using lt⟩

def order (e : Equiv.Perm (Fin n)) := List.ofFn e.symm

theorem visits (e : Equiv.Perm (Fin n)) (i : Fin n) : i ∈ order e := by
  exact List.mem_ofFn.mpr ⟨e i,e.symm_apply_apply _⟩

theorem index (e : Equiv.Perm (Fin n)) (i : Fin n) :
    (order e).idxOf i = (e i).val := by
  have nd : (order e).Nodup := List.nodup_ofFn.mpr e.symm.injective
  simpa [order] using nd.idxOf_getElem (e i).val (by simp [order])

def profile (e : Equiv.Perm (Fin n)) (x : Input n) :=
  (Test.path x (findA (order e))).length

theorem right (e : Equiv.Perm (Fin n)) (x : Input n) :
    Test.run x (findA (order e)) = anyA x := by
  have ok := (find_spec (order e) x (List.nodup_ofFn.mpr e.symm.injective)).1
  rw [Bool.eq_iff_iff]
  simpa [anyA,visits] using ok

theorem stop_by (l : List (Fin n)) (x : Input n) (i : Fin n) (yes : x i = true) :
    (Test.path x (findA l)).length ≤ l.idxOf i + 1 := by
  induction l with
  | nil => simp [findA,Test.path]
  | cons j l ih =>
    by_cases h : x j = true
    · simp [findA,Test.path,h]
    have diff : j ≠ i := by rintro rfl; contradiction
    simpa [findA,Test.path,h,List.idxOf_cons,diff] using ih

theorem single (e : Equiv.Perm (Fin n)) (i : Fin n) :
    profile e (witness (some i)) = (e i).val+1 := by
  suffices ∀ l : List (Fin n), i ∈ l →
      (Test.path (witness (some i)) (findA l)).length = l.idxOf i + 1 by
    rw [profile,this _ (visits e i),index]
  intro l
  induction l with
  | nil => simp
  | cons j l ih =>
    by_cases eq : j = i
    · simp [eq,findA,Test.path,witness]
    · intro h
      have m : i ∈ l := by simpa [Ne.symm eq] using h
      simp [findA,Test.path,witness,eq,ih m]

theorem dominates (t : Test (Fin n) Bool) (ok : ∀ x, Test.run x t = anyA x) :
    ∃ e, ∀ x, profile e x ≤ (Test.path x t).length := by
  let l := Test.path noA t
  have mem (i : Fin n) : i ∈ l := by
    obtain ⟨j,eq,hj,_⟩ := diverge t (witness (some i)) (by simp [ok,noA,anyA,witness])
    have : j = i := by simpa [witness] using eq
    exact this ▸ hj
  have inj : Function.Injective (fun i => l.idxOf i) :=
    fun i _ eq => (List.idxOf_inj (mem i)).mp eq
  obtain ⟨e,rank⟩ := compress _ inj
  refine ⟨e,fun x => ?_⟩
  by_cases h : x = noA
  · subst x
    exact (find_spec (order e) noA (List.nodup_ofFn.mpr e.symm.injective)).2.1.length_le.trans
      ((List.nodup_ofFn.mpr e.symm.injective).length_le_of_subset (fun i _ => mem i))
  have yes : ∃ i, x i = true := by
    by_contra! no
    exact h (funext fun i => by simpa [noA] using no i)
  obtain ⟨i,hi,_,lt⟩ := diverge t x (by simp [ok,noA,anyA,yes])
  exact (stop_by _ x i hi).trans (by rw [index]; exact Nat.succ_le_of_lt ((rank i).trans_lt lt))

theorem incomparable {e d : Equiv.Perm (Fin n)} (le : profile e ≤ profile d) : e = d := by
  have rank (i : Fin n) : (e i).val ≤ (d i).val := by
    simpa only [single,Nat.add_le_add_iff_right] using le (witness (some i))
  have sum : (∑ i, (e i).val) = ∑ i, (d i).val :=
    (Equiv.sum_comp e Fin.val).trans (Equiv.sum_comp d Fin.val).symm
  ext i
  exact (rank i).antisymm (le_of_not_gt fun lt => sum.not_lt
    (Finset.sum_lt_sum (fun i _ => rank i) ⟨i,Finset.mem_univ _,lt⟩))

/-- One bound for each sign pattern, required on every realization. -/
def attainable (n : ℕ) : Set (Input n → ℕ) :=
  {b | ∃ (m : ℕ) (qs : Fin m → Question n) (t : Tree (Fin m) Bool),
    ∀ (s : Laws (Labels n)) (x : Input n),
      (∀ i, ask s (individual i) = if x i then .lt else .gt) →
      let a := fun q => ask s (qs q)
      Tree.run a t = anyA x ∧ Tree.reads a t ≤ b x}

theorem complete [NeZero n] :
    Frontier.generates (attainable n) (Set.range (profile (n:=n))) := by
  intro b
  constructor
  · rintro ⟨m,qs,t,ok⟩
    obtain ⟨u,real,ind,one⟩ := one_sign qs
    choose i hi using one
    let a (x : Input n) (q : Fin m) := answer (qs q) (u x)
    let r := restrictTree i a t
    have valid (x : Input n) : Test.run x r = anyA x ∧ (Test.path x r).length ≤ b x := by
      have h := ok (system (u x) (real x).1) x fun j => by rw [drawn _ (real x),ind]
      simp only [drawn _ (real x)] at h
      simp only [r,restricted i a hi]
      exact h
    obtain ⟨e,le⟩ := dominates r (fun x => (valid x).1)
    exact ⟨profile e,Set.mem_range_self e,fun x => (le x).trans (valid x).2⟩
  · rintro ⟨_,⟨e,rfl⟩,le⟩
    refine ⟨n,individual,ordinary (findA (order e)),?_⟩
    intro s x signs
    have ok := ordinary_ok (findA (order e)) x (fun i => ask s (individual i)) signs
    simp only [ok,right,true_and]
    exact le x

theorem minimal [NeZero n] :
    Frontier.best (attainable n) = Set.range (profile (n:=n)) := by
  apply Set.Subset.antisymm (Frontier.unavoidable complete)
  rintro _ ⟨e,rfl⟩
  refine ⟨(complete _).mpr ⟨_,Set.mem_range_self e,le_rfl⟩,?_⟩
  intro v hv le
  obtain ⟨_,⟨d,rfl⟩,dv⟩ := (complete v).mp hv
  rwa [← incomparable (dv.trans le)]

theorem count [NeZero n] : (Frontier.best (attainable n)).ncard = n.factorial := by
  have inj : Function.Injective (profile (n:=n)) := fun _ _ h => incomparable h.le
  rw [minimal,Set.ncard_range_of_injective inj,Nat.card_eq_fintype_card,
    Fintype.card_perm,Fintype.card_fin]

theorem worst [NeZero n] (w : ℕ) : (fun _ => w) ∈ attainable n ↔ n ≤ w := by
  rw [complete]
  constructor
  · rintro ⟨_,⟨e,rfl⟩,le⟩
    let last : Fin n := ⟨n-1,by have := NeZero.pos n; omega⟩
    have h : profile e (witness (some (e.symm last))) ≤ w := le _
    rw [single,Equiv.apply_symm_apply] at h
    exact (Nat.sub_add_cancel (NeZero.pos n)).ge.trans h
  · intro le
    let e := Equiv.refl (Fin n)
    refine ⟨_,Set.mem_range_self e,fun x => ?_⟩
    have bound := (find_spec (order e) x (List.nodup_ofFn.mpr e.symm.injective)).2.1.length_le
    exact bound.trans (by simpa [order] using le)

/-- An explicit convention listing every search order, with length as
the index. The n! orders already realize all attainable budgets. -/
def byLength (n : ℕ) (s : List Bool) : Option (Equiv.Perm (Fin n)) :=
  if h : s.length < Fintype.card (Equiv.Perm (Fin n)) then
    some ((Fintype.equivFin _).symm ⟨s.length,h⟩) else none

theorem listed [NeZero n] : Frontier.feasible (byLength n) profile = attainable n := by
  ext b
  rw [complete b]
  constructor
  · rintro ⟨s,e,_,le⟩
    exact ⟨_,Set.mem_range_self e,le⟩
  · rintro ⟨_,⟨e,rfl⟩,le⟩
    let i := Fintype.equivFin _ e
    refine ⟨List.replicate i.val false,e,?_,le⟩
    unfold byLength
    split
    · rename_i h
      have eq : (⟨(List.replicate i.val false).length,h⟩ : Fin _) = i := Fin.ext (by simp)
      rw [eq]
      simp [i]
    · rename_i h
      exact (h (by simp)).elim

theorem threshold {P : Type} [NeZero n] (A : List Bool → Option P) (cost : P → Input n → ℕ)
    (full : Frontier.feasible A cost = attainable n) (m : ℕ) :
    (∃ B, Frontier.same A B ∧ Frontier.preserves B cost m) ↔ n.factorial < 2^(m+1) := by
  rw [Frontier.capacity,full,count]
  have gen : Frontier.generates (attainable n) (Frontier.best (attainable n)) := by
    rw [minimal]
    exact complete
  have fin : (Frontier.best (attainable n)).Finite := by
    rw [minimal]
    exact Set.finite_range _
  simp only [fin,gen,true_and]

theorem any_size (n m : ℕ) [NeZero n] :
    (∃ B, Frontier.same (byLength n) B ∧ Frontier.preserves B profile m) ↔
      n.factorial < 2^(m+1) :=
  threshold _ _ listed m

theorem eight (m : ℕ) :
    (∃ B, Frontier.same (byLength 8) B ∧ Frontier.preserves B profile m) ↔ 15 ≤ m := by
  rw [any_size]
  have low : 2^15 ≤ Nat.factorial 8 := by decide
  have high : Nat.factorial 8 < 2^16 := by decide
  constructor
  · intro h
    by_contra! no
    exact h.not_ge ((Nat.pow_le_pow_right (by decide) (by omega : m+1 ≤ 15)).trans low)
  · intro h
    exact high.trans_le (Nat.pow_le_pow_right (by decide) (by omega))

end ReasonDescription.Search
