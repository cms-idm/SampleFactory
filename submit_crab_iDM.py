import json
import subprocess
import re
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("-i", "--input", required=True, help="JSON file with signal points")

# useful test controls
parser.add_argument("--test", action="store_true", help="Run runFactory.py in test mode")
parser.add_argument("--skip-confirm", action="store_true", help="Pass --skip_confirm to runFactory.py")
parser.add_argument("--one", action="store_true", help="Stop after the first submitted point")
parser.add_argument("--max-points", type=int, default=-1, help="Maximum number of points to consider")
parser.add_argument("--nevents", type=int, default=None, help="Override nevents_per_job")
parser.add_argument("--njobs", type=int, default=None, help="Override njobs")
parser.add_argument("--yes", action="store_true", help="Do not ask before each point (use with --skip-confirm for unattended submission)")
parser.add_argument("--das-premix", action="store_true", help="Pass --das_premix to runFactory.py (no pileup list needed; slower jobs)")
parser.add_argument("--no-crab", action="store_true", help="Do not pass --crab; useful for local/condor factory test")

args = parser.parse_args()

with open(args.input) as f:
    config = json.load(f)

chain = config["chain"]
prefix = config["gridpack_prefix"]
# CRAB memory per job (MB); a points file can set it, e.g. 2024 needs 8000 (4-thread DIGIPremix peaks ~5.2 GB)
memory = str(config.get("memory", 5000))

submitted = 0

for idx, p in enumerate(config["points"]):
    if args.max_points > 0 and idx >= args.max_points:
        break

    gridpack = p["gridpack"]
    fragment = p["fragment"]

    nevt = args.nevents if args.nevents is not None else p["nevents_per_job"]
    njobs = args.njobs if args.njobs is not None else p["njobs"]

    m = re.search(r"Mchi-[^_]+_dMchi-[^_]+", gridpack)
    mass = m.group(0) if m else "unknown"

    m = re.search(r"ctau-[^_.]+", fragment)
    ctau = m.group(0) if m else "ctau-unknown"

    total = nevt * njobs

    print("\n===========================================")
    print(f"point    : {idx}")
    print(f"gridpack : {gridpack}")
    print(f"mass     : {mass}")
    print(f"ctau     : {ctau}")
    print(f"events   : {total} ({nevt} x {njobs})")
    print("===========================================\n")

    cmd = [
        "./runFactory.py",
        "-c", f"data/chains/Run3/{chain}",
        "-f", f"data/fragments/{fragment}",
        "-n", str(nevt),
        "-j", str(njobs),
        "--minutes", "2750",
        "--memory", memory,
        "--nthreads", "4",
        "--gridpack", gridpack,
        "--gridpack_prefix", prefix,
    ]

    if not args.no_crab:
        cmd.append("--crab")

    if args.test:
        cmd.append("--test")

    if args.skip_confirm:
        cmd.append("--skip-confirm")

    if args.das_premix:
        cmd.append("--das_premix")

    print(" ".join(cmd))

    confirm = "y" if args.yes else input("Submit/run this point? (y/n/q): ")
    if confirm.lower() == "q":
        break
    if confirm.lower() != "y":
        continue

    # a failure stops the loop (runFactory.py exits non-zero on errors and on a failed crab submit)
    subprocess.run(cmd, check=True)
    submitted += 1

    if args.one:
        break

print(f"\nSubmitted/ran {submitted} point(s).")