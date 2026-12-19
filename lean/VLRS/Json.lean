import VLRS.Types

/-!
# A fault row as JSON

`FaultRow.toJson` writes the column names of core 10.2 and `schema/fault-row.schema.json`,
in the order of 10.2, and leaves out every column the row does not state. The writer is our
own and keeps keys in the order given; `Lean.Json`'s `mkObj` keeps them in a map sorted by
key.
-/

namespace VLRS

/-- Just enough JSON for a fault row. Keys keep their order. -/
inductive Json where
  | str (s : String)
  | num (n : Nat)
  | arr (xs : List Json)
  | obj (kvs : List (String × Json))

namespace Json

private def hex (n : Nat) : Char :=
  if n < 10 then Char.ofNat (48 + n) else Char.ofNat (87 + n)

/-- A JSON string literal: the escaped characters between two quotes. -/
def escape (s : String) : String :=
  "\"" ++ s.foldl (init := "") (fun acc c =>
    acc ++ match c with
      | '"' => "\\\""
      | '\\' => "\\\\"
      | '\n' => "\\n"
      | '\r' => "\\r"
      | '\t' => "\\t"
      | c => if c.toNat < 32 then
          "\\u00" ++ (String.singleton (hex (c.toNat / 16))) ++ (String.singleton (hex (c.toNat % 16)))
        else String.singleton c) ++ "\""

mutual
def render : Json → String
  | str s => escape s
  | num n => toString n
  | arr xs => "[" ++ renderItems xs ++ "]"
  | obj kvs => "{" ++ renderMembers kvs ++ "}"

def renderItems : List Json → String
  | [] => ""
  | [x] => render x
  | x :: xs => render x ++ ", " ++ renderItems xs

def renderMembers : List (String × Json) → String
  | [] => ""
  | [(k, v)] => escape k ++ ": " ++ render v
  | (k, v) :: kvs => escape k ++ ": " ++ render v ++ ", " ++ renderMembers kvs
end

#guard render (.str "a\"b\\c\nd") == "\"a\\\"b\\\\c\\nd\""

end Json

def Case.code : Case → String
  | .endedAfterSource => "ended_after_source"
  | .endedOnSourceDate => "ended_on_source_date"
  | .endedBeforeSource => "ended_before_source"
  | .printedAfterSource => "printed_after_source"
  | .endedBeforeCoverage => "ended_before_coverage"

def Asserted.code : Asserted → String
  | .register => "register"
  | .program => "program"
  | .reader => "reader"

def Basis.code : Basis → String
  | .mechanical => "mechanical"
  | .reading => "reading"

def ReaderKind.code : ReaderKind → String
  | .person => "person"
  | .model => "model"

private def day (d : Day) : Json := .str d.iso
private def strs (xs : List String) : Json := .arr (xs.map .str)

def Window.toJson (w : Window) : Json :=
  .obj ([("from", day w.start)] ++ (w.stop.map fun u => ("until", day u)).toList)

/-- A caveat as `citation.schema.json` writes it: `kind` and the fields of 7.2. -/
def Caveat.toJson (c : Caveat) : Json :=
  let (kind, fields) : String × List (String × Json) := match c with
    | .withdrawnPassedOver rs => ("withdrawn_passed_over", [("renditions", strs rs)])
    | .severalRenditions ch po => ("several_renditions", [("chosen", .str ch), ("passed_over", strs po)])
    | .noShownWindow r => ("no_shown_window", [("rendition", .str r)])
    | .windowsAsStatedNow d => ("windows_as_stated_now", [("manifest_read_on", day d)])
    | .retroactive f s => ("retroactive", [("in_force_from", day f), ("shown_from", day s)])
    | .retroactiveCommencement f i =>
        ("retroactive_commencement", [("in_force_from", day f), ("issued_on", day i)])
    | .knowledgeRevised d => ("knowledge_revised", [("shown_until", day d)])
    | .publisherHashAbsent => ("publisher_hash_absent", [])
    | .publisherHashDiffers a => ("publisher_hash_differs", [("algorithm", .str a)])
    | .publisherHashRewritten a => ("publisher_hash_rewritten", [("algorithm", .str a)])
    | .notAuthentic xs => ("not_authentic", [("authentic_in", strs xs)])
    | .spanOfEnclosingUnit u => ("span_of_enclosing_unit", [("unit", .str u)])
    | .notCommenced us => ("not_commenced", [("units", strs us)])
    | .foundInWords b => ("found_in_words", [("by", .str b)])
    | .sourceDateFromRendition => ("source_date_from_rendition", [])
    | .sourceBeforeCoverage d => ("source_before_coverage", [("coverage_from", day d)])
    | .endedOnCoverageStart d => ("ended_on_coverage_start", [("coverage_from", day d)])
    | .renditionsUnread rs => ("renditions_unread", [("renditions", strs rs)])
    | .actInferred xs => ("act_inferred", [("acts", strs xs)])
    | .printedInFutureText f u => ("printed_in_future_text", [("from", day f), ("url", .str u)])
    | .truncated w => ("truncated", [("window", w.toJson)])
  .obj (("kind", .str kind) :: fields)

/-- `read_by` as the schema writes it: `kind`, and `name` and `on` where stated. -/
def ReadBy.toJson (b : ReadBy) : Json :=
  .obj ([("kind", .str b.kind.code)] ++ (b.name.map fun n => ("name", .str n)).toList ++
    (b.on.map fun d => ("on", day d)).toList)

/-- The row as one JSON object. -/
def FaultRow.toJson (r : FaultRow) : Json :=
  let opt (k : String) (v : Option Json) : List (String × Json) := (v.map fun j => (k, j)).toList
  let (kind, resolution) := match r.resolution with
    | .dangling => ("danglingRef", "dangling")
    | .atOtherDate _ => ("refToInactive", "resolved_at_other_date")
  .obj <|
    [("id", .str r.id), ("family", .str "reference"), ("kind", .str kind), ("basis", .str r.basis.code),
     ("as_of", day r.asOf), ("as_known_on", day r.asKnownOn),
     ("register", .str r.register), ("jurisdiction", .str r.jurisdiction),
     ("source_regulation", .str r.sourceRegulation), ("source_rendition", .str r.sourceRendition),
     ("source_unit", .str r.sourceUnit.render), ("source_fingerprint", .str r.sourceFingerprint),
     ("source_span_start", .num r.sourceSpan.start), ("source_span_end", .num r.sourceSpan.stop)] ++
    opt "reference_span_start" (r.referenceSpan.map (.num ·.start)) ++
    opt "reference_span_end" (r.referenceSpan.map (.num ·.stop)) ++
    opt "source_in_force_from" (r.sourceInForceFrom.map day) ++
    opt "source_coverage_from" (r.sourceCoverageFrom.map day) ++
    opt "words_in_source_from" (r.wordsInSourceFrom.map day) ++
    opt "resolution_case_at_words" (r.resolutionCaseAtWords.map (.str ·.code)) ++
    opt "source_regulation_dated" (r.sourceRegulationDated.map day) ++
    opt "target_regulation_dated" (r.targetRegulationDated.map day) ++
    [("target_regulation", .str r.targetRegulation)] ++
    opt "target_unit" (r.targetUnit.map (.str ·.render)) ++
    opt "target_last_rendition" (r.targetLastRendition.map .str) ++
    opt "target_ended_on" (r.targetEndedOn.map day) ++
    opt "target_marker_rendition" (r.targetMarkerRendition.map .str) ++
    opt "coverage_from" (r.coverageFrom.map day) ++
    opt "target_text_in_force_from" (r.targetTextInForceFrom.map day) ++
    [("resolution", .str resolution)] ++
    opt "resolution_case" (r.case.map (.str ·.code)) ++
    opt "held_from" (r.heldFrom.map day) ++
    opt "held_until" (r.heldUntil.map day) ++
    [("asserted", .str r.asserted.code)] ++
    opt "read_by" (r.readBy.map ReadBy.toJson) ++
    (if r.caveats.isEmpty then [] else [("caveats", .arr (r.caveats.map Caveat.toJson))]) ++
    [("standard", .str r.standard)]

end VLRS
