"""Run the same durable bounded engine as the private console, on local data."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "apps/api")]

from app import benchmarks
from app.online import ProviderError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configuration", type=Path, nargs="?")
    parser.add_argument("--resume", help="Existing durable run UUID")
    parser.add_argument("--max-units", type=int, default=1)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.max_units <= 1000:
        parser.error("max-units must be between 1 and 1000")
    if args.resume:
        identifier = args.resume
    elif args.configuration:
        configuration = benchmarks.BenchmarkCreate.model_validate_json(
            args.configuration.read_text(encoding="utf-8")
        )
        identifier = benchmarks.create(configuration)["id"]
    else:
        parser.error("Supply a configuration JSON or --resume UUID")
    try:
        benchmarks.control(identifier, "resume")
        for _ in range(args.max_units):
            result = benchmarks.step(identifier)
            print(
                json.dumps(
                    {
                        "id": identifier,
                        "state": result["state"],
                        "progress": result.get("progress"),
                    }
                )
            )
            if result["state"] not in {"running", "queued"}:
                break
        else:
            benchmarks.control(identifier, "pause")
        if args.output:
            result = benchmarks.details(identifier)
            args.output.write_text(
                json.dumps(
                    {
                        k: result[k]
                        for k in [
                            "id",
                            "state",
                            "configuration",
                            "config_hash",
                            "metrics",
                            "progress",
                        ]
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
    except ProviderError as exc:
        print("Provider blocked: " + exc.code, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
