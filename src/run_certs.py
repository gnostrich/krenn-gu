#!/usr/bin/env python3
"""Certification driver: W workers; an O_EXCL lock file per case prevents duplicate work across drivers.
Usage: python3 src/run_certs.py W idx,idx,...   (every 10th class also gets LRAT + lrat-check)
Then run compile_results.py to rebuild certs/table.md."""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
W = int(sys.argv[1]); idxs = [int(x) for x in sys.argv[2].split(',')]
def job(i):
    if os.path.exists(f'certs/case{i:03d}.result.json'): return
    try:
        os.close(os.open(f'certs/case{i:03d}.lock', os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        return
    args = ['nice', sys.executable, 'src/cert_case.py', str(i)] + (['--lrat'] if i % 10 == 0 else [])
    with open(f'certs/case{i:03d}.out', 'w') as f:
        subprocess.run(args, stdout=f, stderr=subprocess.STDOUT)
with ThreadPoolExecutor(W) as ex: list(ex.map(job, idxs))
