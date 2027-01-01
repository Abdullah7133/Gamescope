# GameScope — Deployment and Troubleshooting Guide

## 1. Scope and ownership

This guide describes the GameScope deployment workflow documented by the project: Vercel for the React frontend, Railway for the FastAPI backend, Supabase Storage for private data/model artifacts, and optional Google Gemini for hosted retrieval and generation.

It also covers native Windows and Docker development, deployment verification, restart behavior and operational failures. It is a documentation contribution, not a deployment or a change to production settings.

| Resource | Documented public location |
|---|---|
| Repository | [GameScope on GitHub](https://github.com/Abdullah7133/Gamescope) |
| Frontend | [GameScope dashboard](https://gamescope-seven.vercel.app/) |
| Backend | [GameScope Railway API](https://gamescope-production-ef3b9087.up.railway.app) (from the existing hosted RAG guide) |

The addresses above come from the project documentation. Current account settings, production branch, private storage objects, provider access, billing and deployed availability were not independently verified for this contribution. The repository owner should approve all production changes. Do not create duplicate hosting services merely to complete documentation.

## 2. Hosting architecture and responsibilities

```mermaid
flowchart LR
    F["Vercel: React / Vite static build"] -->|HTML / JavaScript / CSS| B["Browser running React"]
    B -->|HTTPS JSON API| R["Railway: FastAPI container"]
    S["Supabase private Storage"] -->|Signed HTTPS URLs + pinned digests| START["Container startup / artifact provisioning"]
    START --> DATA["Cleaned CSV"]
    START --> MODEL["Trusted Joblib model"]
    DATA --> R
    MODEL --> R
    R --> ANA["Pandas analytics and model inference"]
    R --> RAG["LangChain / FAISS assistant"]
    KB["Markdown source notes"] --> RAG
    RAG -->|Only configured evidence / general questions| G["Optional Gemini API"]
```

| Component | Responsibility | Not responsible for |
|---|---|---|
| Vercel | Serve built frontend and preview deployments | Running Python analytics, storing secret provider keys or hosting model binaries |
| Railway | Run FastAPI, verify/download artifacts, compute analytics and inference, orchestrate RAG | Serving private credentials to browsers |
| Supabase Storage | Store permitted, trusted CSV and model artifacts privately | Executing the prediction model or enforcing application-level API authentication |
| Gemini | Optional text embeddings and grounded answer generation | Computing the dataset totals or serving the Random Forest model |
| GitHub | Source versioning, review and approved deployment history | Publishing raw data, trained binaries or credentials |

See the [system architecture](architecture.md), [API reference](api.md) and [data and model guide](data-and-model.md) for implementation details.

## 3. Prepare artifacts before deployment

### 3.1 Prerequisites

Use an approved Git revision, compatible Python and Node environments, the original Kaggle dataset, the cleaned artifact and the trained model bundle. Only an authorized operator should manage the hosting and storage accounts.

The data/model files are not included in Git. If missing, reproduce them using [Notebook 02](../notebooks/02_data_cleaning.ipynb) and [Notebook 04](../notebooks/04_machine_learning.ipynb), following the [Windows setup guide](application_setup.md).

| Artifact | Local path |
|---|---|
| Cleaned dataset | `data/processed/cleaned_video_games.csv` |
| Exported model and fitted preprocessor | `backend/ml/game_sales_model.joblib` |

### 3.2 Dependency compatibility

The backend Dockerfile uses Python 3.12 slim, installs the API requirements and has build arguments for scikit-learn, NumPy, Pandas, SciPy and Joblib. Use the exact compatible versions from the environment that exported the model, not guessed versions.

From the project root in the activated training virtual environment (Windows CMD):

```cmd
python -c "import sklearn,numpy,pandas,scipy,joblib; print(sklearn.__version__,numpy.__version__,pandas.__version__,scipy.__version__,joblib.__version__)"
```

Compare these with the Dockerfile defaults and set the appropriate build arguments or reproduce the artifact in a compatible environment. Suitable Linux wheels must exist for the chosen versions. The prediction code explicitly rejects an incompatible saved scikit-learn version.

Never load an untrusted Joblib file: deserialization can execute code. A checksum proves byte equality with the pinned artifact, not that an arbitrary model is safe.

### 3.3 Calculate integrity digests

Run from the repository root:

```cmd
certutil -hashfile data\processed\cleaned_video_games.csv SHA256
```

```cmd
certutil -hashfile backend\ml\game_sales_model.joblib SHA256
```

Record the 64 hexadecimal characters for each file in the authorized operator's private deployment configuration. Digest values must correspond to the exact uploaded bytes. Do not reuse a digest from a different artifact version.

## 4. Supabase private artifact storage

Supabase private buckets support time-limited signed download URLs. See the [official Storage serving guide](https://supabase.com/docs/guides/storage/serving/downloads) and [access control documentation](https://supabase.com/docs/guides/storage/security/access-control).

### 4.1 Provision and store

1. Confirm that the dataset's terms and project approval permit the intended storage and API usage.
2. In the owner-managed Supabase project, use a private bucket with appropriately restricted access. Do not make the bucket public to avoid authentication issues.
3. Upload the exact cleaned CSV and trusted Joblib export from section 3.
4. Generate authorized signed download URLs for those objects with suitable expiry for the planned demo/deployment, using the dashboard if available or the documented Storage signing API.
5. Record the URL/digest pairs temporarily in the Railway backend Variables configuration, not in Git, frontend variables, chat or screenshots.
6. Ensure each download returns HTTP 200 and the original bytes directly over HTTPS. An interactive login page, redirection, or transformed/incorrect file will not work with the current startup implementation.

No actual bucket names, storage tokens, signed URLs, service keys or digests are included in this guide.

### 4.2 What the backend actually does

The container entry point `backend/app/start.py` runs before Uvicorn starts. For each artifact type (DATA and MODEL):

1. Read its configured download URL and SHA-256 digest.
2. If both are absent, leave existing local files untouched.
3. Otherwise require an HTTPS URL with a hostname and a valid full SHA-256 string.
4. Download into a temporary file in the destination directory (streamed in chunks, 90-second HTTP client timeout, no redirects).
5. Require HTTP 200; compute SHA-256 while streaming.
6. Compare the computed digest with the configured digest, then replace the destination file only if they match.
7. Clean up temporary files, even after failure.

Both provisioning steps must finish before the server starts listening. This code uses ordinary HTTP downloads; it does not use a Supabase SDK, service-role credential or automatic signed-link renewal. When using local read-only volume mounts, leave remote provision variables unset.

### 4.3 Signed URL expiry

A signed URL grants temporary access to a private object. Store it like a credential. If a link expires while an already-running process has downloaded its artifacts, the existing local files may continue to serve until the next invocation of the entry point. A new container or restart that runs the entry point again needs valid URL/digest pairs.

To recover:

1. Identify the failing artifact from the backend startup log without exposing the URL.
2. Have the owner generate a fresh signed URL for the same permitted private object.
3. If its bytes are unchanged, keep its current pinned digest; if replaced, recompute the digest from the trusted new artifact.
4. Update only the corresponding Railway variables and deploy the approved configuration again.
5. Verify readiness and a prediction before sharing the dashboard.

Supabase usage limits and URL expiry are account/configuration dependent. This repository does not automatically rotate signed URLs. Long-lived public links or broadly shared service credentials are not a suitable workaround.

## 5. Railway backend deployment

### 5.1 Service setup

The existing hosted RAG notes identify Railway as the backend host. Use the existing project if it is accessible and approved.

| Setting | Intended configuration for this repository |
|---|---|
| Source | GameScope repository, owner-approved revision/branch |
| Root/build context | Repository root (not the backend subdirectory) |
| Dockerfile | `backend/Dockerfile` |
| Custom Dockerfile selector | `RAILWAY_DOCKERFILE_PATH` (when needed) |
| Startup | Keep the Dockerfile entry point: `python -m backend.app.start` |
| Listening interface | 0.0.0.0, using injected PORT (default 8000 in code) |
| Health check | `/api/ready` recommended for artifact/model readiness |
| Networking | Public HTTPS backend origin for approved frontend |

The Dockerfile copies API requirements, Python modules, knowledge notes and selected data documentation using repository-root-relative paths. Using only the backend directory as context would omit required files. Railway supports a custom Dockerfile path; confirm the detected Dockerfile in build logs ([official Dockerfile reference](https://docs.railway.com/builds/dockerfiles)).

### 5.2 Configure and deploy

1. Connect the approved source revision to the Railway service.
2. Check Dockerfile selection and compatible build arguments. Do not override the start command with bare Uvicorn in remote-artifact mode, because that skips `start.py` provisioning.
3. Configure both artifact URL/digest pairs, the permitted frontend origins and the desired assistant configuration using the names in section 7.
4. Confirm the service exposes the port used by the application. The container uses the injected `PORT` value with a local default of 8000.
5. Deploy with owner approval. Inspect build logs and startup logs; provisioning must finish before API startup.
6. Configure or check the public HTTPS domain and readiness path. See [Railway health checks](https://docs.railway.com/deployments/healthchecks).
7. Verify `/api/health`, `/api/ready` and a real prediction before testing frontend integration.

### 5.3 Health and readiness are different

| Endpoint | What it confirms | What it does not confirm |
|---|---|---|
| `GET /api/health` | Service is responding; CSV/model presence flags; RAG provider configuration | Artifact validity, actual inference or provider connectivity |
| `GET /api/ready` | Cleaned data is readable and nonempty; trusted model loads; demonstration inference succeeds | Accuracy of every estimate or generated assistant answers |
| `POST /api/assistant` | Actual returned answer mode and sources | Validity of all claims simply because HTTP 200 was returned |

Readiness can return HTTP 503 when a required artifact is unavailable or incompatible. A successful HTTP health check is necessary but not sufficient for the complete classroom demo.

## 6. Vercel frontend deployment

### 6.1 Build settings

| Setting | Intended configuration |
|---|---|
| Source | Owner-approved GameScope Git revision |
| Framework preset | Vite |
| Root directory | `frontend` |
| Install command | `npm ci` |
| Build command | `npm run build` |
| Output directory | `dist` |
| Frontend environment variable | `VITE_API_BASE_URL` |

These settings match the repository's frontend workflow. Vercel builds from the selected project root; consult [Vercel build configuration](https://vercel.com/docs/builds/configure-a-build) and [environment variables](https://vercel.com/docs/environment-variables).

### 6.2 Connect the backend

1. Obtain the owner's approved public HTTPS Railway origin.
2. Set the frontend API base variable to that origin, without a path suffix such as /api or a trailing slash.
3. In Railway, configure the exact intended frontend origin(s), including protocol, host and any required port, in the CORS variable. The code accepts comma-separated origins.
4. Build/redeploy the frontend after changing its environment variable; Vite embeds frontend environment values at build time.
5. Apply authorized backend variable changes and verify the frontend requests reach the intended API.
6. Review a Vercel preview separately from production. A preview domain may require its own explicit CORS origin; do not disable the policy just to make previews work.

The native Vite development server proxies relative /api requests to local FastAPI. That proxy is not part of the static production deployment; hosted React needs the correct backend origin.

**Security:** Vite exposes its VITE-prefixed variables to client-side code. Only the public API origin belongs there. Never put provider secrets, signed storage URLs or account credentials in a frontend variable. See [Vite environment variable guidance](https://vite.dev/guide/env-and-mode).

## 7. Environment variable reference

The following tables list configuration **names and purposes only**, not private values. The root .env file is loaded by backend configuration when present. Hosted variables are managed by the service operator. Relative backend paths resolve from the repository root.

### 7.1 Backend runtime

| Name | Purpose |
|---|---|
| `PORT` | Listening port provided by the host |
| `GAMESCOPE_DATA_PATH` | Cleaned CSV location |
| `GAMESCOPE_MODEL_PATH` | Trusted Joblib model location |
| `GAMESCOPE_KNOWLEDGE_DIR` | Source notes directory |
| `GAMESCOPE_DOCS_DIR` | Data dictionary and cleaning evidence directory |
| `GAMESCOPE_CORS_ORIGINS` | Comma-separated allowed frontend origins |
| `GAMESCOPE_DATA_URL` | Private direct HTTPS URL for CSV |
| `GAMESCOPE_DATA_SHA256` | SHA-256 digest for exact CSV bytes |
| `GAMESCOPE_MODEL_URL` | Private direct HTTPS URL for model |
| `GAMESCOPE_MODEL_SHA256` | SHA-256 digest for exact model bytes |

### 7.2 Assistant provider

| Name | Purpose |
|---|---|
| `GAMESCOPE_RAG_ENABLED` | Enable semantic retrieval and generation (otherwise fallback) |
| `GAMESCOPE_RAG_PROVIDER` | Select Ollama or Gemini; default is Ollama |
| `OLLAMA_BASE_URL` | Base origin of the Ollama-compatible service |
| `OLLAMA_CHAT_MODEL` | Available Ollama chat model |
| `OLLAMA_EMBED_MODEL` | Available Ollama embedding model |
| `OLLAMA_API_KEY` | Optional server-side token for authenticated HTTPS Ollama |
| `GEMINI_API_KEY` | Server-side Google Gemini credential |
| `GEMINI_CHAT_MODEL` | Optional override of Gemini generation model identifier |

The current Gemini embedding model is hard-coded in `backend/rag/gemini.py`, not selected via an environment variable. The template includes Ollama settings but does not yet list the Gemini variables or provider selector; the actual backend code supports them. This guide documents that difference without changing the template. The legacy names LLM_API_KEY, LLM_MODEL and DATA_PATH in the example file are not used by the reviewed runtime Settings/Gemini adapter.

### 7.3 Docker build arguments and hosting selector

| Name | Purpose |
|---|---|
| `SKLEARN_VERSION` | scikit-learn build dependency |
| `NUMPY_VERSION` | NumPy build dependency |
| `PANDAS_VERSION` | Pandas build dependency |
| `SCIPY_VERSION` | SciPy build dependency |
| `JOBLIB_VERSION` | Joblib build dependency |
| `RAILWAY_DOCKERFILE_PATH` | Railway custom Dockerfile location |

The version names are Docker build arguments, not runtime model-selection settings.

### 7.4 Frontend only

| Name | Purpose |
|---|---|
| `VITE_API_BASE_URL` | Public FastAPI origin embedded into the frontend build |

## 8. Gemini and Ollama generation

### 8.1 Hosted Gemini setup (owner-managed)

1. Use a dedicated authorized Google AI Studio project and create an API key using the [API keys page](https://aistudio.google.com/apikey). Review the [Gemini key guidance](https://ai.google.dev/gemini-api/docs/api-key), model availability, provider usage terms and [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits).
2. Confirm the intended free-tier eligibility and current limits before activating generation; do not assume it is cost-free for every model, account or plan. Do not enable billing without authorization.
3. In Railway backend Variables, configure the Gemini key, select the Gemini provider and enable RAG using the exact variable names in section 7.2.
4. Preserve existing artifact and CORS settings. Redeploy/restart as authorized.
5. Check /api/health for the configured provider. Then ask a general explanatory question, such as “Explain how the Random Forest predicts sales.” Confirm mode rag, actual answer text and source references.
6. Ask a numerical query to verify the separate calculated analytics path. A numerical answer alone does not verify Gemini.

The current code uses the embedding identifier `gemini-embedding-2` with 768-dimensional vectors and batches of at most 64 inputs. The default generation identifier is `gemini-3.1-flash-lite`, with an optional chat-model override. These are the identifiers in the uploaded code, not proof that the current account can access them. The REST adapter sends the key through a server-side request header. It rejects invalid or incomplete responses and uses a 35-second HTTP client timeout.

The process limits Gemini general questions to five in a rolling minute before retrieval or generation. This is not a per-user quota, global rate limit across replicas, token budget or guaranteed spending cap. The first indexing request can involve multiple provider calls. Monitor actual account usage and quotas.

### 8.2 Local generation and the observed fallback

Native Windows defaults to Ollama on localhost. Ollama must be installed/running with both required models available, or the backend needs an explicitly configured reachable provider. For Ollama setup see [application setup](application_setup.md); for the hosted provider see [hosted RAG notes](hosted_rag.md).

During the UI redesign, the backend showed:

```text
RAG fallback provider=ollama error=ConnectionError status=None
```

The local root .env was absent and the Ollama command was not discoverable on PATH. The settings code defaults to Ollama; the log therefore identifies an attempted Ollama connection, **not a confirmed Gemini API failure**. A missing command on PATH alone does not prove Ollama is uninstalled, but the connection error shows that the attempted provider was unavailable.

To diagnose this separately:

- Check the effective provider reported in the health response and whether its endpoint is reachable.
- Choose either a working local Ollama service or owner-approved Gemini configuration; do not put API keys in source code.
- Restart the backend after changing environment variables.
- Ask a general question and check generated mode, citations and log status. If generation cannot be enabled for a particular environment, explicitly disable RAG and demonstrate the evidence-only behavior honestly.

The assistant can return HTTP 200 with evidence_only, no_evidence, analytics or out_of_scope mode. Fallback is designed behavior, not a successful generated answer. Retrieval/citation checks can also reject otherwise reachable provider responses. This documentation does not fix the local provider configuration or verify whether the hosted Gemini integration currently works.

### 8.3 Privacy

The hosted assistant transmits source-note text, general questions and retrieved excerpts to the configured model provider. Avoid private material and review provider data handling terms. Dataset calculations are performed in Pandas and the prediction model runs in the backend; those paths do not require the LLM to receive the CSV or Joblib artifact.

## 9. Cold starts, redeployments and routine maintenance

Railway Serverless (if enabled) can cause requests after inactivity to wait for a service to become available again; see [official Serverless documentation](https://docs.railway.com/deployments/serverless). Do not assume the setting is enabled for the actual project.

Potential delays are distinct:

| Stage | Cause | Diagnostic |
|---|---|---|
| Service startup | Container initialization and artifact downloads/digest checks | Inspect Railway startup log, then /api/ready |
| First analytics/prediction | Load or cache dataset/model | Compare first and later valid API requests |
| First general RAG answer | Markdown chunks, remote embeddings and in-memory FAISS index | Check provider logs and wait for the first query within service limits |
| Backend restart | Cache cleared and entry point may run again | Check URL expiry and readiness before a demo |

The current cache is process-local. A fresh process may need to rebuild the FAISS index and reload data/model files. A restart running the container entry point attempts configured remote provisioning again, so expired URLs can prevent startup outright. Do not promise a particular startup time; test the approved deployment before presenting.

Maintain the approved commit and artifact digest pairs together. If replacing a dataset or model, regenerate compatible artifacts and confirm the evaluation and inference behavior. If an update fails, coordinate rollback with the owner; rolling source back alone may not restore an expired link or incompatible artifact.

## 10. Verification checklist and test commands

The following commands are read-only checks; run from the repository root in Windows CMD. Replace the documented public backend origin with the owner's actual origin if it has changed.

```cmd
curl -i "https://gamescope-production-ef3b9087.up.railway.app/api/health"
```

```cmd
curl -i "https://gamescope-production-ef3b9087.up.railway.app/api/ready"
```

```cmd
python scripts/check_application.py --url https://gamescope-production-ef3b9087.up.railway.app
```

When valid generation is configured, the project smoke-test utility supports:

```cmd
python scripts/check_application.py --url https://gamescope-production-ef3b9087.up.railway.app --rag
```

The assistant test may use provider quota. Run it only in an authorized environment, and inspect the answer and supporting evidence rather than relying on HTTP status alone.

- [ ] Build logs show the intended frontend and backend revision.
- [ ] Backend artifact checks finish; health and readiness succeed.
- [ ] Frontend preview/production points to the intended backend without CORS errors.
- [ ] KPI filters and game-library search return real data.
- [ ] Historical PS4 / Action / Ubisoft / 2015 prediction and warning are consistent with the expected exported model.
- [ ] Numerical assistant question returns calculated analytics.
- [ ] General assistant question returns generated mode with citations when configured; fallback is identified honestly when not.
- [ ] Cold-start and signed-link expiry recovery are understood by the owner.
- [ ] No secrets, private storage URLs, datasets, binaries or downloaded models are committed.
- [ ] Publication permission, access control and usage limits have been reviewed.

These are recommended checks, not a claim that hosted verification has already passed.

## 11. Troubleshooting reference

| Symptom | Likely cause / next step |
|---|---|
| Vercel build fails | Check frontend root, package lock, Node compatibility and actual build error. A Vite large-bundle warning from Phase A did not prevent the local build. |
| Frontend shows API unavailable / non-JSON | Check Railway response directly, public origin, frontend variable and deployment build. Do not append /api to the base URL. |
| Browser CORS error | Match the exact browser origin to backend CORS list, including preview origin if authorized. Redeploy/restart when settings change. |
| Railway build cannot find files | Use repository root context and backend/Dockerfile; avoid a backend-only root. |
| Health fails or startup returns 502/503 | Check Docker build, port, memory, startup provisioning and logs; wait if service is initializing. |
| DATA/MODEL requires direct HTTPS URL and full SHA-256 | Set both matching variables for each artifact, or unset both for local mounts. |
| Artifact download returns 401/403/404 | Check signed URL validity, object location and permission; renew through the owner. Never expose the link in an issue. |
| Artifact download returns redirect / HTML | Use a direct object download returning the original bytes without redirection or login. |
| Checksum mismatch | Confirm the exact file/version and recompute digest from the trusted local artifact. Do not bypass the integrity check. |
| Permission denied writing artifact | Verify container destination permissions; the Dockerfile runs as a non-root user. Do not download into read-only mounted local directories. |
| Health is OK but ready is 503 | Verify required CSV columns, nonnegative finite sales, nonempty data and compatible model bundle. Regenerate via notebooks if needed. |
| Model version/schema error | Match training package versions, required bundle keys, feature order and log transform. Do not suppress compatibility validation. |
| RAG fallback with provider=ollama, ConnectionError | Check Ollama service and models or select the authorized configured alternative; localhost on Railway is not the user's laptop. |
| Gemini authentication/permission error (401/403) | Check server-side key restrictions, eligibility and access; do not share the key. |
| Gemini 404 | Check current supported model identifiers and API access, including the embedding model fixed in code. |
| Gemini 429 or demo capacity reached | Check provider rate limits and the process's rolling-minute restriction; wait within quota rather than repeatedly retrying. |
| Provider timeout or incomplete response | Check provider availability and logs; indexing and generation can take time. |
| Evidence-only despite valid key | Inspect logs for retrieval, invalid citations, unsupported numerical claims or incomplete answer. A key alone is not enough. |
| No evidence / out of scope | Verify source notes are copied, ask a specific supported game-market or model question. |

For application-level semantics see the [API reference](api.md). Avoid revealing sensitive log content when seeking support.

## 12. Local Docker and alternative hosting

Local Compose builds backend from the repository root and frontend from its subdirectory, mounts the data/model directories read-only, and optionally starts the Ollama rag profile. The native frontend dev server is separate. Compose exposes the backend on 127.0.0.1:8000 and frontend on 127.0.0.1:8080.

Follow [Windows setup](application_setup.md) for build and model download commands. The Compose health check uses /api/health, so also test /api/ready manually. Its backend environment explicitly configures Ollama networking; it does not automatically pass every host .env variable into the container, including the Gemini key and provider selector. Hosted Gemini instructions are for the Railway backend, not a claim of an already configured Compose Gemini profile.

The repository retains [Render setup](render_setup.md) and a Render template from the earlier release/application workflow. They are alternative deployment instructions. Do not assume Render is currently hosting the live application or switch deployment branches without owner approval.

## 13. Security, cost and operational boundaries

- Keep .env, API keys, access tokens and signed links private. Secret values do not belong in PRs, client builds, public screenshots or support transcripts.
- Private artifact storage does not automatically make the game-record API private. The reviewed FastAPI routes have no application-level user authentication. CORS is a browser access policy, not user authentication or a comprehensive security control.
- Obtain permission for the dataset's intended public display; restrict production access if necessary. Keep an unapproved demonstration local.
- Review current service resource limits, quotas and pricing before provisioning. A small demo is not proof of free indefinite usage.
- Keep model and data versions reproducible; do not publish private files or disable integrity/compatibility checks to resolve deployment errors.

## 14. Evidence and references

This guide was checked against the supplied .env.example, backend/Dockerfile, backend/app/start.py, backend/app/config.py, backend/rag/gemini.py, backend/rag/assistant.py, frontend/vite.config.js, frontend/src/api.js, compose.yaml, the existing hosted RAG and Render documentation, and the API routes reviewed in B2.

Provider documentation consulted for generic setup behavior:

- [Vercel build configuration](https://vercel.com/docs/builds/configure-a-build) and [environment variables](https://vercel.com/docs/environment-variables)
- [Railway Dockerfiles](https://docs.railway.com/builds/dockerfiles), [health checks](https://docs.railway.com/deployments/healthchecks) and [Serverless](https://docs.railway.com/deployments/serverless)
- [Supabase private Storage downloads](https://supabase.com/docs/guides/storage/serving/downloads) and [access control](https://supabase.com/docs/guides/storage/security/access-control)
- [Gemini API key guidance](https://ai.google.dev/gemini-api/docs/api-key) and [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits)
- [Vite environment variables and modes](https://vite.dev/guide/env-and-mode)

Hosting settings were not inspected in private dashboards, and no actual deployment, cloud artifact download, billing change or external generation test was performed. The documented public URLs and operational workflow come from project sources; verify them with the owner before use. Phase B4 does not modify existing infrastructure, source code or secrets.
