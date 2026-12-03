"""Custom span scoring, never represented as the official CUAD scorer or legal accuracy."""

import re
from collections import Counter


def token_f1(prediction, reference):
    left, right = re.findall(r"\w+", prediction.lower()), re.findall(r"\w+", reference.lower())
    if not left or not right:
        return float(left == right)
    return 2 * sum((Counter(left) & Counter(right)).values()) / (len(left) + len(right))


def score(predicted, gold):
    if predicted and gold:
        precision = sum(max(token_f1(p, g) for g in gold) for p in predicted) / len(predicted)
        recall = sum(max(token_f1(p, g) for p in predicted) for g in gold) / len(gold)
        overlap = 2 * precision * recall / (precision + recall) if precision + recall else 0
    else:
        overlap = float(not predicted and not gold)
    return {
        "positive": bool(gold),
        "predicted_positive": bool(predicted),
        "exact_match": float(set(predicted) == set(gold)),
        "token_f1": overlap,
    }


def summarize(rows):
    if not rows:
        return {
            "questions": 0,
            "precision": None,
            "recall": None,
            "f1": None,
            "exact_match": None,
            "positive_exact_match": None,
            "positive_token_f1": None,
            "semantic_category_correctness": None,
            "scorer": "custom-symmetric-span-v2",
            "scope": "No completed labelled categories; metrics unavailable",
        }
    tp = sum(r["positive"] and r["predicted_positive"] for r in rows)
    fp = sum(not r["positive"] and r["predicted_positive"] for r in rows)
    fn = sum(r["positive"] and not r["predicted_positive"] for r in rows)
    precision, recall = tp / (tp + fp or 1), tp / (tp + fn or 1)
    positive = [r for r in rows if r["positive"]]
    return {
        "questions": len(rows),
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall or 1),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "exact_match": sum(r["exact_match"] for r in rows) / (len(rows) or 1),
        "positive_exact_match": sum(r["exact_match"] for r in positive) / (len(positive) or 1),
        "positive_token_f1": sum(r["token_f1"] for r in positive) / (len(positive) or 1),
        "semantic_category_correctness": None,
        "scorer": "custom-symmetric-span-v2",
    }
