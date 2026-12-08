"""Clean rerun: the sealed runner, unchanged, with its output directory pointed at results/rerun-1/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_extension  # noqa: E402

run_extension.OUT = os.path.join(run_extension.PKG, "results", "rerun-1")

if __name__ == "__main__":
    run_extension.main()
