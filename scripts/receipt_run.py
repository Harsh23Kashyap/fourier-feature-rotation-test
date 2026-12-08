"""Run one command under prt.integrity.run_with_receipt: receipt_run.py <receipt path> <timeout s> -- <cmd...>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

receipt_path, timeout = sys.argv[1], int(sys.argv[2])
cmd = sys.argv[sys.argv.index("--") + 1:]
r = integrity.run_with_receipt(cmd, receipt_path, timeout=timeout)
print(r["returncode"], r["seconds"], "timed_out" if r["timed_out"] else "")
print(r["stderr"][-2000:])
sys.exit(0 if r["returncode"] == 0 else 1)
