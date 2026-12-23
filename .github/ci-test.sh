#!/bin/bash
# usage: CI_TOOLS=<folder> .github/ci-test.sh        after ci.sh install
#        CI_TOOLS=<folder> .github/ci-test.sh lean   after ci.sh install lean, for the Lean package alone
# Runs ci.sh on copies of this repository: an untouched one must pass, and each broken one must fail for the reason named.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${CI_TOOLS:?names the folder that holds the tools}"
export CI_TOOLS
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
wrong=0

# try <exit code> <text the output must hold> <part> <what is done to the copy>
try() {
  local code="$1" text="$2" part="$3" change="$4" got=0
  rm -rf "$work/copy"
  mkdir "$work/copy"
  tar --exclude=./.git --exclude=./.amp --exclude=./checker/.venv --exclude=./lean/.lake -cf - . | tar -C "$work/copy" -xf -
  (cd "$work/copy" && bash -euo pipefail -c "$change")
  "$work/copy/.github/ci.sh" "$part" >"$work/out" 2>&1 || got=$?
  if [ "$got" = "$code" ] && grep -qF -- "$text" "$work/out"; then
    echo "ok   exit $got from $part after: $change"
  else
    wrong=1
    echo "WRONG exit $got from $part, wanted $code and '$text', after: $change"
    tail -n 20 "$work/out" | sed 's/^/     /'
  fi
}

finish() {
  [ "$wrong" = 0 ] && echo 'every copy gave the outcome it must give'
  exit "$wrong"
}

if [ "${1:-}" = lean ]; then
  echo 'must pass:'
  try 0 'all parts passed: lean' lean ':'
  echo 'must fail, the Lean package:'
  try 1 'rowAtOtherDate_meets uses the axiom VLRS.Examples.rowAtOtherDate_meets' lean "sed -i 's/^theorem \(rowAtOtherDate_meets : .*\) := by decide/axiom \1/' lean/VLRS/Examples.lean"
  try 1 'native_decide.ax_1' lean "sed -i '0,/by decide/s//by native_decide/' lean/VLRS/Examples.lean"
  try 1 'FAIL lake build --wfail' lean "sed -i '0,/by decide/s//by sorry/' lean/VLRS/Examples.lean"
  try 1 'FAIL lake build --wfail' lean "sed -i 's/¬ rowNoEnd.Rule2/rowNoEnd.Rule2/' lean/VLRS/Examples.lean"
  try 1 'native_decide.ax_1' lean "sed -i '0,/by decide/s//by native_decide/' lean/VLRS/Day.lean"
  try 1 'FAIL no theorem or example uses an axiom: exit 0' lean "sed -i '/^theorem rowNoEnd_rule2/d' lean/VLRS/Examples.lean"
  try 1 'FAIL no theorem or example uses an axiom: exit 0' lean "sed -i '0,/^example/{/^example/d}' lean/VLRS/Day.lean"
  finish
fi

echo 'must pass:'
try 0 'all parts passed: standard' standard ':'
try 0 'all parts passed: runs' runs ':'
try 0 'all parts passed: run-tests' run-tests ':'

echo 'must fail, the standard:'
try 1 "FAIL checker/run, the standard's folder: exit 1" standard 'echo >> checker/cache/blob-035e8873b9c961144251bb0dceda5a82a3a4b934c36bd2887745dd3ae6eb0343'
try 1 'urlopen error' standard 'rm checker/cache/blob-035e8873b9c961144251bb0dceda5a82a3a4b934c36bd2887745dd3ae6eb0343'
try 1 '1 manifest(s) not checkable' standard 'echo >> checker/cache/pub-BWBR0001827_manifest.xml'
try 1 'breaks [2]' standard "sed -i 's/^            2$/            3/' vectors/rows/ended-after-the-moment.json"
try 1 "FAIL checker/run, the standard's folder: exit 0" standard "sed -i '1i raise SystemExit(0)' checker/check.py"
try 1 "FAIL checker/run, the standard's folder: exit 0" standard 'rm vectors/rows/ended-after-the-moment.json'
try 1 'FAIL it makes 264 checks' standard "sed -i '/refused: tag_check with basis reading/d' checker/check.py"

echo 'must fail, the runs:'
try 1 'FAIL checker/run runs/nl: exit 0' runs "sed -i '1d' runs/nl/results/faults.jsonl"
try 1 'FAIL checker/run runs/nl: exit 1' runs "sed -i '1s/sha256:/sha256:X/' runs/nl/results/faults.jsonl"
try 1 'FAIL checker/run runs/nl: exit 2' runs 'rm runs/nl/formalisation.json'
try 1 'FAIL NOT CHECKED runs/uk' runs 'cp runs/nl/formalisation.json runs/uk/'
try 1 'FAIL run folders' runs 'mkdir runs/xx'
try 1 'FAIL runs/it gives the published files again' runs "sed -i '2s/,/;/' runs/it/results/rows.csv"
try 1 'FAIL runs/uk: REPORT.md has sha256' runs "sed -i '1s/\$/ /' runs/uk/REPORT.md"
try 1 'FAIL runs/uk: notes.md is in the folder and not in run.json' runs 'echo x > runs/uk/notes.md'
try 1 'FAIL runs/eu/run.json names every file by its sha256: exit 1' runs 'rm runs/eu/run.json'
try 1 'FAIL runs/ch: full.missing lists nothing' runs 'python3 -c "import json;p=\"runs/ch/run.json\";m=json.load(open(p));m[\"replay\"][\"full\"][\"missing\"]=[];json.dump(m,open(p,\"w\"))"'
try 1 'FAIL runs/it: missing' runs 'python3 -c "import json;p=\"runs/it/run.json\";m=json.load(open(p));m[\"replay\"][\"full\"][\"missing\"][0][\"sha256\"]=\"sha256:made-up\";json.dump(m,open(p,\"w\"))"'

echo 'must fail, the tests:'
try 1 'FAIL runs/ch/src/test_run.py: exit 1' run-tests "sed -i 's/^def repair(/def unrepaired(/' runs/ch/src/run.py"
try 1 'FAIL runs/ch/src/test_run.py: exit 0' run-tests "sed -i 's/^class ArticleInText/@unittest.skip(\"x\")\n&/' runs/ch/src/test_run.py"
try 1 'FAIL runs/eu/src/test_register.py: exit 0' run-tests "sed -i '1a raise SystemExit(0)' runs/eu/src/test_register.py"
try 1 'FAIL it runs 15 tests' run-tests "sed -i '0,/def test_/! s/def test_/def off_/' runs/ch/src/test_run.py"
try 1 'FAIL it runs 53 tests' run-tests "sed -i '0,/def test_/s//def off_/' runs/eu/src/test_register.py"
try 1 'FAIL test files' run-tests 'cp runs/ch/src/test_run.py runs/uk/src/test_run.py'

echo 'must fail, the script itself:'
try 2 'no part standrad' standrad ':'
try 2 'a network interface is up' standard "sed -i 's/^if \[ \"\${CI_INSIDE:-}\" != 1 \]/if false/' .github/ci.sh"

finish
