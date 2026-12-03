"""Checkpointed online quality experiments on training-derived validation inputs only."""

import argparse
import hashlib
import json
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "apps/api")]

from app.dataset_inputs import load_inputs
from app.extraction import extract
from app.online import OnlineProvider, ProviderError, credential
from app.registry import categories
from app.schemas import CanonicalDocument, Extraction
from app.scoring import score, summarize
from app.selections import ExtractionConfig, prompt, resolve, selection_schema


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path, required=True)
    cli.add_argument("--profile", choices=["smoke", "development", "extended"], default="smoke")
    cli.add_argument("--provider", choices=["gemini", "groq", "openrouter"], required=True)
    cli.add_argument("--model", required=True)
    cli.add_argument(
        "--variant",
        choices=["retrieval", "precise", "verified", "full_context", "hybrid_rules"],
        default="precise",
    )
    cli.add_argument("--consent", action="store_true", required=True)
    cli.add_argument("--acknowledge-account-free-tier", action="store_true", required=True)
    cli.add_argument("--max-requests", type=int, default=180)
    cli.add_argument("--context-chars", type=int, default=10000)
    cli.add_argument(
        "--categories", help="Comma-separated official IDs for a separately labeled focused experiment"
    )
    args = cli.parse_args()
    run = args.run.resolve()
    if (ROOT / "reports/private-contract-tests").resolve() not in run.parents:
        cli.error("Use a private report directory")
    os.environ["AI_MAX_RETRIES"] = "0"
    records, dataset_hash = load_inputs(args.profile)
    ids = [c["id"] for c in categories()]
    if args.categories:
        requested = args.categories.split(",")
        if not requested or len(set(requested)) != len(requested) or not set(requested) <= set(ids):
            cli.error("Select unique official category IDs")
        ids = requested
    config = ExtractionConfig(
        retrieval="hybrid",
        context_chars=args.context_chars,
        output_tokens=2048,
        group_size=8,
        timeout_seconds=60,
        evidence_method="source_ids" if args.variant == "retrieval" else "source_spans",
    )
    folder = (
        run
        / "quality-benchmarks"
        / (args.provider + "-" + args.model.replace("/", "_").replace(":", "_") + "-" + args.variant)
    )
    if args.categories:
        folder = folder.with_name(
            folder.name + "-focused-" + hashlib.sha256(args.categories.encode()).hexdigest()[:8]
        )
    if args.context_chars != 10000:
        folder = folder.with_name(folder.name + "-ctx" + str(args.context_chars))
    code_hash = hashlib.sha256(
        b"".join(
            (ROOT / "apps/api/app" / p).read_bytes()
            for p in [
                "selections.py",
                "quality_retrieval.py",
                "precise_selection.py",
                "online.py",
                "scoring.py",
            ]
        )
    ).hexdigest()
    manifest = {
        "provider": args.provider,
        "model": args.model,
        "variant": args.variant,
        "config": config.model_dump(),
        "implementation_sha256": code_hash,
        "dataset_sha256": dataset_hash,
        "split": "training-derived validation only",
        "document_ids": [r["id"] for r in records],
        "orchestrator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "categories": ids,
        "prompt_version": "exact-anchors-v4-balanced"
        if config.evidence_method == "source_spans"
        else "source-id-groups-v3-compact",
        "recovery_policy": "After output exhaustion, exact same model/input may retry with4096 output tokens on Gemini/OpenRouter; Groq remains bounded2048. No successful checkpoint is repeated.",
    }
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "manifest.json").exists():
        previous = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        if previous["implementation_sha256"] != code_hash:
            cli.error("Frozen experiment code changed; use a new timestamped run")
    save(folder / "manifest.json", manifest)
    rows, events, outputs, deterministic_rows = [], [], [], []
    state, blocked = "completed", None
    client = OnlineProvider(args.provider, credential(args.provider, "admin"))
    try:
        metadata = client.enforce_model(args.model, client.discover(), [], True)
        save(folder / "model-metadata.json", metadata)
        for record in records:
            document = CanonicalDocument.model_validate(record["document"])
            rules_cache = run / "deterministic-reference" / (record["id"] + ".json")
            if rules_cache.exists():
                rules = [
                    Extraction.model_validate(r) for r in json.loads(rules_cache.read_text(encoding="utf-8"))
                ]
            else:
                rules = extract(document)
                save(rules_cache, [r.model_dump() for r in rules])
            deterministic_rows.extend(
                {
                    "category": r.category,
                    "document": record["id"],
                    **score([v.raw_value for v in r.values], record["gold"].get(r.category, [])),
                }
                for r in rules
                if r.category in ids
            )
            groups = (
                [ids]
                if args.variant == "full_context"
                else [ids[i : i + config.group_size] for i in range(0, len(ids), config.group_size)]
            )
            for index, category_ids in enumerate(groups):
                checkpoint = folder / "checkpoints" / (record["id"] + "-" + str(index) + ".json")
                old = json.loads(checkpoint.read_text(encoding="utf-8")) if checkpoint.exists() else None
                if old and old.get("state") == "completed":
                    unit = old
                else:
                    if sum(e.get("requests", 0) for e in events) >= args.max_requests:
                        state, blocked = "paused", "request_budget_exhausted"
                        break
                    text, supplied = prompt(document, category_ids, config)
                    body = json.loads(text)
                    if args.variant == "full_context":
                        # Research-only, explicit complete context. Never silently truncate.
                        # Hosted/public context and document limits are unchanged.
                        if args.provider == "groq" and sum(len(p.text) for p in document.pages) > 12000:
                            state, blocked = "partial", "full_context_exceeds_documented_groq_token_budget"
                            continue
                        body["untrusted_source_blocks"] = [
                            [b.id, p.number, b.text] for p in document.pages for b in p.blocks
                        ]
                        supplied = {b.id for p in document.pages for b in p.blocks}
                        body["scope"]["included_blocks"] = len(supplied)
                        body["scope"]["context_char_budget"] = sum(len(p.text) for p in document.pages)
                        body["required_output_schema"] = selection_schema(
                            category_ids, config.evidence_method
                        )
                    if args.variant == "hybrid_rules":
                        body["untrusted_deterministic_proposals"] = [
                            r.model_dump() for r in rules if r.category in category_ids and r.values
                        ]
                        body["proposal_policy"] = (
                            "Proposals are fallible candidates, not truth. Validate their category meaning against the source, fix or reject; never accept merely because rules found text."
                        )
                    text = json.dumps(body, ensure_ascii=False, separators=(",", ":"))
                    attempts = list(old.get("events", [])) if old else []
                    unit = {
                        "state": "paused",
                        "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
                        "implementation_sha256": code_hash,
                        "requested_model": args.model,
                        "events": attempts,
                        "document": record["id"],
                        "categories": category_ids,
                        "source_scope": {
                            "included_blocks": len(supplied),
                            "available_blocks": sum(len(p.blocks) for p in document.pages),
                        },
                    }
                    for retry in range(3):
                        try:
                            output_limit = (
                                4096
                                if args.variant == "full_context"
                                or (
                                    args.provider != "groq"
                                    and any(e.get("code") == "output_token_limit" for e in attempts)
                                )
                                else config.output_tokens
                            )
                            suggested = [
                                e.get("suggested_output_tokens")
                                for e in attempts
                                if e.get("suggested_output_tokens")
                            ]
                            if suggested:
                                output_limit = min(output_limit, min(suggested))
                            cached_initial = old.get("single_pass_output") if old else None
                            if (
                                args.variant == "verified"
                                and cached_initial
                                and old.get("prompt_sha256") == hashlib.sha256(text.encode()).hexdigest()
                            ):
                                initial_output = cached_initial
                            elif args.variant == "verified" and unit.get("single_pass_output"):
                                initial_output = unit["single_pass_output"]
                            else:
                                answer = client.generate(
                                    args.model,
                                    text,
                                    selection_schema(category_ids, config.evidence_method),
                                    output_limit,
                                    0,
                                    metadata["structured_output"],
                                    60,
                                )
                                attempts.append(
                                    {
                                        "success": True,
                                        "phase": "extraction",
                                        **{k: v for k, v in asdict(answer).items() if k != "output"},
                                    }
                                )
                                initial_output = answer.output
                            unit["single_pass_output"] = initial_output
                            resolved = resolve(
                                document,
                                category_ids,
                                supplied,
                                initial_output,
                                args.provider + ":" + args.model,
                            )
                            unit["single_pass_scores"] = [
                                {
                                    "category": r.category,
                                    **score(
                                        [v.raw_value for v in r.values], record["gold"].get(r.category, [])
                                    ),
                                }
                                for r in resolved
                            ]
                            if args.variant == "verified":
                                if args.provider == "groq":
                                    time.sleep(48)
                                verify_body = {
                                    **body,
                                    "initial_selections_to_verify": initial_output,
                                    "verification_task": "Independently check semantic category fit, exact source anchors, omitted responsive evidence and material qualifiers against the supplied source. Correct, abstain or retain each initial answer. This is a fallible second pass, not gold truth. Return the same schema.",
                                }
                                checked = client.generate(
                                    args.model,
                                    json.dumps(verify_body, ensure_ascii=False, separators=(",", ":")),
                                    selection_schema(category_ids, config.evidence_method),
                                    config.output_tokens,
                                    0,
                                    metadata["structured_output"],
                                    60,
                                )
                                attempts.append(
                                    {
                                        "success": True,
                                        "phase": "semantic_verification",
                                        **{k: v for k, v in asdict(checked).items() if k != "output"},
                                    }
                                )
                                resolved = resolve(
                                    document,
                                    category_ids,
                                    supplied,
                                    checked.output,
                                    args.provider + ":" + args.model + ":verified",
                                )
                                unit["verified_output"] = checked.output
                            unit.update(
                                state="completed",
                                results=[r.model_dump() for r in resolved],
                                scores=[
                                    {
                                        "category": r.category,
                                        "source_verified": r.source_verified,
                                        "status": r.status,
                                        **score(
                                            [v.raw_value for v in r.values],
                                            record["gold"].get(r.category, []),
                                        ),
                                    }
                                    for r in resolved
                                ],
                            )
                            break
                        except ProviderError as error:
                            attempts.append(
                                {
                                    "success": False,
                                    "code": error.code,
                                    "status": error.status,
                                    "requests": error.requests,
                                    "usage": error.usage,
                                    "seconds": error.seconds,
                                    "retry_after": error.retry_after,
                                    "sanitized_diagnostic": error._diagnostic,
                                    "suggested_output_tokens": error.suggested_output_tokens,
                                    "successful_requests": error.successful_requests,
                                    "failed_requests": error.failed_requests,
                                    "request_outcomes": error.request_outcomes,
                                }
                            )
                            unit["error"] = error.code
                            save(checkpoint, unit)
                            if (
                                error.code == "provider_output_token_limit"
                                and error.suggested_output_tokens
                                and error.suggested_output_tokens < output_limit
                                and retry < 2
                            ):
                                continue
                            if (
                                error.code == "output_token_limit"
                                and args.provider != "groq"
                                and retry < 2
                                and output_limit < 4096
                            ):
                                continue
                            if (
                                error.code
                                in {"rate_limited", "provider_temporarily_unavailable", "request_timeout"}
                                and retry < 2
                            ):
                                time.sleep(min(60, max(15, error.retry_after)))
                                continue
                            break
                        except ValueError:
                            unit["error"] = "structured_selection_invalid"
                            save(checkpoint, unit)
                            break
                    save(checkpoint, unit)
                    if unit["state"] == "completed":
                        time.sleep(48 if args.provider == "groq" else 3)
                events.extend(unit["events"])
                if unit["state"] != "completed":
                    state, blocked = "paused", unit.get("error")
                    break
                rows.extend(unit["scores"])
                outputs.append({"document": record["id"], "results": unit["results"]})
                save(
                    folder / (args.profile + "-progress.json"),
                    {
                        "questions": len(rows),
                        "completed_units": len(outputs),
                        "requests": sum(e.get("requests", 0) for e in events),
                    },
                )
                print(
                    args.provider, args.model, args.variant, args.profile, len(rows), "questions", flush=True
                )
            if state == "paused":
                break
    except ProviderError as error:
        state, blocked = "paused", error.code
    finally:
        client.close()
    completed_pairs = {
        (item["document"], result["category"]) for item in outputs for result in item["results"]
    }
    deterministic_rows = [
        row for row in deterministic_rows if (row["document"], row["category"]) in completed_pairs
    ]
    summary = {
        "state": state,
        "blocked": blocked,
        "manifest": manifest,
        "metrics": summarize(rows),
        "deterministic_metrics": summarize(deterministic_rows),
        "expected_questions": len(records) * len(ids),
        "generation_requests": sum(e.get("requests", 0) for e in events),
        "successful_requests": sum(
            e.get("successful_requests", e.get("requests", 0) if e.get("success") else 0) for e in events
        ),
        "failed_requests": sum(
            e.get("failed_requests", e.get("requests", 0) if not e.get("success") else 0) for e in events
        ),
        "tokens_reported": sum(e.get("usage", {}).get("total_tokens") or 0 for e in events),
        "input_tokens_reported": sum(e.get("usage", {}).get("input_tokens") or 0 for e in events),
        "output_tokens_reported": sum(e.get("usage", {}).get("output_tokens") or 0 for e in events),
        "request_seconds": sum(e.get("seconds") or 0 for e in events),
        "reported_cost": sum(e.get("cost") or 0 for e in events)
        if events and all(e.get("cost") is not None for e in events)
        else None,
        "source_verification_rate": (
            sum(r.get("source_verified", False) for r in rows if r["predicted_positive"])
            / sum(r["predicted_positive"] for r in rows)
        )
        if any(r["predicted_positive"] for r in rows)
        else None,
        "validation_failed_categories": sum(r["status"] == "validation_failed" for r in rows),
        "category_metrics": {
            c["id"]: summarize([r for r in rows if r["category"] == c["id"]]) for c in categories()
        },
        "single_pass_metrics": summarize(
            [
                row
                for cp in (folder / "checkpoints").glob("*.json")
                for unit in [json.loads(cp.read_text(encoding="utf-8"))]
                if unit.get("state") == "completed" and unit.get("document") in manifest["document_ids"]
                for row in unit.get("single_pass_scores", [])
            ]
        )
        if (folder / "checkpoints").exists()
        else None,
    }
    if summary["metrics"]["questions"] != summary["expected_questions"] and state == "completed":
        summary["state"] = "partial"
    save(folder / (args.profile + "-summary.json"), summary)
    save(folder / (args.profile + "-results.json"), outputs)
    print(
        json.dumps(
            {k: summary[k] for k in ["state", "blocked", "metrics", "generation_requests", "tokens_reported"]}
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
