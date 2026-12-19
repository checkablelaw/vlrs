# Licence of this run

The run's own rows, results and controls are under CC0 1.0 (<https://creativecommons.org/publicdomain/zero/1.0/>): `results/`, `controls/` and `formalisation.json`, with the two exceptions below.

**His locators stay MIT.** Each row from his files carries the locators of one row of Richardson Dackam's `lean-ontario-law` at commit `691a99f98085aec315f9a587b594d2715f24e9e5`, in `his_row`: `group`, `chapter`, `site`, `target`. For the 9 rows of `results/references.jsonl` they are in the row's line of `results/references.csv`. His licence is MIT. Below are its copyright line and notice, word for word from his `LICENSE` at that commit (sha256 `7f152ad0cabea6fb982a4d748a0a23b881ac8b26c4cc37579c50aebda3d631d0`, lines 1 to 21):

```
MIT License

Copyright (c) 2026 Richardson Dackam

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The rest of his `LICENSE` is a note on the law itself. The run copies none of his files into this folder.

**`lean-toronto-law` states no licence.** The run carries only facts from its source record `docs/813-12f.json` at commit `118081a92e67fabbe987c52ebf4422f54d8a1535`: the record's id, the address it names, its sha256, its edition day and its locator. It copies none of the record's prose and no file of that repository.

**The register's words are Crown copyright.** Rows quote short passages of Ontario statutes and regulations as e-Laws served them, in `words`, `explanation` and `results/o-reg-163-24-versions.csv`. The King's Printer's policy: 'The King's Printer permits any person to reproduce the text and images contained in the statutes, regulations and judicial decisions without seeking permission and without charge. The legal materials must be reproduced accurately, and Crown copyright in the legal materials must be acknowledged' (<https://www.ontario.ca/page/copyright-information>, read 2026-12-19). This run acknowledges it: © King's Printer for Ontario, 1990, 1992, 2006, 2012 and 2024, for the Planning Act, the Building Code Act, 1992, the City of Toronto Act, 2006, O. Reg. 332/12 and O. Reg. 163/24. 'Reproductions of statutes and regulations that are not official copies under that Act must state that they are not official versions.' **This run is not an official version** of any Ontario statute or regulation.

The site's terms of use (<https://www.ontario.ca/page/terms-use>, read 2026-12-19) say 'Anyone can access the website for lawful purposes' and forbid using it to 'interfere with or disrupt this website or any of our computer systems'. `robots.txt` asks for `Crawl-delay: 1` and closes nothing under `/laws/`. The run kept one request every 2 seconds.

The program in `src/` is under the Apache License 2.0, in `src/LICENSE`. The four text files, REPORT.md, SOURCE.md, this file and `src/README.md`, are under CC BY 4.0, like the standard around this folder.
