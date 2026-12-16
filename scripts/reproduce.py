"""Run the synthetic study in a fresh directory. No empirical entry point."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("quick", "full"))
    parser.add_argument("--parent", type=Path, default=ROOT / "results/ai_loss_e2/checks")
    args = parser.parse_args()
    args.parent.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix=args.profile + "-", dir=args.parent.resolve()))
    print(f"Run directory: {run}", flush=True)

    def execute(*command):
        subprocess.run([sys.executable, *command], cwd=ROOT, check=True)

    cli = ["-m", "src.ai_loss_e2_cli", "--output", str(run), "--seed", "42", "--mode"]
    execute(*cli, "fixture")
    options = [] if args.profile == "full" else [
        "--participants", "100,500", "--replicates", "1000",
        "--warmup-runs", "1", "--measured-runs", "4",
    ]
    execute(*cli, "benchmark", *options)
    execute("scripts/build_stage5_artifacts.py", "--run-dir", str(run))
    execute("scripts/verify_bootstrap.py", args.profile, str(run))


if __name__ == "__main__":
    main()
