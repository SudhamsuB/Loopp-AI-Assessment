# ResolveAI — customer support agent

An end-to-end portfolio prototype for grounded SaaS support, controlled tool execution, text and browser voice, and inspectable SSE events. All accounts, prices, contracts and actions are fictional. No real billing happens.

## Run locally (Windows PowerShell)

Install Python 3.12+ and Node 22. From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
$env:DEMO_SECRET = 'replace-with-your-random-local-secret'
# Optional: $env:OPENAI_API_KEY = 'your-key'
python -m uvicorn backend.main:app --reload --port 8000
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Visit http://localhost:3000. Backend interactive API docs: http://localhost:8000/docs. On macOS/Linux activate with `source .venv/bin/activate` and use `export NAME=value` for variables. The backend reads environment variables, not `.env` automatically; use `uvicorn ... --env-file .env` if desired. For Docker with actual pgvector, copy `.env.example` to `.env`, replace the demo secret, then run `docker compose up --build`. Open the same URL. The browser-only speech mode works best in Chrome/Edge, with microphone permissions, speech service access and HTTPS or localhost.

## Demo scenarios

1. Create a Professional demo session. Ask “What features are in Professional?” Inspect evidence and trace events.
2. Ask “Upgrade my subscription to Enterprise”. Watch identity, subscription, contract and retrieval steps. Confirm using the card or say “yes” in voice mode. The simulated plan changes persist and repeated approval is idempotent.
3. Create Enterprise persona and ask to cancel. Contract restrictions block the action and create a ticket.
4. Select each failure injection and request an upgrade. The agent fails closed, creates a ticket and does not mutate the subscription.
5. Switch to voice, speak a question, interrupt spoken output with a new request. Browser refresh restores messages and pending action. Stop cancels pending work, not completed actions.

## Architecture

```mermaid
flowchart TD
 UI[Next.js chat and browser speech] -->|HTTP and SSE| API[FastAPI]
 API --> AG[Bounded state machine]
 AG --> DB[(SQLite session and business records)]
 AG --> RET[Hybrid retrieval]
 RET --> PG[(Optional pgvector)]
 RET --> DOC[Policy sections]
 RET --> LLM[Optional OpenAI embeddings and evidence selection]
 AG --> ACT[Approval and transactional action]
 ACT --> DB
 AG --> TRACE[Persisted event log]
 TRACE --> UI
```

### Retrieval and grounding

12 authored policy sections have IDs, titles and tier metadata. Keep short sections intact; long sections use 450-word windows and 60-word overlap (word-based, not tokenizer-based). Filter by trusted session tier before retrieval; rank using lexical overlap plus cosine similarity and an explicit plan-question preference. The default offline mode uses deterministic hashed bag-of-words vectors, not neural semantic embeddings. With OPENAI_API_KEY, the backend uses OpenAI embeddings and exact evidence sentence selection via the Responses API. With DATABASE_URL, vectors are stored and scored in PostgreSQL/pgvector; otherwise cosine scoring is in process. The small demo re-embeds/upserts the allowed corpus per request; production should pre-index versioned embeddings and cache them. Exact evidence validation rejects invented sentences but does not guarantee that selected evidence is sufficient or relevant; low retrieval coverage and out-of-scope questions escalate. This is not a calibrated confidence model. No reranker or MCP server is implemented.

### State and tools

Custom state machine rather than LangGraph. Signed demo session tokens map to synthetic account rows; this is not production identity verification. Lookup steps read trusted session fields from SQLite. Eligibility is deterministic, and explicit confirmation is required before a transactional write. Approval IDs prevent repeated writes. Ticket creation is simulated. Chat and voice share the same application session. The frontend routes simple spoken approval phrases to the same approval endpoint. Routing is rule-based, not unrestricted autonomous LLM tool planning. SSE streams step events; final answer is delivered as one verified block rather than token-by-token. Trace events include durations, sources and response token usage when available. Cost is estimated only when rates are configured; embedding charges and browser speech costs are excluded.

### Voice and resilience

Browser SpeechRecognition provides interim and final transcripts; SpeechSynthesis reads answers. Web Audio draws the actual microphone waveform. Speech-start attempts to cancel ongoing speech/work. Browser-dependent speech detection, echo and recognition can affect interruption; this is not native full-duplex WebRTC or OpenAI Realtime. No raw audio is stored by this application, but browser speech providers may process audio. Voice quality and latency require manual testing. Retry is bounded for transient OpenAI errors; failure injection demonstrates escalation. The API supports cancellation, persistent history, isolated session tokens, and transactional approvals. Public production deployments still require rate limiting, real authentication, quotas, secret rotation, retention controls and hardened authorization. Do not expose an unrestricted API-key-backed demo to the public.

## Tests

```bash
pip install pytest
python -m pytest -q tests
```

See `docs/test-results.txt` for the actual offline backend run and `docs/demo-script.md` for recording. CI is configured to run backend tests and frontend build after push. Frontend dependencies, PostgreSQL and external AI/voice services were not available for local verification. See `docs/deployment.md` for hosting steps.
