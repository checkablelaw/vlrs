# Bron gaps met in the EU trial run

What Bron's API couldn't read for the 60-row pilot, with the call and the answer. All calls were GET to `https://bron.steddle.com/api/v1` on 11 December 2026. The pilot's pass through Bron didn't read EUR-Lex or Cellar to work around any of them. Its second pass and the full run in `results/` read Cellar instead of Bron, as REPORT.md says.

## 1. Repealed EU acts aren't held, and the not-found says the act doesn't exist

- Call: `GET /regulations/celex:32009R0073`
- Answer: `404`, `regulation_not_found`, message 'no act of the EU [celex:32009R0073]'.
- Scope: 59 of the 60 pilot rows. The pilot names 41 distinct target acts, and only 32008L0048 is held.
- Why (reading of Bron's code, read-only):
  - `app/Console/Commands/HoldCellar.php` line 19 holds 'every act in force and every consolidation of it'.
  - `app/Sources/Cellar/CellarRepository.php` lines 97-116 select acts with `cdm:resource_legal_in-force "true"`.
  - An act repealed before Bron first held it is never held.
- Why it matters: eu-law-lean reports only targets that its data marks not in force (`isDangling`, `EuLawLean/CrossRef/Basic.lean`). So Bron can hold none of its targets, except where Bron and eu-law-lean read Cellar's in-force flag differently (gap 3). No core result past 'undetermined' is reachable for these rows.
- The message also reads as 'the EU has no such act', and VLRS would then map it to `target_regulation_unknown`. eu-law-lean's data names each act with its title and repeal, read from Cellar. So the run classed these rows as `target_regulation_unread`, a choice the model working on the run made.

## 2. The rendition Bron picks on D has no Dutch text; a held one with the same day is passed over

- Call: `GET /regulations/celex:32006R1107/parts?as_of=2026-12-11&as_known_on=2026-12-11&rendered=true&limit=none`
- Answer: `404`, `rendition_not_held`, message 'no text of 02006R1107-20060815 in this language that CELLAR serves', detail 'lang=en reads the text CELLAR serves'.
- `/expressions` lists two renditions, both in force from 2006-08-15: `32006R1107` (held) and `02006R1107-20060815` (not held).
- VLRS core 4.3 rule 3 breaks a tie on the in-force day by the shown window, then by the label that sorts last in byte order. That gives `32006R1107`. Bron chose the consolidation.
- Row: eu-ell-0106. The run read the held act with `rendition=32006R1107` and gave the row `renditions_unread`.

## 3. Bron and eu-law-lean disagree on whether Directive 2008/48/EC is in force

- Call: `GET /regulations/celex:32008L0048/expressions?limit=none`
- Answer: 7 renditions, all held. The last, `02008L0048-20231230`, has an in-force window from 2023-12-30 with no end, so it covers D (2026-12-11).
- eu-law-lean records the act as `inForce := false, repealedBy := 32023L2225` (`EuLawLean/CrossRef/Data/Consumer.lean` lines 126-127).
- Settled by reading the register, for the pilot rows: Article 47 of Directive (EU) 2023/2225 reads 'Directive 2008/48/EC is repealed with effect from 20 November 2026'. eu-law-lean is right; Bron's last window lacks its end. Cellar's metadata states two ends, 2026-11-19 and 9999-12-31, and still flags the act in force, which may be where Bron's open window comes from (a guess, not checked in Bron's code). Row: eu-ell-0078. eu-ell-0061, outside the pilot, meets the same question.

## 4. No citation links and no contents for EU acts

- Calls: `GET /regulations/celex:32013R0229/relations?as_of=2026-12-11` and `.../contents?as_of=2026-12-11`
- Answer: `400`, `route_not_for_register`, '[celex:32013R0229] is an act of the EU, which this route does not read: /regulations/{id}, /expressions, /articles and /parts read it'.
- Bron doesn't serve Cellar's citation links, so no reference here is stated by the register through Bron. Every unit in this run was found by a program in the words (`found_in_words`).

## 5. Caveats Bron gives that VLRS's closed list doesn't name

Bron's caveats are carried on each row as Bron gives them. Two map to VLRS codes: `no_zicht_window` maps to `no_shown_window`, and `consolidation_not_authentic` maps to `not_authentic`.

These four have no VLRS code:

| Bron caveat | Pilot rows |
|---|---|
| `directive_binds_states` | 19 |
| `window_start_from_metadata` | 16 |
| `window_end_inferred` | 7 |
| `consolidations_unread` | 2 |

ANNEX-QUESTIONS.md 9 lists them as questions for an annex.
