import ReasonProblem.Approximation.Repair

/-! One fixed higher-type program corrects any proposed rule. Its
uses below are closed instructions taking only a numeral. -/
namespace ReasonProblem.Measure.Repair
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {s : Kind} {a b : Value s → Band} {j : Value s → Count}

def goodProgram (x : Sends s a) (i : Makes s j) :
    Asks s (fun u => Measure.inspect (a u) (a u) (j u)) :=
  and (test (low x) (high x)) (test (high x) (plus (low x) (eps i)))

def meetsProgram (x : Sends s a) (y : Sends s b) :
    Asks s (fun u => meets (a u) (b u)) :=
  and (test (low x) (high y)) (test (low y) (high x))

def initialProgram (x : Sends s a) : Sends s (fun u => initial (a u)) :=
  let z := literal s Ratio.none
  choose (goodProgram x (value _ zero)) x (both z z)

def pickProgram (x : Sends s a) (y : Sends s b) (i : Makes s j) :
    Sends s (fun u => pick (a u) (b u) (j u)) :=
  choose (and (goodProgram y i) (meetsProgram x y)) y (both (low x) (low x))

def cutProgram (x : Sends s a) (y : Sends s b) :
    Sends s (fun u => cut (a u) (b u)) :=
  both (larger (low x) (low y)) (smaller (high x) (high y))

abbrev Reader := Kind.give .num Report
abbrev Input := Kind.both Reader .num
def ask (x : Value Reader) (i : Count) := band (x i)
def call {f : Value s → Value Reader} (p : Gives s Reader f) (i : Makes s j) :
    Sends s (fun u => ask (f u) (j u)) := by
  refine ⟨.fill p.code i.code,?_⟩
  intro u
  change eval p.code u (eval i.code u) = f u (j u)
  rw [p.ok,i.ok]

def roomProgram {j : Value Input → Count} (i : Makes Input j) :
    Sends Input (fun x => room (ask x.1) (j x)) :=
  let p := previous Reader .num
  let n := more (index Input Report)
  let nextReply := call (p.after (env Input Report)) n
  let old : Sends (Loop Input Report) (fun x => band x.2.2) := result _ _
  repeatFor (s := Input) (t := Report) (step := fun x => advance (ask x.1)) i
    (initialProgram (call p (value _ zero)))
    (cutProgram old (pickProgram old nextReply n))

def transform : Sends Input (fun x => answer (ask x.1) x.2) :=
  let p := previous Reader .num
  let i := last Reader .num
  choose (atStart i) (initialProgram (call p (value _ zero)))
    (pickProgram (roomProgram (previousNumber i)) (call p i) i)

abbrev Corrector := Sends Input (fun x => answer (ask x.1) x.2)

def useWith (t : Corrector) (p : Raw) : Sends .num (answer (decode p)) :=
  ⟨.thenDo (.pair (.keep (.thenDo .right p)) .use) t.code,fun i => t.ok (eval p,i)⟩

def program := useWith transform

def correct (p : Raw) : Name := ⟨answer (decode p),program p,valid _⟩

theorem delivered (p : Raw) (i : Count) :
    (correct p).output i = answer (decode p) i := (correct p).delivered i

theorem preserves {p : Raw} (h : Valid (decode p)) (i : Count) :
    (correct p).output i = decode p i :=
  (delivered p i).trans (unchanged h i)

theorem agrees (x : Name) (i : Count) :
    (correct x.program.code).output i = x.reply i := by
  have e (j : Count) : decode x.program.code j = x.reply j := congrArg band (x.program.ok j)
  have h : Valid (decode x.program.code) := by
    apply (valid_iff _).mpr
    intro j k
    rw [e,e]
    exact (valid_iff _).mp x.valid j k
  exact (preserves h i).trans (e i)

end ReasonProblem.Measure.Repair
