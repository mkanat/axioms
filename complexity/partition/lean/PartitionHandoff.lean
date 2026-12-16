import ReasonSpace.Consequences.Decisions.Comparisons

/-! Repeated PARTITION decisions. The input has two end pieces and m pairs.
The coordinates below are witnesses in a proof drawing. Controllers see only
the results of ordinary and half-distance comparisons. -/
noncomputable section
namespace ReasonPartition.Handoff
open ReasonSpace ReasonSpace.Paper

variable {m : ℕ}
abbrev Request (m : ℕ) := Fin m → Bool
def blank : Request m := fun _ => false
def flip (i : Fin m) : Request m := fun j => decide (j = i)
def edge (j : ℕ) := 4*j+2
def cut (x : Request m) (i : Fin m) := edge i.val + if x i then 1 else 2
def finish (m : ℕ) := 8*m+2

theorem inside (x : Request m) (i : Fin m) :
    edge i.val < cut x i ∧ cut x i < edge (i.val+1) := by
  simp only [cut, edge]; split <;> omega

/-- A subset can take the initial piece, the last piece, and either
or both pieces in each pair. The lengths are actual cut differences. -/
def share (x : Request m) (first last : Bool) (l r : Finset (Fin m)) :=
  (if first then edge 0 else 0) + (if last then finish m - edge m else 0) +
    (∑ i ∈ l, (cut x i - edge i.val)) + ∑ i ∈ r, (edge (i.val+1) - cut x i)

def Divides (x : Request m) : Prop :=
  ∃ first last l r, 2 * share x first last l r = finish m

theorem partition (x : Request m) : Divides x ↔ ∃ i, x i = true := by
  constructor
  · intro yes
    by_contra! no
    obtain ⟨a,b,l,r,h⟩ := yes
    have left (i : Fin m) : cut x i - edge i.val = 2 := by simp [cut,no]
    have right (i : Fin m) : edge (i.val+1) - cut x i = 2 := by
      simp [cut,edge,no]; omega
    simp only [share,left,right,Finset.sum_const,smul_eq_mul] at h
    cases a <;> cases b <;> simp [edge,finish] at h <;> omega
  · rintro ⟨i,hi⟩
    refine ⟨false,true,{i},∅,?_⟩
    simp [share,cut,hi,edge,finish]; omega

theorem no_blank : ¬Divides (blank (m:=m)) := by simp [partition,blank]
theorem yes_flip (i : Fin m) : Divides (flip i) := (partition _).2 ⟨i, by simp [flip]⟩

/-- Strictly interior request flags. The constructor reads their individual
preferences, not a supplied numerical list or a supplied verdict. -/
def Flags (x : Request m) (p : Fin m → ℝ) : Prop :=
  Function.Injective p ∧ ∀ i, 0 < p i ∧ p i < 1 ∧
    (if x i then 1/2 < p i else p i < 1/2)

theorem feasible (x : Request m) : ∃ p, Flags x p := by
  let d : ℝ := 2*((m:ℝ)+1)
  let t (i : Fin m) : ℝ := (i.val+1:ℝ)/d
  have pos : 0 < d := by unfold d; positivity
  have lo (i : Fin m) : 0 < t i := by unfold t; positivity
  have hi (i : Fin m) : t i < 1/2 := by
    unfold t; rw [div_lt_iff₀ pos]
    have lt : (i.val:ℝ) < m := by exact_mod_cast i.isLt
    unfold d; linarith
  refine ⟨fun i => if x i then t i+1/2 else t i,?_,?_⟩
  · intro i j eq
    dsimp only at eq
    have same : t i = t j := by
      split_ifs at eq <;> linarith [lo i,lo j,hi i,hi j]
    have e := (div_left_inj₀ pos.ne').mp same
    apply Fin.ext
    exact_mod_cast add_right_cancel e
  · intro i
    dsimp only; split <;> refine ⟨?_,?_,?_⟩ <;> linarith [lo i,hi i]

theorem read_flags {x : Request m} {p : Fin m → ℝ} (hp : Flags x p) (i : Fin m) :
    decide (dist (p i) 1 < dist (p i) 0) = x i := by
  obtain ⟨a,b,c⟩ := hp.2 i
  rw [Real.dist_eq,Real.dist_eq,sub_zero,abs_of_pos a,abs_of_neg (by linarith)]
  cases e : x i <;> simp [e] at c ⊢ <;> linarith

/-- One fresh placement is forced by the two midpoint tests of the
space paper. The relation keeps previously constructed positions. -/
inductive Build : Finset ℕ → ℕ → Prop
  | start : Build {0,1} 0
  | step {s n a t z} : Build s n → a ∈ s → t ∈ s → a ≠ t →
      z ∉ s → (2*t = a+z ∨ 2*z = a+t) → Build (insert z s) (n+1)

theorem backbone (m : ℕ) :
    ∃ s, Build s (2*m+1) ∧ (∀ y ∈ s, y ≤ edge m) ∧
      (∀ i ≤ m, edge i ∈ s) ∧ (∀ i < m, edge i + 2 ∈ s) ∧
      (∀ y ∈ s, y = 1 ∨ y%2 = 0) := by
  induction m with
  | zero =>
    refine ⟨{2,0,1},.step (a:=0) (t:=1) .start (by simp) (by simp) (by decide)
      (by decide) (.inl rfl),?_,?_,?_,?_⟩
    · simp [edge]
    · simp [edge]
    · simp
    · simp
  | succ m ih =>
    obtain ⟨s,h,cap,edges,centers,ev⟩ := ih
    have prev : 4*m ∈ s := by
      cases m with
      | zero =>
        have zero_in {u n} (g : Build u n) : 0 ∈ u := by
          induction g with
          | start => simp
          | step _ _ _ _ _ _ ih => exact Finset.mem_insert_of_mem ih
        simpa using zero_in h
      | succ j =>
        convert centers j (by omega) using 1
        unfold edge; omega
    have a := edges m le_rfl
    have h' := Build.step (a:=4*m) (t:=edge m) (z:=edge m+2) h prev a
      (by unfold edge; omega) (fun hz => by have := cap _ hz; omega)
      (.inl (by unfold edge; omega))
    have h'' := Build.step (a:=edge m) (t:=edge m+2) (z:=edge (m+1)) h'
      (Finset.mem_insert_of_mem a) (by simp) (by omega)
      (by simp only [Finset.mem_insert]; unfold edge at *; grind)
      (.inl (by unfold edge; omega))
    refine ⟨_,by convert h'' using 1,?_,?_,?_,?_⟩
    · simp only [Finset.mem_insert, edge] at *
      grind
    · intro j hj
      simp only [Finset.mem_insert]
      by_cases eq : j = m+1
      · exact .inl (by rw [eq])
      · exact .inr (.inr (edges j (by omega)))
    · intro j hj
      simp only [Finset.mem_insert]
      by_cases eq : j = m
      · exact .inr (.inl (by rw [eq]))
      · exact .inr (.inr (centers j (by omega)))
    · simp only [Finset.mem_insert,edge] at *
      grind

theorem placed (x : Request m) (js : Finset (Fin m)) :
    ∃ s n, Build s n ∧ n ≤ 2*m+1+js.card ∧ (∀ y ∈ s, y ≤ edge m) ∧
      (∀ i ≤ m, edge i ∈ s) ∧ (∀ i < m, edge i+2 ∈ s) ∧
      ∀ j ∈ js, cut x j ∈ s := by
  induction js using Finset.induction_on with
  | empty =>
    obtain ⟨s,h,b,c,d,_⟩ := backbone m
    exact ⟨s,_,h,by simp,b,c,d,by simp⟩
  | @insert j js new ih =>
    obtain ⟨s,n,h,l,b,c,d,v⟩ := ih
    rw [Finset.card_insert_of_notMem new]
    by_cases old : cut x j ∈ s
    · exact ⟨s,n,h,by omega,b,c,d,by simp only [Finset.mem_insert]; grind⟩
    have y := d _ j.isLt
    have yes : x j = true := by
      by_contra! no
      apply old
      simpa [cut,no] using y
    have e : 2*cut x j = edge j.val+(edge j.val+2) := by simp [cut,yes]; omega
    refine ⟨_,_,Build.step h (c _ j.isLt.le) y (by omega) old (.inr e),by omega,?_,
      fun i hi => Finset.mem_insert_of_mem (c i hi),
      fun i hi => Finset.mem_insert_of_mem (d i hi),?_⟩
    · intro t ht
      rcases Finset.mem_insert.mp ht with rfl|ht
      · have := (inside x j).2
        unfold edge at *; omega
      · exact b t ht
    · simp only [Finset.mem_insert]; grind

def note (x : Request m) : ℕ := if x = blank then 2*finish m-2 else 2*finish m

def Complete (x : Request m) (s : Finset ℕ) : Prop :=
  finish m ∈ s ∧ (∀ i ≤ m, edge i ∈ s) ∧ ∀ i, cut x i ∈ s

/-- The two outputs use the very same construction up to one extra
reflection. A read per flag is included in both work counts. -/
theorem construct (hm : 0 < m) (x : Request m) :
    ∃ s n, Build s n ∧ Complete x s ∧ note x ∉ s ∧
      Build (insert (note x) s) (n+1) ∧ m+3*n ≤ 10*m+6 := by
  obtain ⟨s,n,h,l,b,c,_,v⟩ := placed x Finset.univ
  simp only [Finset.card_univ,Fintype.card_fin] at l
  have lt : edge m < finish m := by unfold edge finish; omega
  have e : edge 0 ∈ s := c _ (by omega)
  have add := Build.step (z:=finish m) h e (c m le_rfl)
    (by unfold edge; omega) (fun hz => by have := b _ hz; omega)
    (.inl (by unfold finish edge; omega))
  have top : finish m < note x := by unfold note finish; split <;> omega
  have free : note x ∉ insert (finish m) s := by
    simp only [Finset.mem_insert]; grind
  refine ⟨_,_,add,⟨by simp,fun i hi => Finset.mem_insert_of_mem (c i hi),
    fun i => Finset.mem_insert_of_mem (v i (Finset.mem_univ _))⟩,free,?_,by omega⟩
  by_cases no : x = blank
  · exact Build.step add (Finset.mem_insert_of_mem e) (Finset.mem_insert_self ..)
      (by unfold edge finish; omega) free (.inl (by simp [note,no,edge,finish]))
  · have base {u k} (g : Build u k) : 0 ∈ u := by
      induction g with
      | start => simp
      | step _ _ _ _ _ _ ih => exact Finset.mem_insert_of_mem ih
    exact Build.step add (base add) (Finset.mem_insert_self ..)
      (by unfold finish; omega) free (.inl (by simp [note,no]))

/-- A forced step is realized by the space paper's two actual questions. -/
theorem two_ties {I : Type} [Fintype I] {p : I → ℝ} (inj : Function.Injective p)
    {a t b : I} (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    (ofDrawing p inj).M (atom a) (atom t) (atom b) ↔ 2*p t = p a+p b := by
  rw [(converse p inj).midpoint_test at' ab tb, midpoint_eq_smul_add]
  simp [invOf_eq_inv]; constructor <;> intro h <;> linarith

/-! A controller never sees the geometry of an unspecified outcome.
Its states can encode any prior answers and instruction addresses. -/
inductive Role (m : ℕ)
  | origin | endpoint | boundary (j : Fin (m+1)) | middle (i : Fin m)
  | tag | helper (i : ℕ)
  deriving DecidableEq

structure Test (m : ℕ) where
  subject : Role m
  left : Role m
  right : Role m
  half : Bool
  distinct : subject ≠ left ∧ subject ≠ right ∧ left ≠ right

inductive Cmd (m : ℕ) (S : Type)
  | stop (answer : Bool)
  | read (q : Test m) (next : Ordering → S)
  | put (slot : ℕ) (ties : List (Test m × Ordering)) (next : S)

structure Reader (m : ℕ) where
  State : Type
  start : State
  code : State → Cmd m State

variable {V : Type} [MetricSpace V]
abbrev Work (V : Type) := ℕ → Option V
def empty : Work V := fun _ => none

def look (g : ℝ → V) (x : Request m) (tag : Option V) (w : Work V) :
    Role m → Option V
  | .origin => some (g 0)
  | .endpoint => some (g (finish m))
  | .boundary j => some (g (edge j.val))
  | .middle i => some (g (cut x i))
  | .tag => tag
  | .helper i => w i

def ask (p : Role m → Option V) (q : Test m) : Option Ordering := do
  let a ← p q.subject
  let b ← p q.left
  let c ← p q.right
  return compare (dist a b) (if q.half then dist a c / 2 else dist a c)

def fits (p : Role m → Option V) (ds : List (Test m × Ordering)) :=
  ∀ d ∈ ds, ask p d.1 = some d.2

def legal (p : Role m → Option V) (i : ℕ) (y : V) : Prop :=
  (∀ a, a ≠ .helper i → p a ≠ some y) ∧
  ∀ old, p (.helper i) = some old →
    ∃ a v, a ≠ .helper i ∧ p a = some v ∧ dist old v ≠ dist y v

def fee (old : Option V) (n : ℕ) : ℕ := if old.isSome then n else n+1

/-- All actual outcomes may occur. A creation pays one extra action.
A Change requires an imposed decision and must change some distance. -/
inductive Run (g : ℝ → V) (x : Request m) (tag : Option V) (P : Reader m) :
    P.State → Work V → Bool → ℕ → Prop
  | stop {s w a} : P.code s = .stop a → Run g x tag P s w a 0
  | read {s w q k r a n} : P.code s = .read q k →
      ask (look g x tag w) q = some r → Run g x tag P (k r) w a n →
      Run g x tag P s w a (n+1)
  | put {s w i ds k y a n} : P.code s = .put i ds k →
      0 < fee (w i) ds.length → legal (look g x tag w) i y →
      fits (look g x tag (Function.update w i (some y))) ds →
      Run g x tag P k (Function.update w i (some y)) a n →
      Run g x tag P s w a (n + fee (w i) ds.length)

def Correct (g : ℝ → V) (t : Request m → Option V) (P : Reader m) :=
  ∀ x, (∃ a n, Run g x (t x) P P.start empty a n) ∧
    ∀ a n, Run g x (t x) P P.start empty a n → (a = true ↔ Divides x)

def bare : Request m → Option V := fun _ => none
def marked (g : ℝ → V) (x : Request m) : Option V := some (g (note x))

def touch : Role m → Finset (Fin m)
  | .middle i => {i}
  | _ => ∅

section Replay
variable (tag : Option V)
omit [MetricSpace V] in
theorem same (g : ℝ → V) (w : Work V) (a : Role m) (j : Fin m) (out : j ∉ touch a) :
    look g (flip j) tag w a = look g blank tag w a := by
  cases a <;> simp [look,touch] at *
  simp [cut,flip,blank,Ne.symm out]

def uses (q : Test m) := touch q.subject ∪ touch q.left ∪ touch q.right

theorem small (a : Role m) : (touch a).card ≤ 1 := by cases a <;> simp [touch]

theorem three (q : Test m) : (uses q).card ≤ 3 := by
  unfold uses
  exact (Finset.card_union_le _ _).trans
    (Nat.add_le_add ((Finset.card_union_le _ _).trans
      (Nat.add_le_add (small q.subject) (small q.left))) (small q.right))

theorem unchanged (g : ℝ → V) (w : Work V) (q : Test m) (j : Fin m) (out : j ∉ uses q) :
    ask (look g (flip j) tag w) q = ask (look g blank tag w) q := by
  simp only [uses,Finset.mem_union,not_or] at out
  unfold ask
  rw [same tag g w _ j out.1.1, same tag g w _ j out.1.2, same tag g w _ j out.2]

theorem keep_fits (g : ℝ → V) (w : Work V) (ds : List (Test m × Ordering))
    (ok : fits (look g blank tag w) ds) :
    ∃ bad : Finset (Fin m), bad.card ≤ 3*ds.length ∧
      ∀ j ∉ bad, fits (look g (flip j) tag w) ds := by
  induction ds with
  | nil => exact ⟨∅,by simp,fun _ _ _ h => by simp at h⟩
  | cons d ds ih =>
    obtain ⟨bad,size,rest⟩ := ih (fun e he => ok e (List.mem_cons_of_mem _ he))
    refine ⟨uses d.1 ∪ bad, (Finset.card_union_le _ _).trans ?_,?_⟩
    · rw [List.length_cons]; have := three d.1; omega
    · intro j hj e he
      simp only [Finset.mem_union,not_or] at hj
      rcases List.mem_cons.mp he with rfl|h
      · rw [unchanged tag g w _ j hj.1]; exact ok _ (by simp)
      · exact rest j hj.2 e h

/-- The new position can block only one shifted middle. Preserve one
distance witness if the instruction is a Change. -/
theorem keep_legal {g : ℝ → V} (inj : Function.Injective g) (w : Work V)
    (i : ℕ) (y : V) (ok : legal (look g (blank (m:=m)) tag w) i y) :
    ∃ bad : Finset (Fin m), bad.card ≤ 2 ∧
      ∀ j ∉ bad, legal (look g (flip j) tag w) i y := by
  classical
  let hit := Finset.univ.filter (fun j : Fin m => g (↑(edge j.val+1) : ℝ) = y)
  have one : hit.card ≤ 1 := by
    apply Finset.card_le_one.mpr
    intro a ha b hb
    have h := inj ((Finset.mem_filter.mp ha).2.trans (Finset.mem_filter.mp hb).2.symm)
    have e : edge a.val + 1 = edge b.val + 1 := by exact_mod_cast h
    apply Fin.ext; unfold edge at e; omega
  have avoid (j : Fin m) (hj : j ∉ hit) :
      ∀ a, a ≠ Role.helper i → look g (flip j) tag w a ≠ some y := by
    intro a ne
    by_cases ha : j ∈ touch a
    · cases a <;> simp [touch] at ha
      subst j
      simpa [look,cut,flip,hit] using hj
    · rw [same tag g w _ j ha]; exact ok.1 a ne
  cases eq : w i with
  | none =>
    exact ⟨hit,one.trans (by decide),fun j hj => ⟨avoid j hj,by simp [look,eq]⟩⟩
  | some old =>
    obtain ⟨a,v,ne,at',changed⟩ := ok.2 old eq
    refine ⟨hit ∪ touch a,(Finset.card_union_le _ _).trans (Nat.add_le_add one (small a)),?_⟩
    intro j hj
    simp only [Finset.mem_union,not_or] at hj
    refine ⟨avoid j hj.1,?_⟩
    intro z hz
    have : old = z := Option.some.inj (eq.symm.trans hz)
    exact ⟨a,v,ne,(same tag g w _ j hj.2).trans at',this ▸ changed⟩

theorem replay {g : ℝ → V} (inj : Function.Injective g) {P : Reader m}
    {s w a n} (run : Run g blank tag P s w a n) :
    ∃ bad : Finset (Fin m), bad.card ≤ 5*n ∧
      ∀ j ∉ bad, Run g (flip j) tag P s w a n := by
  induction run with
  | stop cmd => exact ⟨∅,by simp,fun _ _ => .stop cmd⟩
  | @read s w q k r a n cmd ans _ ih =>
    obtain ⟨bad,size,rest⟩ := ih
    refine ⟨uses q ∪ bad,(Finset.card_union_le _ _).trans ?_,?_⟩
    · have := three q; omega
    · intro j hj
      simp only [Finset.mem_union,not_or] at hj
      exact .read cmd ((unchanged tag g w q j hj.1).trans ans) (rest j hj.2)
  | @put s w i ds k y a n cmd paid allowed decisions _ ih =>
    obtain ⟨bad,size,rest⟩ := ih
    obtain ⟨hit,cap,safe⟩ := keep_legal tag inj w i y allowed
    obtain ⟨seen,cost,ok⟩ := keep_fits tag g _ ds decisions
    refine ⟨hit ∪ (seen ∪ bad),(Finset.card_union_le _ _).trans ?_,?_⟩
    · have := Finset.card_union_le seen bad
      unfold fee at *; split_ifs at * <;> omega
    · intro j hj
      simp only [Finset.mem_union,not_or] at hj
      exact .put cmd paid (safe j hj.1) (ok j hj.2.1) (rest j hj.2.2)

theorem fixed_lower {g : ℝ → V} (inj : Function.Injective g) {P : Reader m}
    (ok : Correct g (fun _ => tag) P) {a n} (run : Run g blank tag P P.start empty a n) :
    m ≤ 5*n := by
  obtain ⟨bad,size,rest⟩ := replay tag inj run
  have all : Finset.univ ⊆ bad := by
    intro j _
    by_contra out
    have yes := (ok (flip j)).2 a n (rest j out) |>.mpr (yes_flip j)
    exact no_blank (((ok blank).2 a n run).mp yes)
  simpa using (Finset.card_le_card all).trans size

end Replay

theorem fresh_lower {g : ℝ → V} (inj : Function.Injective g) {P : Reader m}
    (ok : Correct g bare P) {a n} (run : Run g blank none P P.start empty a n) :
    m ≤ 5*n := fixed_lower none inj ok run

/-- A reader required to survive either substitution must in particular
be correct with the no marker on every input, even on the yes inputs. -/
theorem untrusted {g : ℝ → V} (inj : Function.Injective g) {P : Reader m}
    (ok : ∀ proposal : Request m, Correct g (fun _ => marked g proposal) P)
    {a n} (run : Run g blank (marked g (blank (m:=m))) P P.start empty a n) :
    m ≤ 5*n := fixed_lower _ inj (ok blank) run

/-- Even an arbitrary trusted preparation cannot vary the entry instruction. -/
theorem one_lower {g : ℝ → V} (hm : 0 < m) {t : Request m → Option V}
    {P : Reader m} (ok : Correct g t P) {x a n}
    (run : Run g x (t x) P P.start empty a n) : 1 ≤ n := by
  by_contra! lt
  have zero : n = 0 := by omega
  subst n
  cases run with
  | stop cmd =>
    let i : Fin m := ⟨0,hm⟩
    have yes := ((ok (flip i)).2 a 0 (.stop cmd)).mpr (yes_flip i)
    exact no_blank (((ok blank).2 a 0 (.stop cmd)).mp yes)

def testPair (i : Fin m) : Test m :=
  ⟨.middle i,.boundary i.castSucc,.boundary i.succ,false,
    by simp; exact Fin.ne_of_val_ne (by simp)⟩
def testNote (m : ℕ) : Test m :=
  ⟨.origin,.endpoint,.tag,true,by simp⟩

variable {g : ℝ → V}

theorem pair_answer (iso : Isometry g) (x : Request m) (i : Fin m) :
    ask (look g x none empty) (testPair i) =
      some (if x i then Ordering.lt else Ordering.eq) := by
  simp only [ask,testPair,look,Option.bind_some,Option.bind_eq_bind,
    pure,iso.dist_eq,Real.dist_eq,cut,edge,
    Fin.val_castSucc,Fin.val_succ]
  split <;> simp <;> norm_cast <;> norm_num <;> ring_nf <;> norm_num [compare_lt_iff_lt]

theorem note_answer (iso : Isometry g) (x : Request m) :
    ask (look g x (marked g x) empty) (testNote m) =
      some (if x = blank then Ordering.gt else Ordering.eq) := by
  simp [ask,testNote,look,marked,iso.dist_eq,Real.dist_eq,note,finish]
  split <;> ring_nf <;> rw [abs_of_neg (by linarith), abs_of_pos (by positivity)]
  · rw [compare_gt_iff_gt]; linarith
  · rw [compare_eq_iff_eq]; ring

def scan (m : ℕ) : Reader m where
  State := Option (List (Fin m))
  start := some (List.finRange m)
  code
    | none => .stop true
    | some [] => .stop false
    | some (i::is) => .read (testPair i) (fun r => if r = .eq then some is else none)

def inspect (m : ℕ) : Reader m where
  State := Option Bool
  start := none
  code
    | none => .read (testNote m) (fun r => some (decide (r = .eq)))
    | some a => .stop a

def ReadOnly (P : Reader m) : Prop :=
  ∀ s i ds k, P.code s ≠ .put i ds k

theorem deterministic {P : Reader m} (ro : ReadOnly P)
    {x tag s w a n} (h : Run g x tag P s w a n)
    {b l} (h' : Run g x tag P s w b l) : a = b ∧ n = l := by
  induction h generalizing b l with
  | stop cmd =>
    cases h' with
    | stop cmd' => exact ⟨(Cmd.stop.inj (cmd.symm.trans cmd')),rfl⟩
    | read cmd' => cases cmd.symm.trans cmd'
    | put cmd' => cases cmd.symm.trans cmd'
  | read cmd ans _ ih =>
    cases h' with
    | stop cmd' => cases cmd.symm.trans cmd'
    | read cmd' ans' next =>
      cases cmd.symm.trans cmd'
      cases ans.symm.trans ans'
      obtain ⟨e,f⟩ := ih next
      exact ⟨e,by omega⟩
    | put cmd' => cases cmd.symm.trans cmd'
  | put cmd => exact (ro _ _ _ _ cmd).elim

theorem scan_path (iso : Isometry g) (x : Request m) (js : List (Fin m)) :
    ∃ a n, Run g x none (scan m) (some js) empty a n ∧ n ≤ js.length ∧
      (a = true ↔ ∃ i ∈ js, x i = true) := by
  induction js with
  | nil => exact ⟨false,0,.stop rfl,by simp,by simp⟩
  | cons i js ih =>
    have ans := pair_answer iso x i
    cases h : x i with
    | true =>
      rw [ite_eq_left h] at ans
      exact ⟨true,1,.read rfl ans (.stop rfl),by simp,by simp [h]⟩
    | false =>
      rw [ite_eq_right (by simp [h])] at ans
      obtain ⟨a,n,run,bound,iff'⟩ := ih
      exact ⟨a,n+1,.read rfl ans run,by simpa using bound,by simp [h,iff']⟩

def Solves (g : ℝ → V) (t : Request m → Option V) (P : Reader m) (b : ℕ) :=
  Correct g t P ∧ ∀ x a n, Run g x (t x) P P.start empty a n → n ≤ b

theorem solves_of_path {P : Reader m} {t : Request m → Option V} {b : ℕ}
    (ro : ReadOnly P) (path : ∀ x, ∃ a n, Run g x (t x) P P.start empty a n ∧
      n ≤ b ∧ (a = true ↔ Divides x)) : Solves g t P b := by
  constructor
  · intro x
    obtain ⟨a,n,h,_,iff'⟩ := path x
    refine ⟨⟨a,n,h⟩,?_⟩
    intro z c k
    rw [← (deterministic ro h k).1,iff']
  · intro x z c k
    obtain ⟨a,n,h,le,_⟩ := path x
    exact (deterministic ro k h).2.le.trans le

theorem scan_solves (iso : Isometry g) (m : ℕ) : Solves g bare (scan m) m := by
  apply solves_of_path
  · rintro (_|(_|⟨i,is⟩)) _ _ _ <;> simp [scan]
  · intro x
    obtain ⟨a,n,h,le,ok⟩ := scan_path iso x (List.finRange m)
    exact ⟨a,n,h,by simpa using le,by simpa [partition] using ok⟩

theorem inspect_solves (iso : Isometry g) (m : ℕ) : Solves g (marked g) (inspect m) 1 := by
  apply solves_of_path
  · rintro (_|_) _ _ _ <;> simp [inspect]
  · intro x
    have ans := note_answer iso x
    by_cases eq : x = blank
    · rw [ite_eq_left eq] at ans
      exact ⟨false,1,.read rfl ans (.stop rfl),le_rfl,by simp [eq,no_blank]⟩
    · rw [ite_eq_right eq] at ans
      refine ⟨true,1,.read rfl ans (.stop rfl),le_rfl,?_⟩
      simp only [partition,true_iff]
      by_contra! none
      exact eq (funext fun i => by simpa [blank] using none i)

/-- All the readers start with the same input and fresh workspaces.
The policies can be different. Work is added even for parallel readers. -/
def Batch {k : ℕ} (g : ℝ → V) (t : Request m → Option V)
    (ps : Fin k → Reader m) (x : Request m) (cost : ℕ) :=
  ∃ ns : Fin k → ℕ, cost = ∑ i, ns i ∧
    ∀ i, ∃ a, Run g x (t x) (ps i) (ps i).start empty a (ns i)

variable {k : ℕ}

theorem batch_exists {t : Request m → Option V} {ps : Fin k → Reader m}
    (ok : ∀ i, Correct g t (ps i)) (x : Request m) :
    ∃ w, Batch g t ps x w := by
  choose a ns h using fun i => (ok i x).1
  exact ⟨_,ns,rfl,fun i => ⟨a i,h i⟩⟩

theorem batch_upper {t : Request m → Option V} {P : Reader m}
    {b n : ℕ} {x : Request m} (h : Solves g t P b)
    (run : Batch g t (fun _ : Fin k => P) x n) : n ≤ k*b := by
  obtain ⟨ns,rfl,f⟩ := run
  have h' (i : Fin k) : ns i ≤ b := by
    obtain ⟨a,r⟩ := f i
    exact h.2 x _ _ r
  simpa using Finset.sum_le_sum (s := Finset.univ) (fun i _ => h' i)

/-- Construction has to supply the boundary individuals even if it uses
an entirely different method. They all lie beyond the request flags. -/
def Supplied (made : Finset ℕ) (m : ℕ) : Prop := ∀ i ≤ m, edge i ∈ made

theorem supply_lower {made : Finset ℕ} (enough : Supplied made m) :
    m+1 ≤ made.card := by
  have sub : (Finset.range (m+1)).image edge ⊆ made := by
    intro y hy
    obtain ⟨i,hi,rfl⟩ := Finset.mem_image.mp hy
    exact enough i (Nat.le_of_lt_succ (Finset.mem_range.mp hi))
  have inj : Function.Injective edge := by
    intro a b e; unfold edge at e; omega
  simpa [Finset.card_image_of_injective _ inj] using Finset.card_le_card sub

theorem independent {ps : Fin k → Reader m} {w prep : ℕ} (inj : Function.Injective g)
    (ok : ∀ i, Correct g bare (ps i)) (run : Batch g bare ps blank w)
    {made : Finset ℕ} (enough : Supplied made m) (paid : made.card ≤ prep) :
    5*(m+1) + k*m ≤ 5*(prep+w) := by
  obtain ⟨ns,rfl,paths⟩ := run
  have h (i : Fin k) : m ≤ 5*ns i := by
    obtain ⟨a,r⟩ := paths i
    exact fresh_lower inj (ok i) r
  have h' := Finset.sum_le_sum (s := Finset.univ) (fun i _ => h i)
  rw [← Finset.mul_sum] at h'
  simp only [Finset.sum_const,Finset.card_univ,Fintype.card_fin,smul_eq_mul] at h'
  have := supply_lower enough
  omega

theorem prepared {ps : Fin k → Reader m} {w prep : ℕ} (hm : 0 < m)
    {t : Request m → Option V} (ok : ∀ i, Correct g t (ps i))
    (run : Batch g t ps blank w)
    {made : Finset ℕ} (enough : Supplied made m) (paid : made.card ≤ prep) :
    m+1 + k ≤ prep+w := by
  obtain ⟨ns,rfl,paths⟩ := run
  have h (i : Fin k) : 1 ≤ ns i := by
    obtain ⟨a,r⟩ := paths i
    exact one_lower hm (ok i) r
  have h' := Finset.sum_le_sum (s := Finset.univ) (fun i _ => h i)
  simp only [Finset.sum_const,Finset.card_univ,Fintype.card_fin,smul_eq_mul,mul_one] at h'
  have := supply_lower enough
  omega

theorem attain (iso : Isometry g) (hm : 0 < m) (k : ℕ) (x : Request m) :
    ∃ s n, Build s n ∧ Complete x s ∧ Build (insert (note x) s) (n+1) ∧
    (∃ w, Batch g bare (fun _ : Fin k => scan m) x w ∧ m + 3*n + w ≤ 10*m+6+k*m) ∧
    (∃ w, Batch g (marked g) (fun _ : Fin k => inspect m) x w ∧
      m + 3*(n+1) + w ≤ 10*m+9+k) := by
  obtain ⟨s,n,h,c,_,a,b⟩ := construct hm x
  have sc := scan_solves iso m
  have ins := inspect_solves iso m
  obtain ⟨w,r⟩ := batch_exists (fun _ : Fin k => sc.1) x
  obtain ⟨v,u⟩ := batch_exists (fun _ : Fin k => ins.1) x
  have := batch_upper sc r
  have := batch_upper ins u
  exact ⟨s,n,h,c,a,⟨w,r,by omega⟩,⟨v,u,by omega⟩⟩

def flagsRead (p : Fin m → ℝ) : Request m := fun i => decide (dist (p i) 1 < dist (p i) 0)

def positions (p : Fin m → ℝ) (s : Finset ℕ) :=
  s.image (fun a : ℕ => (a : ℝ)) ∪ Finset.univ.image p

/-- The equality used by the builder is a pair of legal Similarity ties
on a full system, including all protected flags. -/
def Tied (s : Finset ℝ) (a t b : ℕ) : Prop :=
  ∃ i j k : ↥s, i.val = a ∧ j.val = t ∧ k.val = b ∧
    (ofDrawing (fun u : ↥s => u.val) Subtype.val_injective).M (atom i) (atom j) (atom k)

theorem tied {s : Finset ℝ} {a t b : ℕ} (ha : (a:ℝ) ∈ s) (ht : (t:ℝ) ∈ s)
    (hb : (b:ℝ) ∈ s) (ab : a ≠ b) (eq : 2*t = a+b) : Tied s a t b := by
  let i : ↥s := ⟨a,ha⟩
  let j : ↥s := ⟨t,ht⟩
  let k : ↥s := ⟨b,hb⟩
  refine ⟨i,j,k,rfl,rfl,rfl,?_⟩
  have neq {u v : ℕ} {hu : (u:ℝ) ∈ s} {hv : (v:ℝ) ∈ s} (diff : u ≠ v) :
      (⟨u,hu⟩ : ↥s) ≠ ⟨v,hv⟩ := by
    intro h
    have e : (u:ℝ) = v := congrArg Subtype.val h
    exact diff (by exact_mod_cast e)
  rw [two_ties Subtype.val_injective (neq (by omega)) (neq ab) (neq (by omega))]
  change 2*(t:ℝ) = a+b
  exact_mod_cast eq

inductive Realized (p : Fin m → ℝ) : Finset ℕ → ℕ → Prop
  | start : Realized p {0,1} 0
  | step {s n a t} {z : ℕ} : Realized p s n → a ∈ s → t ∈ s → a ≠ t →
      (z:ℝ) ∉ positions p s →
      (Tied (positions p (insert z s)) a t z ∨ Tied (positions p (insert z s)) a z t) →
      Realized p (insert z s) (n+1)

theorem realize {x : Request m} {p : Fin m → ℝ} (hp : Flags x p)
    {s n} (h : Build s n) : Realized p s n := by
  induction h with
  | start => exact .start
  | @step s n a t z _ ha ht ne new eq ih =>
    have has (u : ℕ) (hu : u ∈ insert z s) : (u:ℝ) ∈ positions p (insert z s) :=
      Finset.mem_union_left _ (Finset.mem_image_of_mem _ hu)
    refine .step ih ha ht ne ?_ ?_
    · simp only [positions,Finset.mem_union,Finset.mem_image]
      rintro (⟨u,hu,e⟩|⟨i,_,e⟩)
      · have : u = z := by exact_mod_cast e
        exact new (this ▸ hu)
      · have l : 0 < z := by exact_mod_cast e ▸ (hp.2 i).1
        have r : z < 1 := by exact_mod_cast e ▸ (hp.2 i).2.1
        omega
    · have l := has a (Finset.mem_insert_of_mem ha)
      have r := has t (Finset.mem_insert_of_mem ht)
      have j := has z (by simp)
      exact eq.imp (tied l r j (by rintro rfl; contradiction)) (tied l j r ne)

theorem built_supply {s n} (h : Build s n) {x : Request m} (ok : Complete x s) :
    ∃ made, Supplied made m ∧ made.card ≤ n := by
  have cap : (s.erase 0 |>.erase 1).card ≤ n := by
    clear ok
    induction h with
    | start => simp
    | @step s n a t z _ _ _ _ _ _ ih =>
      have sub : ((insert z s).erase 0 |>.erase 1) ⊆ insert z (s.erase 0 |>.erase 1) := by
        intro j
        simp only [Finset.mem_erase,Finset.mem_insert]
        tauto
      exact (Finset.card_le_card sub).trans
        ((Finset.card_insert_le ..).trans (Nat.add_le_add_right ih 1))
  refine ⟨_,?_,cap⟩
  intro i hi
  simp only [Finset.mem_erase]
  exact ⟨by unfold edge; omega, by unfold edge; omega, ok.2.1 i hi⟩

/-- Budgets for the explicit family of builders. Read each flag, use the
fixed construction at that leaf, and run k independent controllers. -/
def Feasible (g : ℝ → V) (m k : ℕ) (keep : Bool) (bound : ℕ) : Prop :=
  let t : Request m → Option V := if keep then marked g else bare
  ∃ ps : Fin k → Reader m, (∀ i, Correct g t (ps i)) ∧
    ∀ x, ∃ s n, Build s n ∧ Complete x s ∧ (keep = true → note x ∈ s) ∧
      (∀ p, Flags x p → flagsRead p = x ∧ Realized p s n) ∧
      ∀ w, Batch g t ps x w → m+3*n+w ≤ bound

theorem bounds (iso : Isometry g) (hm : 0 < m) (k : ℕ) :
    (∃ u, IsLeast {w | Feasible g m k false w} u ∧
      5*(m+1)+k*m ≤ 5*u ∧ u ≤ 10*m+6+k*m) ∧
    (∃ v, IsLeast {w | Feasible g m k true w} v ∧
      m+1+k ≤ v ∧ v ≤ 10*m+9+k) := by
  classical
  have least (b : Bool) (w : ℕ) (h : Feasible g m k b w) :
      ∃ u, IsLeast {z | Feasible g m k b z} u ∧ u ≤ w := by
    have e : ∃ z, Feasible g m k b z := ⟨w,h⟩
    exact ⟨Nat.find e,⟨Nat.find_spec e,fun _ he => Nat.find_min' e he⟩,Nat.find_min' e h⟩
  have flagOK {s n} (h : Build s n) (x : Request m) (p : Fin m → ℝ) (hp : Flags x p) :
      flagsRead p = x ∧ Realized p s n := ⟨funext (read_flags hp),realize hp h⟩
  constructor
  · have sc := scan_solves iso m
    have ok : Feasible g m k false (10*m+6+k*m) := by
      refine ⟨fun _ => scan m,fun _ => sc.1,?_⟩
      intro x
      obtain ⟨s,n,h,c,_,_,b⟩ := construct hm x
      refine ⟨s,n,h,c,by simp,flagOK h x,?_⟩
      intro w r
      have := batch_upper (k:=k) sc r
      omega
    obtain ⟨u,lu,le⟩ := least _ _ ok
    refine ⟨u,lu,?_,le⟩
    obtain ⟨ps,all,build⟩ := lu.1
    obtain ⟨s,n,h,c,_,_,cap⟩ := build blank
    obtain ⟨made,supp,cost⟩ := built_supply h c
    obtain ⟨w,run⟩ := batch_exists all blank
    have := independent iso.injective all run supp cost
    specialize cap w run
    omega
  · have ins := inspect_solves iso m
    have ok : Feasible g m k true (10*m+9+k) := by
      refine ⟨fun _ => inspect m,fun _ => ins.1,?_⟩
      intro x
      obtain ⟨s,n,h,c,_,a,b⟩ := construct hm x
      have full : Complete x (insert (note x) s) :=
        ⟨Finset.mem_insert_of_mem c.1,fun i hi => Finset.mem_insert_of_mem (c.2.1 i hi),
          fun i => Finset.mem_insert_of_mem (c.2.2 i)⟩
      refine ⟨_,_,a,full,by simp,flagOK a x,?_⟩
      intro w r
      have := batch_upper (k:=k) ins r
      omega
    obtain ⟨v,lv,le⟩ := least _ _ ok
    refine ⟨v,lv,?_,le⟩
    obtain ⟨ps,all,build⟩ := lv.1
    obtain ⟨s,n,h,c,_,_,cap⟩ := build blank
    obtain ⟨made,supp,cost⟩ := built_supply h c
    obtain ⟨w,run⟩ := batch_exists all blank
    have := prepared hm all run supp cost
    specialize cap w run
    omega

/-- Both minima exist on a concrete line. Their intervals are disjoint. -/
theorem hundred :
    ∃ u v, IsLeast {w | Feasible (id : ℝ → ℝ) 100 100 false w} u ∧
      IsLeast {w | Feasible (id : ℝ → ℝ) 100 100 true w} v ∧
      2101 ≤ u ∧ v ≤ 1109 ∧ v < u := by
  obtain ⟨⟨u,lu,lo,_⟩,⟨v,lv,_,hi⟩⟩ := bounds (g := (id : ℝ → ℝ))
    (m:=100) (by exact isometry_id) (by decide) 100
  exact ⟨u,v,lu,lv,by omega,by omega,by omega⟩

end ReasonPartition.Handoff
