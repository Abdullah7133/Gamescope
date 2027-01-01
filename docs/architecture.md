# GameScope — System Architecture

## 1. Purpose and scope

GameScope is a historical video game market intelligence application. It combines a React dashboard, a FastAPI JSON service, Pandas analytics, a trained scikit-learn Random Forest model and a source-grounded research assistant.

This document describes the merged application as implemented, rather than proposing a new architecture. It complements the [API reference](api.md), [application setup](application_setup.md), [original design and viva guide](application_design.md) and [UI redesign evidence](ui-redesign.md).

### 1.1 Architectural goals

- Separate data analysis and model inference from presentation.
- Reuse the data and trained artifacts produced by the notebooks.
- Compute historical numerical answers from the dataset, not a language model.
- Provide citations or explicit fallback feedback when generated answers are unavailable.
- Keep private credentials and model/data artifacts outside frontend code and Git.

## 2. High-level architecture

```mermaid
flowchart TD
    U["User / browser"] --> UI["React + Recharts workspace"]
    UI --> HTTP["HTTP JSON /api"]
    HTTP --> API["FastAPI routes + Pydantic validation"]
    API --> A["Pandas analytics / EDA"]
    API --> P["Prediction and diagnostics"]
    API --> R["Assistant routing"]
    A --> CSV["Cleaned historical CSV"]
    P --> MODEL["Trusted Joblib model + preprocessor"]
    P --> CSV
    R -->|Numerical question| A
    R -->|General domain question| RET["LangChain chunking + FAISS retrieval"]
    KB["Markdown source notes"] --> RET
    RET --> LLM["Configured Ollama or Gemini provider"]
    RET --> FALL["Evidence-only / no-evidence response"]
    LLM --> VALID["Citation and numeric-claim checks"]
    VALID -->|Rejected or provider failure| FALL
    API --> JSON["JSON response"]
    JSON --> UI
```

The frontend does not load the raw CSV, model binary or provider keys. All analytical computations and predictions run server-side. The assistant shares the analytics layer for supported numerical questions.

## 3. Application layers and responsibilities

| Layer | Main files / artifacts | Responsibilities |
|---|---|---|
| Presentation | `frontend/src/App.jsx`, `styles.css` | Five responsive workspaces, input controls, charts, tables, prediction output and citations |
| HTTP client | `frontend/src/api.js` | Query-string construction, GET/JSON POST requests, cancellation signal, response parsing and error messages |
| API | `backend/app/main.py` | Route dispatch, Pydantic input validation, scope inference, CORS and resource error handling |
| Configuration | `backend/app/config.py` | Repository-relative paths, root `.env`, provider selection and permitted browser origins |
| Dataset analytics | `backend/app/analytics.py` | CSV validation, cached reads, filters, aggregates, ranks, search, pagination and assistant calculations |
| EDA and diagnostics | `backend/app/insights.py` | Filtered distributions, IQR outliers, review statistics, chronological test evaluation and grouped feature importance |
| Inference | `backend/app/prediction.py` | Trusted bundle loading, schema/version checks, category options, inference and warnings |
| Research assistant | `backend/rag/assistant.py`, `backend/rag/gemini.py` | Source retrieval, provider integration, answer validation and explicit fallback |
| Offline preparation | `notebooks/01_…` through `04_…` | Inspection, cleaning, EDA, model training/evaluation and export |
| Runtime artifacts | `data/processed/cleaned_video_games.csv`, `backend/ml/game_sales_model.joblib` | Cleaned records and exported model/preprocessor, generated outside Git |
| Knowledge | `knowledge_base/*.md`, `docs/data_dictionary.md`, `docs/data_cleaning.md` | Source text and provenance used by the assistant |
| Operations | `backend/Dockerfile`, `frontend/Dockerfile`, `compose.yaml`, `backend/app/start.py` | Container packaging, startup and local/remote artifact preparation |

## 4. Frontend and API interaction

### 4.1 Page-to-service mapping

| Workspace | Service calls |
|---|---|
| Market Overview | `GET /api/overview` with shared filters |
| EDA Insights | `GET /api/insights`, `GET /api/diagnostics` |
| Game Library | `GET /api/games` with filters, search, sorting and page parameters |
| Sales Prediction | `GET /api/prediction/options`, `POST /api/predict`, model diagnostics |
| Ask GameScope | `POST /api/assistant` with question and optional filters |
| Shared controls and health | `GET /api/options`, `GET /api/health`; `GET /api/ready` for readiness checks |

`api.js` removes empty query values and uses `VITE_API_BASE_URL` if configured. Without a base URL it uses relative paths. The client sends JSON for POST requests, rejects non-JSON responses, and presents error information from the server. Comparison in the library uses selected release records; it does not require a separate comparison endpoint.

### 4.2 Request lifecycle

```mermaid
sequenceDiagram
    actor User
    participant React
    participant API as FastAPI
    participant Service as Analytics / prediction / assistant
    User->>React: Filter, search, predict or ask
    React->>API: GET query / POST JSON
    API->>API: Validate parameters
    alt Invalid request
        API-->>React: HTTP 422 + detail
    else Accepted request
        API->>Service: Execute validated operation
        alt Required resource unavailable
            Service-->>API: ResourceUnavailable
            API-->>React: HTTP 503 + detail
        else Result available
            Service-->>API: Result dictionary
            API-->>React: HTTP 200 JSON
        end
    end
    React-->>User: Render result or error state
```

## 5. Historical data and analytics flow

### 5.1 Offline preparation

```mermaid
flowchart LR
    RAW["Kaggle CSV"] --> N1["01 Inspection"]
    RAW --> N2["02 Cleaning"]
    N2 --> CLEAN["Cleaned CSV"]
    CLEAN --> N3["03 Exploratory analysis"]
    CLEAN --> N4["04 ML training / evaluation"]
    N4 --> BUNDLE["Exported Joblib bundle"]
    CLEAN --> API["Analytics / diagnostics"]
    BUNDLE --> API
```

Inspection and EDA describe the data; they do not run when a user changes a filter. Notebook 02 produces the cleaned CSV and notebook 04 produces the model artifact.

### 5.2 Runtime analysis

1. Load the cleaned CSV and check its required columns and valid non-negative sales values.
2. Convert sales and release-year values to numeric and keep review scores within their respective ranges (critic 0–100, user 0–10).
3. Apply exact category filters and inclusive year bounds if supplied.
4. Produce sums, medians, release counts, rankings, year series, regional summaries or paginated release rows.
5. Serialize missing table values as JSON null and return results.

Data loads are cached by path and modification timestamp. Release-year series use only 1980–2016; unfiltered headline totals can include rows with missing or out-of-range years. Each record represents a release on a platform, not necessarily a unique game. Regional sums need not equal the reported global column exactly.

### 5.3 EDA and diagnostics

The EDA route uses the selected data subset to calculate mean, median, sale distribution, IQR upper fence, review coverage, correlations and median sales by score band. The diagnostics route is different: it evaluates the fixed historical train/test periods (1980–2013 training, 2014–2015 test) using the exported model. It returns MAE, median-baseline MAE, actual/estimated points, residual bins and grouped feature importance when compatible. Changing dashboard filters does not redefine the model test split.

## 6. Model inference

```mermaid
flowchart LR
    I["Platform, genre, publisher, year"] --> V["Validate request"]
    V --> B["Load trusted Joblib bundle"]
    B --> PRE["Saved preprocessor"]
    PRE --> RF["Saved Random Forest"]
    RF --> INV["Inverse log transform: expm1"]
    INV --> O["Non-negative millions, copies, warnings"]
```

The model is not retrained by the API. The artifact must include `model`, `preprocessor`, `features`, `target_transform` and `sklearn_version`. It must match the exact feature order (`Platform`, `Genre`, `Year_of_Release`, `Publisher`) and use `log1p` as its target transform. The scikit-learn version is checked before inference.

Unseen categories can be handled by the saved encoder, with warnings about all-zero one-hot encoding. Release years beyond the training and test periods trigger warnings. Predictions are historical estimates in millions of copies, not monetary revenue or validated modern forecasts.

See the [machine learning notebook](../notebooks/04_machine_learning.ipynb) for training and evaluation methodology.

## 7. Retrieval-augmented assistant

### 7.1 Routing and evidence pipeline

```mermaid
flowchart TD
    Q["Question + optional filters"] --> D{"Supported domain / analytics intent?"}
    D -->|Out of domain| OUT["out_of_scope"]
    D -->|Numeric market question| S["Infer scope where unselected"]
    S --> PD["Pandas calculation"]
    PD --> AN["analytics + source excerpts"]
    D -->|General domain question| DOC["Read Markdown sources"]
    DOC --> EN{"Sources and RAG enabled?"}
    EN -->|Enabled with sources| CH["Split: 750 characters / 100 overlap"]
    CH --> EMB["Configured embeddings"]
    EMB --> FAISS["Normalized FAISS similarity search"]
    FAISS --> RET["Up to 3 relevant passages"]
    RET -->|No sufficiently relevant passage| NO["no_evidence"]
    RET -->|Relevant passages| GEN["Generate with numbered evidence"]
    GEN --> CHECK["Validate citations / numeric claims"]
    CHECK -->|Accepted| RAG["rag"]
    CHECK -->|Rejected / failure| FALL["evidence_only if evidence exists"]
    EN -->|Disabled or provider failure| LEX["Lexical fallback if needed"]
    LEX --> FALL
    LEX -->|No evidence| NO
    EN -->|No sources| NO
```

- Supported numerical questions use Pandas and selected filters, with limited inference of unambiguous category names and years. This is not an unrestricted natural-language query engine.
- The general assistant loads Markdown notes and uses LangChain's recursive splitting. FAISS retrieves four candidates and keeps up to three with normalized L2 distance at most 1.5.
- The generator is instructed to use only supplied evidence with numbered references. Empty answers, missing/invalid citations and numerical figures not found in the evidence are rejected. Valid citation numbering does not by itself prove a claim is accurate.
- If the provider fails or RAG is disabled, relevant passages may be returned without a generated answer. A successful HTTP response does not prove that generation worked.
- The vector store is in memory and cached per process; rebuilding it after startup can take time. Source links use explicit source URLs where present or code-defined GitHub defaults.

### 7.2 Provider choices and privacy

| Provider | Role |
|---|---|
| Ollama (default) | Local embeddings and chat; documented defaults are `nomic-embed-text` and `llama3.2:1b` |
| Gemini (optional) | Hosted embeddings and generation through the backend adapter; see [hosted RAG notes](hosted_rag.md) |
| No working provider | Lexical source retrieval or evidence-only/no-evidence responses; deterministic analytics remain available |

The hosted notes explain that general questions, indexed text and retrieved excerpts can be sent to Gemini. Users should not provide private information. Numeric market calculations do not require sending the dataset to the language model. Provider credentials are backend-only; no secret belongs in a Vite variable.

## 8. Local and hosted deployment architecture

| Environment | Frontend | Backend and artifacts | Generation |
|---|---|---|---|
| Native local development | Vite on localhost (normally port 5173) | FastAPI on port 8000; locally generated CSV and model | Local Ollama or configured Gemini |
| Local Docker Compose | Built React served by Nginx, documented port 8080 | FastAPI container; read-only local artifact mounts | Optional Ollama profile |
| Documented hosted setup | Vercel dashboard | Railway backend; private artifact storage/retrieval (Supabase in the contribution guide) | Optional Gemini from server-side configuration |

The documented hosted architecture separates public frontend assets from backend operations. The frontend uses `VITE_API_BASE_URL` for cross-origin API calls and the backend must allow the intended frontend origins. Remote artifact preparation is handled by the startup layer, not by the browser. The repository also retains a [Render deployment template](render_setup.md), which is an alternative historical workflow, not confirmation of current production hosting.

The hosted deployment, storage access, actual provider generation and Docker stack were not independently exercised for this documentation task. Follow [hosted RAG](hosted_rag.md) and [local setup](application_setup.md) for the existing operational instructions.

## 9. Configuration, reliability and limitations

- Root `.env` is loaded by backend configuration; relative artifact paths resolve from the repository root.
- `GAMESCOPE_CORS_ORIGINS` controls allowed browser origins (defaults: localhost and 127.0.0.1 on port 5173). CORS is not authentication.
- `GET /api/health` checks file presence and RAG configuration only. `GET /api/ready` loads the dataset and performs a demonstration model prediction.
- Missing or incompatible resources produce HTTP 503 where the service raises `ResourceUnavailable`. Invalid filters or payloads produce HTTP 422.
- The model and cleaned CSV must be trusted; Joblib deserialization is not appropriate for untrusted uploads.
- The dataset is a historical snapshot with incomplete scores and years. Neither market analytics nor the model is a live industry forecast.
- Local generation was previously observed falling back when Ollama was unavailable. No backend configuration fix is included in Phase B2.

## 10. Verification record

This document was cross-checked against the supplied current `main.py`, `config.py`, `analytics.py`, `insights.py`, `prediction.py`, `assistant.py`, `api.js`, the generated OpenAPI 3.1.0 schema, the redesigned frontend and the existing architecture/hosted RAG notes. A temporary synthetic-data test exercised all ten endpoints without modifying repository files. It verified API behavior and example shapes, not production model accuracy, hosted deployment or live LLM generation.

For exact request parameters and examples, see the [API reference](api.md).
