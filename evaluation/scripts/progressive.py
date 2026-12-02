"""Sequential bounded profiles; category checkpoints survive process interruption."""

import argparse

from resumable import COUNTS, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=["baseline", "ollama"], default="baseline")
    parser.add_argument(
        "--profiles", nargs="+", choices=COUNTS, default=["smoke", "development", "extended", "heldout"]
    )
    arguments = parser.parse_args()
    for profile in arguments.profiles:
        run(profile, arguments.provider)
