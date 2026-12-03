"""Same three training-derived CUAD inputs, shared durable engine, genuine calls only."""

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "apps/api")]

from app import benchmarks
from app.online import ProviderError
from app.selections import ExtractionConfig


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--consent", action="store_true", required=True)
    parser.add_argument(
        "--acknowledge-account-free-tier", action="store_true", required=True
    )
    parser.add_argument("--provider", choices=["gemini", "groq", "openrouter"])
    parser.add_argument("--new-cohort", action="store_true")
    args = parser.parse_args()
    run = args.run.resolve()
    if (ROOT / "reports/private-contract-tests").resolve() not in run.parents:
        parser.error("Use the private experiment directory")
    models = json.loads((run / "model-configurations.json").read_text(encoding="utf-8"))
    folder = run / "cuad-benchmarks"
    folder.mkdir(exist_ok=True)
    if args.new_cohort and (folder / "run-ids.json").exists():
        history = folder / ("previous-" + str(time.time_ns()))
        history.mkdir()
        for previous in folder.glob("*.json"):
            previous.replace(history / previous.name)
    ids = (
        json.loads((folder / "run-ids.json").read_text())
        if (folder / "run-ids.json").exists()
        else {}
    )
    os.environ["AI_MAX_RETRIES"] = "0"
    for provider in (
        [args.provider] if args.provider else ["gemini", "groq", "openrouter"]
    ):
        try:
            if provider not in models:
                continue
            if provider not in ids:
                created = benchmarks.create(
                    benchmarks.BenchmarkCreate(
                        name="Controlled three-contract online validation",
                        profile="smoke",
                        models=[
                            {"provider": provider, "model": models[provider]["model"]}
                        ],
                        extraction=ExtractionConfig(
                            strategy="retrieval_grouped",
                            retrieval="bm25",
                            context_chars=6000,
                            group_size=12,
                            output_tokens=1536,
                            temperature=0,
                        ),
                        max_requests=60,
                        max_tokens=1000000,
                        consent=True,
                        free_tier_acknowledged=True,
                    )
                )
                ids[provider] = created["id"]
                save(folder / "run-ids.json", ids)
            identifier = ids[provider]
            current = benchmarks.details(identifier)
            known = {t["id"] for t in current["tasks"] if t["state"] == "completed"}
            if current["state"] != "completed":
                benchmarks.control(identifier, "resume")
                transient = 0
                for _ in range(30):
                    try:
                        current = benchmarks.step(identifier)
                    except ValueError as error:
                        if "Another administrator unit" in str(error):
                            time.sleep(2)
                            continue
                        raise
                    save(
                        folder / (provider + ".json"),
                        {
                            k: current[k]
                            for k in [
                                "id",
                                "state",
                                "configuration",
                                "config_hash",
                                "metrics",
                                "progress",
                                "budgets",
                                "last_error",
                            ]
                        },
                    )
                    print(
                        json.dumps(
                            {
                                "provider": provider,
                                "scope": "CUAD validation smoke",
                                "state": current["state"],
                                "completed_units": current["progress"][
                                    "completed_tasks"
                                ],
                                "completed_categories": current["progress"][
                                    "completed_categories"
                                ],
                                "requests": current["progress"]["generation_requests"],
                                "last_error": current["last_error"],
                            }
                        ),
                        flush=True,
                    )
                    if current["state"] == "completed":
                        break
                    if (
                        current["state"] == "paused"
                        and current["last_error"]
                        in {"rate_limited", "provider_temporarily_unavailable"}
                        and transient < 2
                    ):
                        transient += 1
                        time.sleep(60)
                        benchmarks.control(identifier, "resume")
                        continue
                    if current["state"] not in {"queued", "running"}:
                        break
                    newly = [
                        t
                        for t in current["tasks"]
                        if t["state"] == "completed" and t["id"] not in known
                    ]
                    known.update(t["id"] for t in newly)
                    for task in newly:
                        header = (task["result"].get("generation") or {}).get(
                            "rate_limit", {}
                        )
                        remaining = header.get("x-ratelimit-remaining-tokens")
                        reset = header.get("x-ratelimit-reset-tokens", "")
                        if remaining and int(remaining) < 5000:
                            match = re.fullmatch(r"(?:(\d+)m)?([0-9.]+)s", reset)
                            if match:
                                time.sleep(
                                    min(65, int(match[1] or 0) * 60 + float(match[2]))
                                )
            save(
                folder / (provider + ".json"),
                {
                    k: current[k]
                    for k in [
                        "id",
                        "state",
                        "configuration",
                        "config_hash",
                        "metrics",
                        "progress",
                        "budgets",
                        "last_error",
                    ]
                },
            )
        except ProviderError as error:
            save(
                folder / (provider + "-blocked.json"),
                {
                    "code": error.code,
                    "status": error.status,
                    "retry_after": error.retry_after,
                },
            )
            print(
                json.dumps(
                    {"provider": provider, "state": "blocked", "code": error.code}
                ),
                flush=True,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
