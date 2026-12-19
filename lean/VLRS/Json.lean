import VLRS.Types

/-!
# A fault row as JSON

`FaultRow.toJson` writes the column names of core 10.2 and `schema/fault-row.schema.json`,
in the order of 10.2, and leaves out every column the row does not state.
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

def escape (s : String) : String :=
  s.foldl (init := "\"") (fun acc c =>
    acc ++ match c with
      | '"' => "\\\""
      | '\\' => "\\\\"
      | '\n' => "\\n"
      | '\r' => "\\r"
      | '\t' => "\\t"
      | c => if c.toNat < 32 then
          "\\u00" ++ (String.singleton (hex (c.toNat / 16))) ++ (String.singleton (hex (c.toNat % 16)))
        else String.singleton c) ++ "\""

partial def render : Json → String
  | str s => escape s
  | num n => toString n
  | arr xs => "[" ++ ", ".intercalate (xs.map render) ++ "]"
  | obj kvs => "{" ++ ", ".intercalate (kvs.map fun (k, v) => escape k ++ ": " ++ render v) ++ "}"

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

/-- The row as one JSON object. `basis` is `mechanical` unless a reader found the
reference (8.1); a row whose basis is `reading` needs `read_by`, which this package
leaves out, so build such rows with care. -/
def FaultRow.toJson (r : FaultRow) : Json :=
  let opt (k : String) (v : Option Json) : List (String × Json) := (v.map fun j => (k, j)).toList
  let (kind, resolution) := match r.resolution with
    | .dangling => ("danglingRef", "dangling")
    | .atOtherDate _ => ("refToInactive", "resolved_at_other_date")
  let basis := match r.asserted with
    | .reader => "reading"
    | _ => "mechanical"
  .obj <|
    [("id", .str r.id), ("family", .str "reference"), ("kind", .str kind), ("basis", .str basis),
     ("as_of", day r.asOf), ("as_known_on", day r.asKnownOn),
     ("register", .str r.register), ("jurisdiction", .str r.jurisdiction),
     ("source_regulation", .str r.sourceRegulation), ("source_rendition", .str r.sourceRendition),
     ("source_unit", .str r.sourceUnit), ("source_fingerprint", .str r.sourceFingerprint),
     ("source_span_start", .num r.sourceSpan.start), ("source_span_end", .num r.sourceSpan.stop)] ++
    opt "reference_span_start" (r.referenceSpan.map (.num ·.start)) ++
    opt "reference_span_end" (r.referenceSpan.map (.num ·.stop)) ++
    opt "source_in_force_from" (r.sourceInForceFrom.map day) ++
    opt "words_in_source_from" (r.wordsInSourceFrom.map day) ++
    opt "resolution_case_at_words" (r.resolutionCaseAtWords.map (.str ·.code)) ++
    [("target_regulation", .str r.targetRegulation)] ++
    opt "target_unit" (r.targetUnit.map .str) ++
    opt "target_last_rendition" (r.targetLastRendition.map .str) ++
    opt "target_ended_on" (r.targetEndedOn.map day) ++
    opt "target_marker_rendition" (r.targetMarkerRendition.map .str) ++
    opt "coverage_from" (r.coverageFrom.map day) ++
    [("resolution", .str resolution)] ++
    opt "resolution_case" (r.case.map (.str ·.code)) ++
    opt "held_from" (r.heldFrom.map day) ++
    opt "held_until" (r.heldUntil.map day) ++
    [("asserted", .str r.asserted.code)] ++
    (if r.caveats.isEmpty then [] else [("caveats", .arr (r.caveats.map Caveat.toJson))]) ++
    [("standard", .str r.standard)]

end VLRS
