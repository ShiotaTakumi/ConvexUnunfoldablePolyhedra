"""Certify the cap found by tools/small/descend.py and build its solid.

Usage:  PYTHONPATH=python python3 tools/small/certify_descend.py [--state build/gadget/descend.json]
                                   [--out output/small/shallow] [--s0-log2 128]
--state may also be a plain file of exponents (output/small/shallow/exponents.json).
"""
import argparse, json, subprocess, sys, os
sys.path.insert(0, "tools/small")
import descend
from durer import gadget

ap = argparse.ArgumentParser()
ap.add_argument("--state", default="build/gadget/descend.json")
ap.add_argument("--out", default="output/small/shallow")
ap.add_argument("--s0-log2", type=int, default=128)
args = ap.parse_args()
p = json.load(open(args.state))
p = p.get("p", p)
os.makedirs(args.out, exist_ok=True)
json.dump(p, open(f"{args.out}/exponents.json", "w"), indent=1)
b = descend.build(p)
summary = gadget.certify(b, f"{args.out}/cap71", s0_log2=args.s0_log2)
print(json.dumps(summary, indent=1))
