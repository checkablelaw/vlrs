import VLRS.Day

/-!
# Citations, references, resolutions and caveats

The shapes of core sections 5, 6 and 7 (VLRS 0.1.0-beta.2), and the fault row of 10.2
those shapes fill. Section numbers in comments are the core's.
-/

namespace VLRS

/-- Bytes from the start of a document, the end one past the last byte (3). -/
structure Span where
  start : Nat
  stop : Nat
  deriving DecidableEq, Repr

/-- A unit by its kind and its number as the register prints it (5.1, item 4). -/
structure LawUnit where
  kind : String
  number : String
  paragraph : Option String := none
  deriving DecidableEq, Repr

/-- Kind and number, as `checker/check.py` writes a unit in a flat column. The paragraph is
left out there too. -/
def LawUnit.render (u : LawUnit) : String := s!"{u.kind} {u.number}"

/-- The fields of a citation (5.1) that a fault row carries. `fingerprint` should be
`sha256:` and 64 lowercase hex characters; nothing here checks it, or the span. -/
structure Citation where
  register : String
  jurisdiction : String
  regulation : String
  rendition : String
  unit : LawUnit
  fingerprint : String
  span : Span
  deriving DecidableEq, Repr

/-- A period of days, both ends included; an open end is `none`. -/
structure Window where
  start : Day
  stop : Option Day := none
  deriving DecidableEq, Repr

/-- The closed list of caveats (7.2), each with the fields the list names. -/
inductive Caveat where
  | withdrawnPassedOver (renditions : List String)
  | severalRenditions (chosen : String) (passedOver : List String)
  | noShownWindow (rendition : String)
  | windowsAsStatedNow (manifestReadOn : Day)
  | retroactive (inForceFrom shownFrom : Day)
  | retroactiveCommencement (inForceFrom issuedOn : Day)
  | knowledgeRevised (shownUntil : Day)
  | publisherHashAbsent
  | publisherHashDiffers (algorithm : String)
  | publisherHashRewritten (algorithm : String)
  | notAuthentic (authenticIn : List String)
  | spanOfEnclosingUnit (unit : String)
  | notCommenced (units : List String)
  | foundInWords (finder : String)
  | sourceDateFromRendition
  | sourceBeforeCoverage (coverageFrom : Day)
  | endedOnCoverageStart (coverageFrom : Day)
  | renditionsUnread (renditions : List String)
  | actInferred (acts : List String)
  | printedInFutureText (start : Day) (url : String)
  | truncated (window : Window)
  deriving DecidableEq, Repr

/-- What a caveat is, without its fields. One arm per caveat, so that comparing kinds needs
no axiom. -/
inductive CaveatKind where
  | withdrawnPassedOver | severalRenditions | noShownWindow | windowsAsStatedNow | retroactive
  | retroactiveCommencement | knowledgeRevised | publisherHashAbsent | publisherHashDiffers
  | publisherHashRewritten | notAuthentic | spanOfEnclosingUnit | notCommenced | foundInWords
  | sourceDateFromRendition | sourceBeforeCoverage | endedOnCoverageStart | renditionsUnread
  | actInferred | printedInFutureText | truncated
  deriving DecidableEq, Repr

def Caveat.kind : Caveat → CaveatKind
  | .withdrawnPassedOver _ => .withdrawnPassedOver
  | .severalRenditions _ _ => .severalRenditions
  | .noShownWindow _ => .noShownWindow
  | .windowsAsStatedNow _ => .windowsAsStatedNow
  | .retroactive _ _ => .retroactive
  | .retroactiveCommencement _ _ => .retroactiveCommencement
  | .knowledgeRevised _ => .knowledgeRevised
  | .publisherHashAbsent => .publisherHashAbsent
  | .publisherHashDiffers _ => .publisherHashDiffers
  | .publisherHashRewritten _ => .publisherHashRewritten
  | .notAuthentic _ => .notAuthentic
  | .spanOfEnclosingUnit _ => .spanOfEnclosingUnit
  | .notCommenced _ => .notCommenced
  | .foundInWords _ => .foundInWords
  | .sourceDateFromRendition => .sourceDateFromRendition
  | .sourceBeforeCoverage _ => .sourceBeforeCoverage
  | .endedOnCoverageStart _ => .endedOnCoverageStart
  | .renditionsUnread _ => .renditionsUnread
  | .actInferred _ => .actInferred
  | .printedInFutureText _ _ => .printedInFutureText
  | .truncated _ => .truncated

/-- The `in_force_from` and `issued_on` of a `retroactive_commencement`. -/
def Caveat.commencement : Caveat → Option (Day × Day)
  | .retroactiveCommencement f i => some (f, i)
  | .withdrawnPassedOver _ | .severalRenditions _ _ | .noShownWindow _ | .windowsAsStatedNow _
  | .retroactive _ _ | .knowledgeRevised _ | .publisherHashAbsent | .publisherHashDiffers _
  | .publisherHashRewritten _ | .notAuthentic _ | .spanOfEnclosingUnit _ | .notCommenced _
  | .foundInWords _ | .sourceDateFromRendition | .sourceBeforeCoverage _
  | .endedOnCoverageStart _ | .renditionsUnread _ | .actInferred _ | .printedInFutureText _ _
  | .truncated _ => none

/-- The five cases of a resolution at another date (6.5, item 4). -/
inductive Case where
  | endedAfterSource
  | endedOnSourceDate
  | endedBeforeSource
  | printedAfterSource
  | endedBeforeCoverage
  deriving DecidableEq, Repr

/-- Why a resolution is undetermined, in the order of 6.5, item 2. -/
inductive Because where
  | targetRegulationUnknown
  | targetNotInRegister
  | targetRegulationUnread
  | unitAmbiguous
  | sourceOutsideUnits
  | sourceDateUnknown
  | renditionsUnread
  | sourceBeforeCoverage
  | dateBeforeCoverage
  deriving DecidableEq, Repr

/-- The four results (6.5). -/
inductive Result where
  | resolved (target : Citation)
  | undetermined (because : Because)
  | dangling
  | atOtherDate (case : Case)
  deriving DecidableEq, Repr

/-- Who states the reference (6.2). -/
inductive Asserted where
  | register
  | program
  | reader
  deriving DecidableEq, Repr

/-- How a result is known (8.1). VLRS never yields `proved`. -/
inductive Basis where
  | mechanical
  | reading
  deriving DecidableEq, Repr

inductive ReaderKind where
  | person
  | model
  deriving DecidableEq, Repr

/-- Who read: a person or an AI model, optionally named, optionally with the day (6.2). -/
structure ReadBy where
  kind : ReaderKind
  name : Option String := none
  on : Option Day := none
  deriving DecidableEq, Repr

/-- A resolution at a moment (6.3, 6.5). -/
structure Resolution where
  result : Result
  /-- S, the source date. -/
  sourceInForceFrom : Option Day := none
  /-- W, the words' day. -/
  wordsInSourceFrom : Option Day := none
  /-- The case on W: one of the first three. -/
  caseAtWords : Option Case := none
  /-- The first day of the earliest held rendition of the source regulation. -/
  sourceCoverageFrom : Option Day := none
  /-- The days the register states the source and the target regulation were issued. -/
  sourceRegulationDated : Option Day := none
  targetRegulationDated : Option Day := none
  /-- The in-force day the register states for the target's text in the earliest held
  rendition that prints it. -/
  targetTextInForceFrom : Option Day := none
  /-- C, the start of coverage of the target regulation. -/
  coverageFrom : Option Day := none
  /-- The window the reference held. -/
  held : Option Window := none
  targetLastRendition : Option String := none
  targetMarkerRendition : Option String := none
  targetEndedOn : Option Day := none
  deriving DecidableEq, Repr

/-- A reference at a moment: D is `asOf`, K is `asKnownOn` (4.1, 6.1). -/
structure Reference where
  asOf : Day
  asKnownOn : Day
  source : Citation
  referenceSpan : Option Span := none
  targetRegulation : String
  targetUnit : Option LawUnit := none
  asserted : Asserted
  basis : Basis := .mechanical
  readBy : Option ReadBy := none
  resolution : Resolution
  /-- The caveats of the resolution and of the source (7.1). -/
  caveats : List Caveat := []
  deriving DecidableEq, Repr

/-- A result that is a fault (10.4): dangling, or resolved at another date with its case. -/
inductive Fault where
  | dangling
  | atOtherDate (case : Case)
  deriving DecidableEq, Repr

/-- The columns of 10.2 that the types above fill, plus the shared `id` and `basis`.
`family` and `kind` follow from `resolution` (10.4). Units stay structured here and are
rendered by `toJson`, so that no proof about a row depends on `String.append`. -/
structure FaultRow where
  id : String
  asOf : Day
  asKnownOn : Day
  register : String
  jurisdiction : String
  sourceRegulation : String
  sourceRendition : String
  sourceUnit : LawUnit
  sourceFingerprint : String
  sourceSpan : Span
  referenceSpan : Option Span := none
  sourceInForceFrom : Option Day := none
  sourceCoverageFrom : Option Day := none
  wordsInSourceFrom : Option Day := none
  resolutionCaseAtWords : Option Case := none
  sourceRegulationDated : Option Day := none
  targetRegulationDated : Option Day := none
  targetRegulation : String
  targetUnit : Option LawUnit := none
  targetLastRendition : Option String := none
  targetEndedOn : Option Day := none
  targetMarkerRendition : Option String := none
  coverageFrom : Option Day := none
  targetTextInForceFrom : Option Day := none
  resolution : Fault
  heldFrom : Option Day := none
  heldUntil : Option Day := none
  asserted : Asserted
  basis : Basis
  readBy : Option ReadBy := none
  caveats : List Caveat := []
  standard : String := "0.1.0-beta.2"
  deriving DecidableEq, Repr

def FaultRow.case (r : FaultRow) : Option Case :=
  match r.resolution with
  | .dangling => none
  | .atOtherDate c => some c

/-- The fault row of a reference (10.3, 10.4): none where it is resolved or undetermined. -/
def Reference.toRow (id : String) (x : Reference) : Option FaultRow :=
  let fault : Option Fault := match x.resolution.result with
    | .dangling => some .dangling
    | .atOtherDate c => some (.atOtherDate c)
    | .resolved _ | .undetermined _ => none
  fault.map fun f =>
    { id
      asOf := x.asOf
      asKnownOn := x.asKnownOn
      register := x.source.register
      jurisdiction := x.source.jurisdiction
      sourceRegulation := x.source.regulation
      sourceRendition := x.source.rendition
      sourceUnit := x.source.unit
      sourceFingerprint := x.source.fingerprint
      sourceSpan := x.source.span
      referenceSpan := x.referenceSpan
      sourceInForceFrom := x.resolution.sourceInForceFrom
      sourceCoverageFrom := x.resolution.sourceCoverageFrom
      wordsInSourceFrom := x.resolution.wordsInSourceFrom
      resolutionCaseAtWords := x.resolution.caseAtWords
      sourceRegulationDated := x.resolution.sourceRegulationDated
      targetRegulationDated := x.resolution.targetRegulationDated
      targetRegulation := x.targetRegulation
      targetUnit := x.targetUnit
      targetLastRendition := x.resolution.targetLastRendition
      targetEndedOn := x.resolution.targetEndedOn
      targetMarkerRendition := x.resolution.targetMarkerRendition
      coverageFrom := x.resolution.coverageFrom
      targetTextInForceFrom := x.resolution.targetTextInForceFrom
      resolution := f
      heldFrom := x.resolution.held.map (·.start)
      heldUntil := x.resolution.held.bind (·.stop)
      asserted := x.asserted
      basis := x.basis
      readBy := x.readBy
      caveats := x.caveats }

end VLRS
