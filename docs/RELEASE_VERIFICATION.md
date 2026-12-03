# Release verification —2026-12-03

Implementation [6f0a1cf](https://github.com/dansonofbass/dockument.ai/commit/6f0a1cfd3781c636e6a62718ad82fe5027ea37bf) deployedREADY as dpl_3LZeUYvHZm4qr1NdwowH48jXQuik at https://dockument-ai.vercel.app . [GitHubVerify](https://github.com/dansonofbass/dockument.ai/actions/runs/47114100008) passed both frontend and PostgreSQL backend jobs.

Genuine production synthetic-PDF BYOK tests authenticated, discovered and generated with all three providers. Each returnedHTTP200, onegenerationrequest and three source-backed found categories:

| Provider/model | Input tokens | Output tokens | Provider seconds |
|---|---:|---:|---:|
| Groq qwen/qwen3.8-27b |479|140|1.271|
| Gemini gemini-3.1-flash-lite |473|144|9.457|
| OpenRouter nvidia/nemotron-3.5-super-vl:free |517|82|1.011|

The previously rejected Groq model passed the documented eligibility gate with explicit account acknowledgement and completed real generation. These are synthetic smoke results, not accuracy or billing guarantees.

The actual production browser journey passed connection/modelselection, native PDF upload/render, consent, genuineQwengeneration, sourcepage navigation, separatehumanreview, JSONdownload, emptylocal/sessionstorage and disconnect-clearedkey. No mocks were used for this production journey. Existing production provider/auth/database environment entry IDs and update timestamps remained unchanged.

Local checks:49backendpassed/3optionalskipped on SQLite and isolatedPostgreSQL; fresh migration0004 and no-drift passed;2frontendunits;26browserjourneys/2optionalOCRskipped; Ruff,mypy28files,ESLint,TypeScript,productionbuild. Staged409sourcepaths contained0exactconfiguredsecretmatches and0confidentialpaths;Gitleaks scanned8.31MBwithnoleaks.

Live signed-in production administrator verification remains pending at the owner’s explicit request. Dedicated private workflows were exercised with the real local backend/database, not claimed as a live production login. Private contracts/predictions/reports remain outsideGitandVercelassets. ExistingChatGPTSiteunchanged.
