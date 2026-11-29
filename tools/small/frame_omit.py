"""Frame game: leave detectors out of the template's frame and let fo_frame move the rest.

Usage:  PYTHONPATH=python python3 tools/small/frame_omit.py NAME[,NAME...] [--seconds 900] [--seeds 1,2]
Names: upper_G outer lower_H lower_G upper_F_X upper_F_U lower_F_Y lower_F_V
       (a G detector takes its sealing vertex with it)
"""
import argparse, json, subprocess, sys, os
from durer import frame

ap = argparse.ArgumentParser()
ap.add_argument("omit")
ap.add_argument("--seconds", type=int, default=900)
ap.add_argument("--seeds", default="1")
ap.add_argument("--exponents", default="output/small/shallow/exponents.json")
args = ap.parse_args()
omit = args.omit.split(",")
p = json.load(open(args.exponents))
points, seals = frame.exponents_design(p)
seals = [s for s in seals if s[0][:-2] not in omit]
dets = [d for d in frame.TEMPLATE_DETECTORS if d[0] not in omit]
os.makedirs("build/frame", exist_ok=True)
tag = "omit_" + "+".join(omit)
path = f"build/frame/{tag}.frame"
frame.write_frame_file(points, seals, dets, path)
procs = []
for seed in args.seeds.split(","):
    log = open(f"build/frame/{tag}_s{seed}.log", "w")
    procs.append(subprocess.Popen(["cpp/fo_search/build/fo_frame", "search", path, "--seed", seed, "--seconds", str(args.seconds),
                                   "--out", "build/frame", "--tag", tag], stdout=log, stderr=subprocess.STDOUT))
for pr in procs:
    pr.wait()
for seed in args.seeds.split(","):
    lines = open(f"build/frame/{tag}_s{seed}.log").read().strip().splitlines()
    print(tag, "seed", seed, "|", lines[0], "|", lines[-1])
