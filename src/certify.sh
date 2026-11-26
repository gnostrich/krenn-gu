#!/usr/bin/env bash
# Usage: src/certify.sh base   (expects base.cnf). Produces base.drat, base.lrat, base.cert.txt
# Solver: kissat if found (KISSAT env var, else `kissat` on PATH), run without the inprocessing steps that
# create RAT lemmas, so the DRAT is pure RUP; otherwise CaDiCaL 1.9.5 via pysat (src/drat_solve.py).
# drat-trim checks the DRAT and emits LRAT; lrat-check (independent small checker, same repo) re-checks it.
set -u
B=$1
HERE=$(cd "$(dirname "$0")" && pwd)
TOOLS=${TOOLS:-$HERE/../tools}
K=${KISSAT:-$(command -v kissat || true)}
{
  echo "cnf: $(head -1 $B.cnf)  sha256 $(sha256sum $B.cnf | cut -c1-64)"
  rm -f $B.drat $B.lrat; T0=$(date +%s.%N)
  if [ -n "$K" ]; then
    $K -q --eliminate=false --sweep=false --probe=false --substitute=false $B.cnf $B.drat --no-binary 2>&1 | grep -E "^s "
    echo "kissat seconds: $(echo "$(date +%s.%N) - $T0" | bc)"
  else
    python3 "$HERE/drat_solve.py" $B.cnf $B.drat
    echo "cadical (pysat cd195) seconds: $(echo "$(date +%s.%N) - $T0" | bc)"
  fi
  echo "drat: $(wc -l < $B.drat) lines, $(stat -c %s $B.drat) bytes, sha256 $(sha256sum $B.drat | cut -c1-64)"
  $TOOLS/drat-trim $B.cnf $B.drat -L $B.lrat 2>&1 | tr -d "\r" | grep -E "VERIFIED|core|RAT|verification time"
  echo "lrat: $(wc -l < $B.lrat) lines, $(stat -c %s $B.lrat) bytes, sha256 $(sha256sum $B.lrat | cut -c1-64)"
  $TOOLS/lrat-check $B.cnf $B.lrat 2>&1 | grep -E "VERIFIED"
} | tee $B.cert.txt
