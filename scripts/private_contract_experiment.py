"""Owner-authorized private PDF experiment. No credentials or private outputs enter Git."""

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "apps/api")]

from app.extended import definitions as extended_definitions
from app.online import OnlineProvider, ProviderError, credential
from app.parsing import NativeParser
from app.registry import categories
from app.selections import ExtractionConfig, prompt, resolve, selection_schema


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporary.replace(path)


def safe_csv(path, rows):
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=sorted({k for row in rows for k in row})
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    k: "'" + str(v)
                    if str(v).lstrip().startswith(("=", "+", "-", "@"))
                    else v
                    for k, v in row.items()
                }
            )


def missing(definitions, code):
    return [
        {
            "category": d["id"],
            "status": "not_processed",
            "reason": code,
            "values": [],
            "source_verified": False,
            "requires_review": True,
        }
        for d in definitions
    ]


def execute(client, model, metadata, document, definitions, config, checkpoint):
    previous = {}
    if checkpoint.exists():
        previous = json.loads(checkpoint.read_text(encoding="utf-8"))
        if previous.get("success"):
            return {**previous,"cached":True}
        history = checkpoint.with_name(
            checkpoint.stem + "-failed-" + str(time.time_ns()) + ".json"
        )
        history.write_bytes(checkpoint.read_bytes())
    text, supplied = prompt(
        document, [d["id"] for d in definitions], config, definitions
    )
    started = time.perf_counter()
    attempts = list(previous.get("attempts", []))
    for attempt in range(3):
        try:
            answer = client.generate(
                model,
                text,
                selection_schema([d["id"] for d in definitions]),
                config.output_tokens,
                config.temperature,
                metadata["structured_output"],
                config.timeout_seconds,
            )
            event = {
                "success": True,
                **{k: v for k, v in asdict(answer).items() if k != "output"},
            }
            try:
                values = resolve(
                    document,
                    [d["id"] for d in definitions],
                    supplied,
                    answer.output,
                    client.provider + ":" + model,
                    definitions,
                )
            except ValueError:
                event.update(success=False, code="schema_validation_failed")
                attempts.append(event)
                result = {
                    "success": False,
                    "code": "schema_validation_failed",
                    "attempts": attempts,
                    "output": answer.output,
                }
                write(checkpoint, result)
                return result
            attempts.append(event)
            result = {
                "success": True,
                "results": [v.model_dump() for v in values],
                "output": answer.output,
                "attempts": attempts,
                "seconds": time.perf_counter() - started,
                "config": config.model_dump(),
                "source_blocks": len(supplied),
                "all_source_blocks": sum(len(p.blocks) for p in document.pages),
                "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
                "source_coverage": len(supplied)
                / max(1, sum(len(p.blocks) for p in document.pages)),
            }
            write(checkpoint, result)
            return result
        except ProviderError as error:
            event = {
                "success": False,
                "code": error.code,
                "status": error.status,
                "upstream_code": error.upstream_code,
                "requests": error.requests,
                "usage": error.usage,
                "seconds": getattr(error, "seconds", time.perf_counter() - started),
                "retry_after": error.retry_after,
            }
            if getattr(error, "raw_output", None):
                event["invalid_output"] = error.raw_output
            if getattr(error, "_diagnostic", None):
                event["sanitized_diagnostic"] = error._diagnostic
            attempts.append(event)
            write(
                checkpoint, {"success": False, "code": error.code, "attempts": attempts}
            )
            if error.code == "rate_limited" and attempt < 2 and error.retry_after <= 65:
                time.sleep(max(1, error.retry_after))
                continue
            return {"success": False, "code": error.code, "attempts": attempts}
    raise RuntimeError("Bounded retry loop exhausted")


def pace(event):
    """Respect actual token reset headers between sequential units, never daily retry loops."""
    if event.get("cached"):
        return
    attempts = event.get("attempts", [])
    if not attempts:
        return
    header = attempts[-1].get("rate_limit", {})
    reset = header.get("x-ratelimit-reset-tokens", "")
    remaining = header.get("x-ratelimit-remaining-tokens")
    if remaining and int(remaining) < 6000 and re.fullmatch(r"[0-9.]+s", reset):
        time.sleep(min(60, max(0, float(reset[:-1]))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--provider", choices=["gemini", "groq", "openrouter"])
    parser.add_argument("--strategy-trials", action="store_true")
    parser.add_argument("--document", choices=["contract1", "contract2"])
    args = parser.parse_args()
    run = args.run.resolve()
    private_root = (ROOT / "reports/private-contract-tests").resolve()
    if private_root not in run.parents:
        parser.error(
            "Run directory must be inside the ignored private-contract-tests directory"
        )
    smoke = json.loads((run / "provider-smoke.json").read_text(encoding="utf-8"))
    os.environ["AI_MAX_RETRIES"] = "0"
    all_comparison = (
        json.loads((run / "comparison.json").read_text(encoding="utf-8"))
        if (run / "comparison.json").exists()
        else []
    )
    configurations = (
        json.loads((run / "model-configurations.json").read_text(encoding="utf-8"))
        if (run / "model-configurations.json").exists()
        else {}
    )
    errors = (
        json.loads((run / "errors.json").read_text(encoding="utf-8"))
        if (run / "errors.json").exists()
        else []
    )
    execution = []
    for provider in (
        [args.provider] if args.provider else ["gemini", "groq", "openrouter"]
    ):
        success = next(
            (
                item
                for item in smoke.get(provider, [])
                if item.get("success") and item.get("evidence_valid")
            ),
            None,
        )
        if not success:
            errors.append(
                {"provider": provider, "code": "no_successful_eligible_smoke_model"}
            )
            continue
        model = success["model"]
        client = OnlineProvider(provider, credential(provider, "admin"))
        try:
            metadata = client.enforce_model(model, client.discover(), [], True)
            configurations[provider] = {
                "model": model,
                "metadata": metadata,
                "consent": "Owner explicitly authorized these two PDFs for this run",
                "account_free_tier_acknowledged": True,
            }
            stopped = None
            for name in (
                [args.document] if args.document else ["contract1", "contract2"]
            ):
                target = run / name / provider
                document = NativeParser().parse(
                    ROOT / (name + ".pdf"), name, name + ".pdf"
                )
                write(run / name / "canonical.json", document.model_dump())
                (run / name / "extracted-text.txt").write_text(
                    "\n\n".join(f"PAGE {p.number}\n{p.text}" for p in document.pages),
                    encoding="utf-8",
                )
                cuad, extended, checkpoints = [], [], []
                size = 12 if provider == "groq" else 41
                config = ExtractionConfig(
                    strategy="grouped" if size == 12 else "full_document",
                    context_chars=32000,
                    output_tokens=1536 if provider == "groq" else 4096,
                    group_size=12,
                )
                if args.strategy_trials and provider == "groq" and name == "contract1":
                    trials = []
                    for strategy, count in [
                        ("grouped", 8),
                        ("grouped", 12),
                        ("full_document", 41),
                        ("retrieval_grouped", 8),
                    ]:
                        trial_config = config.model_copy(
                            update={"strategy": strategy, "group_size": min(count, 12)}
                        )
                        result = execute(
                            client,
                            model,
                            metadata,
                            document,
                            categories()[:count],
                            trial_config,
                            target / "strategy-trials" / f"{strategy}-{count}.json",
                        )
                        trials.append(
                            {
                                "strategy": strategy,
                                "categories": count,
                                "success": result["success"],
                                "seconds": result.get("seconds"),
                                "source_coverage": result.get("source_coverage"),
                                "schema_valid": result["success"],
                                "evidence_failures": sum(
                                    r["status"] == "validation_failed"
                                    for r in result.get("results", [])
                                ),
                                "attempts": result.get("attempts", []),
                            }
                        )
                        print(
                            json.dumps(
                                {
                                    "phase": "strategy_trial",
                                    "provider": provider,
                                    "strategy": strategy,
                                    "categories": count,
                                    "success": result["success"],
                                    "code": result.get("code"),
                                }
                            ),
                            flush=True,
                        )
                        pace(result)
                    write(target / "strategy-comparison.json", trials)
                for kind, definitions in [
                    ("cuad", categories()),
                    ("extended", extended_definitions()),
                ]:
                    output = cuad if kind == "cuad" else extended
                    for index in range(0, len(definitions), size):
                        batch = definitions[index : index + size]
                        if stopped:
                            output.extend(missing(batch, stopped))
                            continue
                        result = execute(
                            client,
                            model,
                            metadata,
                            document,
                            batch,
                            config,
                            target / "checkpoints" / f"{kind}-{index}.json",
                        )
                        checkpoints.append(result)
                        output.extend(
                            result.get(
                                "results",
                                missing(batch, result.get("code", "provider_error")),
                            )
                        )
                        if not result["success"]:
                            errors.append(
                                {
                                    "document": name,
                                    "provider": provider,
                                    "model": model,
                                    "scope": kind,
                                    "offset": index,
                                    "code": result.get("code"),
                                }
                            )
                            if result.get("code") in {
                                "quota_exhausted",
                                "provider_authentication_failed",
                                "rate_limited",
                            }:
                                stopped = result["code"]
                        events = [
                            e for unit in checkpoints for e in unit.get("attempts", [])
                        ]
                        metrics = {
                            "provider": provider,
                            "model": model,
                            "processed_categories": sum(
                                r["status"] != "not_processed" for r in cuad
                            ),
                            "successful_requests": sum(
                                e.get("requests", 0) for e in events if e["success"]
                            ),
                            "failed_requests": sum(
                                e.get("requests", 0) for e in events if not e["success"]
                            ),
                            "input_tokens": sum(
                                e.get("usage", {}).get("input_tokens") or 0
                                for e in events
                            ),
                            "output_tokens": sum(
                                e.get("usage", {}).get("output_tokens") or 0
                                for e in events
                            ),
                            "total_tokens_reported": sum(
                                e.get("usage", {}).get("total_tokens") or 0
                                for e in events
                            ),
                            "seconds": sum(e.get("seconds", 0) for e in events),
                            "cost_reported": sum(
                                e["cost"]
                                for e in events
                                if isinstance(e.get("cost"), (int, float))
                            )
                            if any(
                                isinstance(e.get("cost"), (int, float)) for e in events
                            )
                            else None,
                            "ground_truth": "unlabelled; no precision/recall/F1 calculated",
                        }
                        write(
                            target / "results.json",
                            {
                                "provider": provider,
                                "model": model,
                                "cuad_results": cuad
                                + missing(
                                    [
                                        d
                                        for d in categories()
                                        if d["id"] not in {r["category"] for r in cuad}
                                    ],
                                    "not_yet_processed",
                                ),
                                "extended_metadata": extended,
                                "configuration": config.model_dump(),
                                "metrics": metrics,
                                "semantic_review": "Source existence is checked; category correctness and execution of signatures require separate review",
                            },
                        )
                        write(target / "metrics.json", metrics)
                        print(
                            json.dumps(
                                {
                                    "phase": name,
                                    "provider": provider,
                                    "kind": kind,
                                    "completed_fields": len(output),
                                    "success": result["success"],
                                    "code": result.get("code"),
                                }
                            ),
                            flush=True,
                        )
                        pace(result)
                write(
                    target / "evidence.json",
                    {
                        "cuad": [
                            {
                                "category": r["category"],
                                "evidence": [
                                    e for v in r["values"] for e in v["evidence"]
                                ],
                            }
                            for r in cuad
                        ],
                        "extended": [
                            {
                                "field": r["category"],
                                "evidence": [
                                    e for v in r["values"] for e in v["evidence"]
                                ],
                            }
                            for r in extended
                        ],
                    },
                )
                safe_csv(
                    target / "results.csv",
                    [
                        {
                            "schema": kind,
                            "field": r["category"],
                            "status": r["status"],
                            "raw_value": "; ".join(v["raw_value"] for v in r["values"]),
                            "normalized_value": "; ".join(
                                v["normalized_value"] for v in r["values"]
                            ),
                            "pages": "; ".join(
                                str(e["page"])
                                for v in r["values"]
                                for e in v["evidence"]
                            ),
                            "source_verified": r["source_verified"],
                        }
                        for kind, rows in [("cuad", cuad), ("extended", extended)]
                        for r in rows
                    ],
                )
                counts = {
                    status: sum(r["status"] == status for r in cuad)
                    for status in [
                        "found",
                        "not_found",
                        "ambiguous",
                        "requires_review",
                        "validation_failed",
                        "not_processed",
                    ]
                }
                all_comparison = [
                    row
                    for row in all_comparison
                    if not (row["document"] == name and row["provider"] == provider)
                ]
                all_comparison.append(
                    {
                        "document": name,
                        **metrics,
                        **counts,
                        "verified_evidence_values": sum(
                            r["source_verified"] for r in cuad
                        ),
                        "unsupported_evidence": sum(
                            r["status"] == "validation_failed" for r in cuad
                        ),
                    }
                )
                execution.extend(
                    {"document": name, "provider": provider, **event}
                    for unit in checkpoints
                    for event in unit.get("attempts", [])
                )
                write(run / "comparison.json", all_comparison)
                safe_csv(run / "comparison.csv", all_comparison)
                write(run / "errors.json", errors)
                write(run / "model-configurations.json", configurations)
                all_events = []
                for saved in run.glob("contract*/*/checkpoints/*.json"):
                    if "-failed-" in saved.name:
                        continue
                    unit = json.loads(saved.read_text(encoding="utf-8"))
                    all_events.extend(
                        {
                            "document": saved.parents[2].name,
                            "provider": saved.parents[1].name,
                            **event,
                        }
                        for event in unit.get("attempts", [])
                    )
                write(run / "execution-metrics.json", all_events)
        finally:
            client.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
