# Baseline evaluation

training-derived validation subset: 3 documents, 123 category questions.

```json
{
  "presence_precision": 0.5,
  "presence_recall": 0.06976744186046512,
  "presence_f1": 0.12244897959183673,
  "positive_span_token_f1": 0.03356700983266261,
  "positive_exact_match": 0.0
}
```

Unsupported baseline categories count as empty predictions. Positive-only span metrics avoid inflated negative-label accuracy. No official test labels were used.
