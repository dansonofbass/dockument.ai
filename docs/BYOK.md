# Public BYOK workflow

1. Open `/documents`. Select Gemini, Groq or OpenRouter and enter your own masked key. Connect explicitly to authenticate and discover models.
2. Choose an exact model. The server enforces free-only policy; unknown pricing is blocked without owner review. A model appearing in a catalog does not establish free eligibility for your account.
3. Select a native PDF. Selection alone sends nothing. **Upload and read PDF text** sends the file to this application transiently, without AI transmission. Limits: 3 MiB, 20 pages, 100,000 canonical characters. Scans/sparse pages are rejected with the self-hosted OCR limitation.
4. Select official CUAD categories and review the named provider/model and privacy links. Consent authorizes bounded text excerpts and definitions to that provider; the PDF bytes are not sent to it. A separate acknowledgement covers account free-tier/billing terms.
5. Extract sequential groups of up to eight categories. Stop prevents new requests and aborts the browser wait; a submitted request may still consume quota. Completed batches remain visible if later batches fail.
6. Follow page evidence in the PDF canvas, append accept/reject/edit/missing reviews, and explicitly download JSON or formula-safe CSV. Machine outputs remain unchanged.

The key is held only in page memory, sent over HTTPS through the bounded server endpoint to the fixed official API, and never saved in databases, files, analytics or browser storage. Disconnect clears it. Refresh clears transient documents/results/reviews. There is no server administrator fallback, even if an owner key is configured. Application and provider infrastructure still handle in-flight requests; review the selected provider’s terms before confidential use.
