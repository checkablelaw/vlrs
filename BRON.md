# Where Bron differs from VLRS

[Bron](https://bron.steddle.com/) is Steddle's service that looks up Dutch and EU law by date. Its answers differ from VLRS in at least the two ways below, each with the day it was seen. This isn't a full comparison.

## Answers from the Dutch register leave out `not_authentic`

Core 8.2 and Annex NL section 10 ask every answer from the BWB to carry `not_authentic`, naming the Staatsblad, the Staatscourant and the Tractatenblad. On 25 December 2026 none of these four answers carried it:

| Regulation | Article | As of | Rendition |
|---|---|---|---|
| BWBR0005290 | 7:18a | 2022-06-15 | 2022-04-27_0 |
| BWBR0005289 | 6:230o | 2024-01-01 | 2024-01-01_0 |
| BWBR0005290 | 7:18 | 2020-06-15 | 2020-04-01_0 |
| BWBR0002565 | 1 | 2022-06-15 | 2022-04-27_0 |

## Bron picks a different EU rendition from the one core 4.3 picks

For Regulation (EC) No 1107/2006, two renditions come into force on the same day. Core 4.3 rule 3 picks `32006R1107`, and Bron picked `02006R1107-20060815`. `runs/eu/BRON-GAPS.md`, item 2, gives the call and the answer. The same call, and the same call with 25 December 2026 as its dates, gave the same answer on 25 December 2026.
