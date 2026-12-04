export type DocSection = Readonly<{
  heading: string;
  paragraphs?: readonly string[];
  steps?: readonly string[];
  code?: string;
}>;
export type DocEntry = Readonly<{
  title: string;
  summary: string;
  sections: readonly DocSection[];
}>;
export const releaseNotice =
  "Offline distribution is currently being prepared. Join early access to receive installation and release information when available.";
export const docs: Readonly<Record<string, DocEntry>> = {
  introduction: {
    title: "Introduction",
    summary: "Private contract intelligence. Built to run locally.",
    sections: [
      {
        heading: "A showcase you can explore",
        paragraphs: [
          "The public website demonstrates a synthetic services agreement with precomputed findings. It accepts no contracts, performs no inference and requires no provider credentials.",
          "The intended product helps privacy-conscious teams turn contracts into structured, evidence-grounded information. People remain responsible for legal interpretation and review.",
        ],
      },
      {
        heading: "What exists today",
        paragraphs: [
          "The repository preserves FastAPI, Next.js, SQLAlchemy/PostgreSQL, local native PDF parsing, optional OCR/layout, evidence checks, immutable extraction results, append-only reviews and evaluation infrastructure.",
          "The current V3 model adapters use approved online APIs. They are unavailable from this public showcase. An offline inference package and supported model assets have not been released. The showcase is not proof that an offline engine is production-ready.",
        ],
      },
    ],
  },
  architecture: {
    title: "Architecture overview",
    summary:
      "Separate the public experience from sensitive document processing.",
    sections: [
      {
        heading: "Public showcase",
        paragraphs: [
          "Next.js renders the product pages and a deterministic client-side demonstration. Its API proxy only permits POST /api/v1/early-access. Legacy document, inference, provider and administrator requests return 410. Legacy workspace URLs redirect to the sample demo; administrator pages are unavailable.",
          "FastAPI independently enforces the same boundary by default. Production cannot disable it through SHOWCASE_ONLY=false. Only health and early-access endpoints remain available.",
        ],
      },
      {
        heading: "Intended private deployment",
        code: "Local document → Validation / segmentation → OCR / text extraction\n  → Local extraction engine → Evidence mapping → Human review → JSON / CSV",
        paragraphs: [
          "The offline extraction engine in this diagram is a release dependency, not a currently validated local model. Local parsing/OCR and reusable evidence/review components are preserved. Existing online provider adapters remain in the source tree for authorized development only.",
        ],
      },
      {
        heading: "Durable data",
        paragraphs: [
          "Production onboarding uses the existing PostgreSQL integration. A separate additive Alembic migration creates private early-access and rate-limit tables. No endpoint lists or looks up submissions.",
          "Engine jobs retain fencing and leases. Machine outputs and append-only reviews remain separate; the sample demo illustrates this distinction without using the engine database.",
        ],
      },
    ],
  },
  privacy: {
    title: "Privacy and data handling",
    summary: "A precise boundary for documents and contact information.",
    sections: [
      {
        heading: "Documents",
        paragraphs: [
          "The showcase never accepts contract uploads. The sample agreement is fictional and bundled with the frontend. Search, selection, review and export run within the browser. Sample review decisions last only for the current page session.",
          "No AI-provider requests are made by public workflows. The server blocks legacy inference paths even when called directly. Hosting providers still process ordinary web requests and infrastructure logs.",
        ],
      },
      {
        heading: "Contact information",
        paragraphs: [
          "Early-access details are sent over the same-origin API and stored in private database records. Consent version and creation time are recorded. Duplicate email addresses retain the first request and receive the same generic response.",
          "Do not send confidential contract content in messages. The privacy policy describes purpose, deletion requests and deployment considerations.",
        ],
      },
    ],
  },
  requirements: {
    title: "System requirements",
    summary:
      "Current development requirements, with offline release requirements still pending.",
    sections: [
      {
        heading: "Public website",
        paragraphs: [
          "The Next.js package uses Next.js 16 and React 19 with strict TypeScript. Use a Node.js version supported by the pinned Next.js package and the committed npm lockfile. No AI provider key is required for the showcase.",
        ],
      },
      {
        heading: "Backend development",
        paragraphs: [
          "The core API requires Python 3.12 or newer. Install the pinned core requirements. PostgreSQL is required for production onboarding; SQLite is suitable for isolated local development and tests.",
          "Optional Docling/layout and OCR dependencies are separate from core requirements. Install and verify them only for local document-processing development. OCR assets are not language-model inference weights.",
        ],
      },
      {
        heading: "Offline distribution",
        paragraphs: [
          "Supported operating systems, hardware, model sizes and installation requirements will be published with a verified release. No RAM, GPU, throughput or latency guarantees are established here.",
        ],
      },
    ],
  },
  installation: {
    title: "Offline installation",
    summary: releaseNotice,
    sections: [
      {
        heading: "Intended distribution workflow",
        steps: [
          "Obtain the official dockument.ai release package when one is published.",
          "Extract the application package into your local environment.",
          "Configure the local environment, using the release-specific instructions.",
          "Install the documented required dependencies.",
          "Configure the approved local model assets supplied or specified by that release.",
          "Start the local backend using the verified release commands.",
          "Open the local application on localhost.",
          "Process contracts within your local environment.",
        ],
        paragraphs: [
          "These steps describe the intended workflow. There is currently no published application package, supported local extraction model, Docker image or model download endpoint to link. Do not treat repository development commands as a complete offline product installer.",
        ],
      },
      {
        heading: "Current source development",
        paragraphs: [
          "The Running the application page documents commands supported by the existing repository. They start the public showcase and preserved API. They do not install a local language model.",
        ],
      },
    ],
  },
  running: {
    title: "Running the application",
    summary:
      "Commands for the current source checkout, not a promised offline installer.",
    sections: [
      {
        heading: "Core dependencies",
        code: "python -m venv .venv\n.venv/Scripts/python -m pip install -r apps/api/requirements.lock\n.venv/Scripts/python -m pip install --no-deps -e apps/api\n\n# Configure ignored root .env before database migrations.\n.venv/Scripts/python -m alembic -c apps/api/alembic.ini upgrade head",
        paragraphs: [
          "PowerShell commands run from the repository root. On POSIX use .venv/bin/python. Never point tests at a production database. Review and back up an existing database before applying migrations.",
          "The canonical local configuration is the ignored root .env. Copy only placeholders from .env.example; never commit keys. Do not transfer this file automatically to hosting.",
        ],
      },
      {
        heading: "Start the showcase",
        code: ".venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000\n\n# In a separate terminal\ncd apps/web\nnpm.cmd ci\nnpm.cmd run dev",
        paragraphs: [
          "Set APP_BASE_URL=http://127.0.0.1:3000 and BACKEND_INTERNAL_URL=http://127.0.0.1:8000 in local configuration. Open http://127.0.0.1:3000. The default SHOWCASE_ONLY=true blocks engine routes. No model worker is required for the public showcase.",
        ],
      },
      {
        heading: "Preserved engine development",
        paragraphs: [
          "Trusted local developers can explicitly set SHOWCASE_ONLY=false on the API. Existing server-side authorization still applies. The public Next.js proxy remains closed to engine traffic, and production always keeps the showcase boundary.",
          "The baseline pipeline runs without a language model; Gemini, Groq and OpenRouter adapters require explicit transmission consent and private configuration. There is no supported local LLM startup or weight download path. Historical artifacts remain preserved.",
        ],
      },
    ],
  },
  workflow: {
    title: "Document processing workflow",
    summary: "Preserve source context at every step.",
    sections: [
      {
        heading: "Validate and extract",
        paragraphs: [
          "The preserved API validates bounded PDFs and generated storage paths. Native pypdf parsing retains page provenance; optional local layout/OCR can handle sparse or scanned pages when its dependencies are installed.",
          "Segmentation and retrieval assemble category-relevant evidence. Source verification checks quotes against parsed text and rejects unsupported evidence. Never invent geometry when the parser did not produce it.",
        ],
      },
      {
        heading: "Generate, verify, review",
        paragraphs: [
          "The intended offline workflow generates structured results inside the private deployment, maps evidence and hands decisions to a human reviewer. Offline inference is a pending release component.",
          "The browser demo uses authored page regions and exact quotes. Its stage timing is illustrative; it is not a speed benchmark or a live processing trace.",
        ],
      },
    ],
  },
  fields: {
    title: "Supported contract fields",
    summary: "Official CUAD categories plus clearly labelled product metadata.",
    sections: [
      {
        heading: "CUAD registry",
        paragraphs: [
          "The canonical registry is packages/contracts/categories.json. It preserves 41 official CUAD category names and definitions, including Document Name, Parties, Agreement Date, Effective Date, Expiration Date, Governing Law, Renewal Term, Anti-Assignment, IP Ownership Assignment, Cap on Liability and Insurance.",
          "Category availability does not guarantee a correct extraction. The demo intentionally uses a small illustrative subset; confidentiality and commercial summaries are product metadata fields, not invented CUAD categories.",
        ],
      },
      {
        heading: "Explicit outcomes",
        paragraphs: [
          "Identified means the predefined sample includes supporting text. Requires review marks important conditions or exceptions. Not found means no supporting clause is authored in the sample. None of these labels is a calibrated probability.",
        ],
      },
    ],
  },
  review: {
    title: "Reviewing extracted evidence",
    summary: "Keep the finding and its source side by side.",
    sections: [
      {
        heading: "Navigate both ways",
        steps: [
          "Choose an extracted field to open its source page and highlight the supporting words.",
          "Select an evidence region on the document to activate its finding.",
          "Open Details to read the complete note, source quote and category mapping.",
          "Inspect exceptions and nearby language before making a decision.",
        ],
      },
      {
        heading: "Append a decision",
        paragraphs: [
          "In the demo, open Review, select a finding, choose Accepted or Flagged, and add a note. Each submission appends a new review. It never edits the predefined extraction.",
          "Sample reviews are browser-session illustrations and disappear on navigation or reload. Download a sample report or JSON before leaving if you wish to retain them. Real backend reviews remain separate records with server-side authorization.",
        ],
      },
    ],
  },
  exports: {
    title: "Export formats",
    summary: "Structured data with explicit evidence and review history.",
    sections: [
      {
        heading: "Sample exports",
        paragraphs: [
          "The demo exports JSON and a plain-text extraction report generated entirely in the browser. Both label the agreement synthetic and the results precomputed. JSON retains source clauses, status, category mapping and separate sample reviews.",
          "The sample report is not a legal opinion or a production analysis result. An export does not establish the completeness of a clause review.",
        ],
      },
      {
        heading: "Preserved engine exports",
        paragraphs: [
          "The backend retains JSON and CSV export implementations for authorized local use. CSV sanitization guards against spreadsheet formula injection. No public engine export endpoint is exposed by the showcase.",
        ],
      },
    ],
  },
  deployment: {
    title: "Deployment considerations",
    summary:
      "Vercel for new deployments; sensitive configuration stays server-side.",
    sections: [
      {
        heading: "Current configuration",
        paragraphs: [
          "The repository keeps its Vercel Services configuration with a Next.js frontend and a FastAPI backend binding. Vercel Services is beta. The existing ChatGPT Sites deployment is frozen and must not be modified or republished.",
          "This redesign does not deploy automatically. Review a target deployment, database migration and server-only configuration before promotion. Never transfer the local root .env automatically.",
        ],
      },
      {
        heading: "Early-access production requirements",
        paragraphs: [
          "Configure durable PostgreSQL DATABASE_URL, a strong AUTH_SECRET of at least 32 characters with at least 12 distinct characters, and an HTTPS APP_BASE_URL. Apply Alembic migration 0005 before enabling submissions. Missing durable storage or strong settings causes registration to fail closed.",
          "Use least-privilege database access and restrict the backend service. Do not put secrets in NEXT_PUBLIC variables or log form payloads. Rate limits persist in the database, including a conservative shared socket-peer limit behind the proxy. Establish retention and deletion procedures before collecting production contacts.",
        ],
      },
    ],
  },
  api: {
    title: "API reference",
    summary: "A minimal public surface, with the engine isolated.",
    sections: [
      {
        heading: "Public endpoints",
        code: 'GET  /api/v1/health           # FastAPI liveness only\nPOST /api/v1/early-access     # same-origin contact request\n\n# early-access JSON fields\nfull_name, email, organization, role, use_case, deployment,\npurpose, message, consent: true, website: ""',
        paragraphs: [
          "Early access returns 202 for a stored or duplicate request, 422 for invalid data, 403 for an untrusted origin, 413 for a body over 16 KiB, 429 when throttled and 503 when storage/configuration is unavailable. The same-origin frontend proxy permits only POST early-access.",
          "There is no public list, email lookup, contract upload, job, inference, provider or administrator endpoint. Other backend paths return 410 in showcase mode, including the OpenAPI UI.",
        ],
      },
      {
        heading: "Local engine reference",
        code: "POST /api/v1/documents\nPOST /api/v1/documents/{id}/process\nGET  /api/v1/jobs/{id}\nGET  /api/v1/documents/{id}/extractions\nPATCH /api/v1/extractions/{id}/review\nGET  /api/v1/documents/{id}/exports/{format}",
        paragraphs: [
          "These are preserved source interfaces, not public showcase features. They require explicit nonproduction engine mode and existing API/admin authorization. Consult repository schemas and tests for request contracts.",
        ],
      },
    ],
  },
  troubleshooting: {
    title: "Troubleshooting",
    summary: "Understand release boundaries and common setup errors.",
    sections: [
      {
        heading: "Analysis endpoints return 410",
        paragraphs: [
          "This is the intended public policy. The site only demonstrates predefined sample results. Public API keys, file uploads and model switching are not supported.",
        ],
      },
      {
        heading: "Registration unavailable",
        paragraphs: [
          "Verify the backend service binding, origin, private DATABASE_URL, strong AUTH_SECRET and migration status. Do not share secrets or database connection strings in issue reports. Duplicate emails preserve the original request; they cannot overwrite it.",
          "A 429 response means the durable limit was reached. Wait 15 minutes. The proxy shares a conservative socket-peer limit, so legitimate high-volume onboarding may require a reviewed trusted-client-IP design.",
        ],
      },
      {
        heading: "OCR or installation unavailable",
        paragraphs: [
          "Core native-text parsing does not require the optional OCR/layout stack. Consult the existing engineering documentation for optional dependencies. The offline language-model package is not published yet; do not substitute undocumented weight downloads or local model startup paths.",
        ],
      },
    ],
  },
  releases: {
    title: "Release information",
    summary: releaseNotice,
    sections: [
      {
        heading: "Current product status",
        paragraphs: [
          "The public product showcase and synthetic demo are separate from the extraction engine. An official offline distribution, approved inference assets, hardware requirements, signed packages and release download URLs remain release dependencies.",
          "Forms and invoices remain disabled extension interfaces. FUNSD remains isolated pending license verification. Phase 1 is not declared complete by this redesign.",
        ],
      },
      {
        heading: "Follow development",
        paragraphs: [
          "Use the GitHub repository for source history and engineering status. Join early access for installation and release information when available. No release date is promised.",
        ],
      },
    ],
  },
  evaluation: {
    title: "Performance and evaluation",
    summary:
      "Presence F1 describes clause-presence detection, not general contract accuracy.",
    sections: [
      {
        heading: "Verified results only",
        paragraphs: [
          "No verified matched comparison is available for publication yet. The public website withholds unvalidated scores and improvement claims, including owner-reported preliminary numbers.",
          "Research targets are configured separately from benchmark measurements. A target never becomes a result. When validated baseline and model scores are available, relative improvement and the absolute percentage-point difference are calculated directly from those scores.",
        ],
      },
      {
        heading: "Before a validated claim",
        paragraphs: [
          "Attach matched evaluation reports with identical documents, category sets and scoring definitions, exact model versions, configuration and split provenance. Record reviewed report references, run identifiers and verification date in the central typed performance module. Only then mark the benchmark verified; no UI changes are required.",
          "Preserve official held-out splits and derive validation exclusively from training documents. Historical private reports and checkpoints stay private; no private source content is published by this showcase.",
        ],
      },
    ],
  },
};
