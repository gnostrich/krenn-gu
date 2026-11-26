#!/usr/bin/env bash
# Regenerate and check one case end to end.
#
#   ./reproduce.sh            (8,6) class 290 (default)
#   ./reproduce.sh <idx>      (8,6) class idx, 0..290: build CNF -> CaDiCaL 1.9.5 DRAT -> drat-trim -> LRAT -> lrat-check,
#                             then compare with the committed record in certs/summary.txt
#   ./reproduce.sh 6x4        (6,4) sanity run: regenerate the CNF, compare its sha256, certify it, and re-check the
#                             committed LRAT in sanity/
#
# Needs: python3 with the packages in requirements.txt, git, make, a C compiler.
# One (8,6) class takes about 6-10 min, 1-2 GB RAM and ~300 MB of disk (deleted afterwards). Output goes to work/.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT"
ARG=${1:-290}
DRAT_TRIM_REPO=https://github.com/marijnheule/drat-trim
DRAT_TRIM_COMMIT=2e3b2dc0ecf938addbd779d42877b6ed69d9a985

python3 -c 'import pysat, numpy; from pysat.solvers import Solver; Solver(name="cd195").delete(); print("pysat", pysat.__version__, "numpy", numpy.__version__)' \
  || { echo "install the Python dependencies first: pip install -r requirements.txt"; exit 1; }

if [ ! -x tools/drat-trim ] || [ ! -x tools/lrat-check ]; then
  echo "building drat-trim and lrat-check ($DRAT_TRIM_COMMIT)"
  mkdir -p tools
  [ -d tools/drat-trim-src ] || git clone -q "$DRAT_TRIM_REPO" tools/drat-trim-src
  git -C tools/drat-trim-src checkout -q "$DRAT_TRIM_COMMIT"
  make -C tools/drat-trim-src drat-trim lrat-check >/dev/null 2>&1
  cp tools/drat-trim-src/drat-trim tools/drat-trim-src/lrat-check tools/
fi
mkdir -p work

if [ "$ARG" = 6x4 ]; then
  python3 src/krenn_sat.py 6 4 --out work/n6_4 | tail -1
  want=$(sed -n 's/.*sha256 \([0-9a-f]\{64\}\).*/\1/p' sanity/n6_4.cert.txt | head -1)
  got=$(sha256sum work/n6_4.cnf | cut -c1-64)
  [ "$got" = "$want" ] && echo "CNF sha256 matches sanity/n6_4.cert.txt: $got" || { echo "CNF sha256 MISMATCH: $got vs $want"; exit 1; }
  src/certify.sh work/n6_4 >/dev/null
  grep -q '^s VERIFIED' work/n6_4.cert.txt && grep -q '^c VERIFIED' work/n6_4.cert.txt \
    && echo "fresh proof: drat-trim VERIFIED, lrat-check VERIFIED (details in work/n6_4.cert.txt)" || { echo "fresh proof NOT verified"; exit 1; }
  gunzip -c sanity/n6_4.lrat.gz > work/n6_4.committed.lrat
  tools/lrat-check work/n6_4.cnf work/n6_4.committed.lrat | grep -q '^c VERIFIED' \
    && echo "committed sanity/n6_4.lrat.gz: lrat-check VERIFIED" || { echo "committed LRAT NOT verified"; exit 1; }
  echo "OK (6,4)"
  exit 0
fi

rm -f "work/case$(printf %03d "$ARG").result.json"
python3 src/cert_case.py "$ARG" --lrat --outdir work
python3 - "$ARG" <<'EOF'
import json, sys
idx = int(sys.argv[1])
ref = [json.loads(l) for l in open('certs/summary.txt') if json.loads(l)['idx'] == idx]
new = json.load(open(f'work/case{idx:03d}.result.json'))
assert len(ref) == 1, f'expected one record for class {idx} in certs/summary.txt, found {len(ref)}'
ref = ref[0]
ok = True
print(f'class {idx}, e = {new["e"]}')
for k in ('e', 'vars', 'clauses', 'tops', 'cnf_sha', 'result', 'drat_trim'):
    same = new.get(k) == ref.get(k)
    ok &= same
    print(f'  {k:10s} {"match" if same else "MISMATCH"}: {new.get(k)}' + ('' if same else f'  (committed: {ref.get(k)})'))
print(f'  lrat_check {new.get("lrat_check")}')
ok &= new.get('lrat_check') == 'VERIFIED'
# The DRAT proof is a solver by-product; it is not part of the claim. Report whether it is byte-identical too.
print(f'  drat_sha   {"identical" if new.get("drat_sha") == ref.get("drat_sha") else "differs"} (informational; a different proof is fine if drat-trim verifies it)')
print(f'  time {new["total_s"]} s (solve {new["solve_s"]} s, drat-trim {new.get("drat_trim_s")} s)')
print('OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
EOF
