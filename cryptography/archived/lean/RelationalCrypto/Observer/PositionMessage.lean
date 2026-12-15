import RelationalCrypto.Observer.PositionRecord

/-! A position description as a finite ordered presentation of two distinguishable
public creations. The recipient recognizes their roles with Axiom 3. -/
open RelationalSpace

namespace RelationalCrypto.Communication

inductive Token | mark | separator deriving DecidableEq

namespace PositionMessage

def present {P : Type} (mark separator : P) (ts : List Token) : List P :=
  ts.map fun | .mark => mark | .separator => separator

def observe {P : Type} [DecidableEq P] (mark separator : P) (ps : List P) : Option (List Token) :=
  ps.mapM fun p => if p = mark then some .mark else if p = separator then some .separator else none

private def block (ms : List Unit) : List Token := ms.map (fun _ => .mark) ++ [.separator]

private def readBlock : List Token → Option (List Unit × List Token)
  | [] => none
  | .separator :: ts => some ([],ts)
  | .mark :: ts => do
    let (ms,rest) ← readBlock ts
    return (() :: ms,rest)

private abbrev Writer (D : Type) := D → List Token
private abbrev Reader (D : Type) := List Token → Option (D × List Token)

private def pairWrite (write : Writer D) (p : D × D) := write p.1 ++ write p.2

private def pairRead (read : Reader D) : Reader (D × D) := fun ts => do
  let (a,ts) ← read ts
  let (b,ts) ← read ts
  return ((a,b),ts)

private def writeMarks (r : RatioPlane.Record Unit) : List Token :=
  block r.positive ++ block r.negative ++ block r.remainingDenominator

private def parseMarks : Reader (RatioPlane.Record Unit) := fun ts => do
  let (pos,ts) ← readBlock ts
  let (neg,ts) ← readBlock ts
  let (den,ts) ← readBlock ts
  return (⟨pos,neg,(),den⟩,ts)

private def levels : Description D → List Unit
  | .point _ => []
  | .radical _ rest => () :: levels rest

private def body (write : Writer D) : Description D → List Token
  | .point p => pairWrite write p
  | .radical r rest => write r ++ body (pairWrite write) rest

private def readBody : List Unit → {D : Type} → Reader D → List Token → Option (Description D × List Token)
  | [], _, read, ts => (pairRead read ts).map fun (p,rest) => (.point p, rest)
  | _ :: more, _, read, ts =>
    match read ts with
    | none => none
    | some (r,tail) => (readBody more (pairRead read) tail).map fun (d,rest) => (.radical r d,rest)

def encode (d : Description (RatioPlane.Record Unit)) := block (levels d) ++ body writeMarks d

def decode (ts : List Token) : Option (Description (RatioPlane.Record Unit)) :=
  match readBlock ts with
  | none => none
  | some (roots,tail) =>
    match readBody roots parseMarks tail with
    | some (d,[]) => some d
    | _ => none

/-- Compare a proposed description with a created point in the sender's own
frame. The candidate may use a different sequence of radical extensions. -/
def recognizes {D : Type} : Description D → {C : Type} → QuadraticTower.Arithmetic C →
    (D → C) → Intersections.Pair C → Bool
  | .point p, _, A, read, x => Intersections.same A (read p.1,read p.2) x
  | .radical r rest, _, A, read, x =>
    let q := read r
    A.pos q && recognizes rest (QuadraticTower.adjoin A q) (fun z => (read z.1,read z.2)) (Intersections.lift A x)

def accepts {C : Type} (A : QuadraticTower.Arithmetic C) (x : Intersections.Pair C) (ts : List Token) : Bool :=
  match decode ts with
  | none => false
  | some d => recognizes d A (readMarks A) x

def nextWords (ws : List (List Token)) :=
  ws.flatMap fun w => [Token.mark :: w, Token.separator :: w]

/-- Search complete layers in public order and stop at the first match. A
known description supplies enough search depth, irrespective of its contents. -/
def firstThrough (accept : List Token → Bool) (ws : List (List Token)) :
    List Token → Option (List Token)
  | [] => ws.find? accept
  | _ :: more => (ws.find? accept).orElse fun _ => firstThrough accept (nextWords ws) more

def publicWord {C : Type} (A : QuadraticTower.Arithmetic C) (x : Intersections.Pair C)
    (known : Description (RatioPlane.Record Unit)) :=
  firstThrough (accepts A x) [[]] (encode known)

/-- Try each finite layer in turn. A sender needs only its record for the
point and the public frame convention to perform this search. -/
def search (accept : List Token → Bool) (layer : List (List Token)) : Option (List Token) :=
  match layer.find? accept with
  | some w => some w
  | none => search accept (nextWords layer)
partial_fixpoint

def sendPosition {C : Type} (A : QuadraticTower.Arithmetic C) (x : Intersections.Pair C) :=
  search (accepts A x) [[]]

/-- Decode the roles of the presented creations and reproduce the point within
the recipient's catalog. The public seed fixes both frame directions. -/
def receive {M C : Type} (A : QuadraticTower.Arithmetic C) (s : Catalog M (Intersections.Pair C))
    (mark separator : s.Point) (ps : List s.Point) : Option (Copy s) :=
  match observe mark separator ps with
  | none => none
  | some ts =>
    match decode ts with
    | none => none
    | some d => replay d A s (readMarks A)

theorem observe_present {P : Type} [DecidableEq P] (a b : P) (hne : a ≠ b) (ts : List Token) :
    observe a b (present a b ts) = some ts := by
  induction ts with
  | nil => rfl
  | cons t ts ih =>
    cases t <;> simp [observe,present,List.mapM_cons,hne.symm] at ih ⊢ <;> simp [ih]

private theorem read_block (ms : List Unit) (tail : List Token) :
    readBlock (block ms ++ tail) = some (ms,tail) := by
  induction ms with
  | nil => rfl
  | cons m ms ih =>
    cases m
    change (do let (rest,ts) ← readBlock (block ms ++ tail); pure (() :: rest,ts)) = _
    rw [ih]; rfl

private def RoundTrip (write : Writer D) (read : Reader D) :=
  ∀ x tail, read (write x ++ tail) = some (x,tail)

private theorem pairs_roundTrip {write : Writer D} {read : Reader D} (h : RoundTrip write read) :
    RoundTrip (pairWrite write) (pairRead read) := by
  rintro ⟨a,b⟩ tail
  simp [pairWrite,pairRead,List.append_assoc,h a _,h b tail]

private theorem marks_roundTrip : RoundTrip writeMarks parseMarks := by
  intro r tail
  simp [writeMarks,parseMarks,List.append_assoc,read_block]

private theorem body_roundTrip (d : Description D) (write : Writer D) (read : Reader D)
    (h : RoundTrip write read) (tail : List Token) :
    readBody (levels d) read (body write d ++ tail) = some (d,tail) := by
  induction d with
  | point p => simp [body,levels,readBody,pairs_roundTrip h p tail]
  | radical r rest ih => simp [body,levels,readBody,List.append_assoc,h r _,ih _ _ (pairs_roundTrip h)]

theorem decode_encode (d : Description (RatioPlane.Record Unit)) : decode (encode d) = some d := by
  simp only [encode,decode,read_block]
  have eq := body_roundTrip d _ _ marks_roundTrip []
  simp at eq
  simp [eq]

end PositionMessage
end RelationalCrypto.Communication
