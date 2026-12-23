#!/bin/bash
# usage: CI_TOOLS=<folder> .github/ci.sh install [lean]   fetches the pinned tools into the folder, the only step with a network
#        CI_TOOLS=<folder> .github/ci.sh <part>...        runs parts without a network: standard, runs, run-tests, checker-tests, lean
# Exit: 0 only when every part ran and gave the exact outcome named here. .github/ci-limits.md lists what this doesn't run.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${CI_TOOLS:?names the folder that holds the tools}"

# The counts are fixed, so a vector, row, test or theorem that disappears fails. Whoever adds or removes one changes its count here.
# THEOREMS counts the Lean package's 18 theorems and 5 examples.
VECTORS=52 VECTOR_ROWS=6 STANDARD_CHECKS=264 THEOREMS=23
declare -A ROWS=([examples/level-1]=3 [examples/level-2]=3 [examples/level-3]=5 [runs/ca]=275 [runs/ca-on]=25 [runs/nl]=1104)
declare -A ROW_CHECKS=([examples/level-1]=13 [examples/level-2]=13 [examples/level-3]=17 [runs/ca]=497 [runs/ca-on]=69 [runs/nl]=2063)
declare -A TESTS=([runs/ch/src/test_run.py]=15 [runs/eu/src/test_register.py]=53 [checker/test_run.py]=12)
CHECKED='examples/level-1 examples/level-2 examples/level-3 runs/ca runs/ca-on runs/nl'
REFUSED='runs/ch runs/eu runs/it runs/uk'
RUN_TESTS='runs/ch/src/test_run.py runs/eu/src/test_register.py'
CHECKER_TESTS='checker/test_run.py'

fetch() {
  curl --fail --silent --show-error --location --retry 3 --output "$3" "$1"
  echo "$2  $3" | sha256sum --check --quiet
}

if [ "${1:-}" = install ]; then
  mkdir -p "$CI_TOOLS"
  python3 -m venv "$CI_TOOLS/venv"
  "$CI_TOOLS/venv/bin/pip" --quiet install --require-hashes --only-binary :all: --requirement .github/requirements.txt
  # The release that reads 0.1.0-beta.1, the version runs/nl names. checker/test compares the two checkers on that run.
  fetch https://github.com/checkablelaw/cli/releases/download/v0.1.0/check-0.1.0-x86_64-unknown-linux-musl \
    2d0de0e9646506b34fa6bf6b7183c1275bee3282e7924972732f01e4e81889c0 "$CI_TOOLS/check"
  chmod +x "$CI_TOOLS/check"
  if [ "${2:-}" = lean ]; then
    fetch https://github.com/leanprover/lean4/releases/download/v4.37.1/lean-4.37.1-linux.tar.zst \
      dd354d8f12414de3ca9c53290c70c38f4272bd6d6c9b659da24fd3438873bea1 "$CI_TOOLS/lean.tar.zst"
    mkdir -p "$CI_TOOLS/lean"
    tar --zstd -xf "$CI_TOOLS/lean.tar.zst" -C "$CI_TOOLS/lean" --strip-components=1
    rm "$CI_TOOLS/lean.tar.zst"
  fi
  exit 0
fi

if [ "${CI_INSIDE:-}" != 1 ]; then
  exec sudo unshare --net -- setpriv --reuid "$(id -u)" --regid "$(id -g)" --init-groups --no-new-privs \
    env -i CI_INSIDE=1 CI_TOOLS="$CI_TOOLS" HOME="$HOME" PATH="$PATH" LANG=C.UTF-8 .github/ci.sh "$@"
fi
if [ "$(awk -F: 'NR > 2 { gsub(/ /, "", $1); print $1 }' /proc/self/net/dev)" != lo ]; then
  echo 'ci.sh: a network interface is up, so nothing here counts as offline' >&2
  exit 2
fi

export VLRS_VENV="$CI_TOOLS/venv" CHECK="$CI_TOOLS/check"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
failed=0

problem() {
  failed=1
  echo "FAIL $1"
}

# want <label> <exit code> <pattern a line of the output must match> <command>...
want() {
  local label="$1" code="$2" pattern="$3" got=0
  shift 3
  "$@" >"$tmp/out" 2>&1 || got=$?
  if [ "$got" = "$code" ] && grep -qE -- "$pattern" "$tmp/out"; then
    echo "ok   $label: $(grep -E -- "$pattern" "$tmp/out" | tail -n 1)"
  else
    problem "$label: exit $got, wanted exit $code and a line matching $pattern"
    grep -A 1 '^FAIL' "$tmp/out" | head -n 20 | sed 's/^/     /' || true
    tail -n 20 "$tmp/out" | sed 's/^/     /'
  fi
}

same_list() {
  if [ "$2" != "$3" ]; then
    problem "$1: the repository holds other ones than ci.sh lists"
    diff <(tr ' ' '\n' <<<"$2") <(tr ' ' '\n' <<<"$3") | sed 's/^/     /' || true
  fi
}

sorted() { tr ' ' '\n' | sort | paste -sd ' '; }

standard() {
  want "checker/run, the standard's folder" 0 "^$VECTORS vectors, $VECTOR_ROWS fault rows, 0 failure\(s\), 0 manifest\(s\) not checkable$" checker/run
  cp "$tmp/out" "$tmp/standard.out"
  want "it makes $STANDARD_CHECKS checks" 0 "^$STANDARD_CHECKS$" grep -c '^ok ' "$tmp/standard.out"
  want 'vectors/ holds no file the checker passes over' 0 "^$VECTORS$" bash -c 'find vectors -type f | wc -l'
}

runs() {
  local d
  same_list 'run folders' "$(find examples runs -mindepth 1 -maxdepth 1 -type d | sorted)" "$(sorted <<<"$CHECKED $REFUSED")"
  for d in $CHECKED; do
    want "checker/run $d" 0 "^${ROWS[$d]} row\(s\), ${ROW_CHECKS[$d]} check\(s\), 0 failure\(s\)$" checker/run "$d"
  done
  for d in $REFUSED; do
    want "NOT CHECKED $d, refused with exit 2 as expected" 2 "neither a standard's folder nor a run's folder" checker/run "$d"
  done
  for d in $CHECKED $REFUSED; do
    [[ "$d" == runs/* ]] || continue
    want "$d/run.json names every file by its sha256" 0 '^[1-9][0-9]* files, 0 failure\(s\)$' python3 -I -B .github/run_manifest.py "$d"
  done
  mkdir -p "$tmp/replay/runs"
  cp -r runs/it "$tmp/replay/runs/it"
  want 'runs/it/src/summarise.py' 0 '"rows": [1-9]' python3 -I -B "$tmp/replay/runs/it/src/summarise.py"
  want 'runs/it gives the published files again, byte for byte' 0 '^same$' bash -c 'diff -r "$1" "$2" && echo same' _ runs/it "$tmp/replay/runs/it"
}

test_files() {
  same_list 'test files' "$(find . -name 'test*.py' -not -path './checker/.venv/*' | sed 's|^\./||' | sorted)" "$(sorted <<<"$RUN_TESTS $CHECKER_TESTS")"
}

# A skipped test prints 'OK (skipped=1)', which fails here.
tests_pass() {
  local label="$1" n="$2"
  shift 2
  want "$label" 0 '^OK$' "$@"
  cp "$tmp/out" "$tmp/tests.out"
  want "it runs $n tests" 0 "^Ran $n tests in " cat "$tmp/tests.out"
}

run_tests() {
  local t
  test_files
  for t in $RUN_TESTS; do
    tests_pass "$t" "${TESTS[$t]}" python3 -I -B "$t"
  done
}

checker_tests() {
  test_files
  tests_pass 'checker/test, with Checkable CLI 0.1.0' "${TESTS[$CHECKER_TESTS]}" checker/test
}

rows_folder() {
  mkdir -p "$1/results" "$1/controls"
  cp examples/level-3/formalisation.json "$1/"
  cp "$2" "$1/results/faults.jsonl"
  : >"$1/results/references.jsonl"
  : >"$1/controls/seeded.jsonl"
}

lean() {
  local version n
  version="$(sed 's/^leanprover\/lean4:v//' lean/lean-toolchain)"
  export PATH="$CI_TOOLS/lean/bin:$PATH"
  want "Lean is the version lean/lean-toolchain names" 0 "version ${version//./\\.}," "$CI_TOOLS/lean/bin/lean" --version
  mkdir "$tmp/lean"
  tar -C lean --exclude=./.lake -cf - . | tar -C "$tmp/lean" -xf -
  # --wfail because a proof left as sorry is only a warning.
  want 'lake build --wfail' 0 '^Build completed successfully' lake -d "$tmp/lean" build --wfail
  [ "$failed" = 0 ] || return 0
  "$tmp/lean/.lake/build/bin/vlrs-row" >"$tmp/good.jsonl"
  "$tmp/lean/.lake/build/bin/vlrs-row" --broken >"$tmp/broken.jsonl"
  rows_folder "$tmp/good" "$tmp/good.jsonl"
  rows_folder "$tmp/broken" "$tmp/broken.jsonl"
  n="$(wc -l <"$tmp/good.jsonl")"
  want "the checker accepts the $n rows Lean proves" 0 "^$n row\(s\), [1-9][0-9]* check\(s\), 0 failure\(s\)$" checker/run "$tmp/good"
  want 'the checker refuses the rows Lean proves broken' 1 '^FAIL results/faults\.jsonl line 1 meets the rules of 10\.5$' checker/run "$tmp/broken"
  n="$(wc -l <"$tmp/broken.jsonl")"
  cp "$tmp/out" "$tmp/broken.out"
  want "it refuses all $n of them by a rule of 10.5" 0 "^$n$" grep -cE '^FAIL .* meets the rules of 10\.5$' "$tmp/broken.out"
  # Lean forgets an example once it's checked, so the copy names each one as a theorem before the axioms are read.
  find "$tmp/lean" -name '*.lean' -not -path '*/.lake/*' -exec perl -pi -e 's/^(\s*)example\b/$1 . "theorem ci_example_" . ++$n/e' {} +
  want 'lake build --wfail, with each example named' 0 '^Build completed successfully' lake -d "$tmp/lean" build --wfail
  want 'no theorem or example uses an axiom' 0 "^$THEOREMS theorems read$" lake -d "$tmp/lean" env lean "$PWD/.github/axioms.lean"
}

[ $# -gt 0 ] || { echo 'ci.sh: name a part to run' >&2; exit 2; }
for part in "$@"; do
  case "$part" in
    standard | runs | lean) "$part" ;;
    run-tests | checker-tests) "${part/-/_}" ;;
    *) echo "ci.sh: no part $part" >&2; exit 2 ;;
  esac
done
[ "$failed" = 0 ] && echo "all parts passed: $*"
exit "$failed"
