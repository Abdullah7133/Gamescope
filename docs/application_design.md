# GameScope application architecture and viva guide

## Architecture

```text
Browser (React + Recharts)
    | HTTP JSON through /api
    v
FastAPI (backend/app/main.py)
    |-- analytics.py -> Pandas -> cleaned CSV
    |-- prediction.py -> saved preprocessor -> saved Random Forest -> expm1
    |-- assistant.py -> LangChain text chunks -> Ollama embeddings -> FAISS
                       -> retrieved passages -> Ollama chat model -> cited answer
                       -> Pandas analytics for numeric questions
```

The frontend never reads the raw CSV or a model binary. FastAPI accepts validated requests, executes the appropriate Python operation, and returns JSON. React renders the data. Vite proxies `/api` during development; in Docker, Nginx serves the built frontend and proxies API traffic to the backend service. Docker provides a reproducible runtime; Compose launches the related services and mounts local generated files read-only. Ollama is optional at startup, but full RAG requires it.

## File map

| File | What it does |
|---|---|
| `backend/app/main.py` | FastAPI routes, request validation, filters, error responses |
| `backend/app/analytics.py` | Loads and caches CSV; Pandas filters, aggregates, sort and pagination |
| `backend/app/prediction.py` | Loads verified local model bundle and runs inference |
| `backend/app/config.py` | Environment variables and repository-relative paths |
| `backend/rag/assistant.py` | Source loading, semantic retrieval, prompt, citations, evidence-only fallback |
| `frontend/src/App.jsx` | React views and charts, forms, source references |
| `frontend/src/api.js` | HTTP JSON calls and formatting functions |
| `frontend/src/styles.css` | Responsive application styling |
| `compose.yaml` | Backend, frontend and optional Ollama service |
| `backend/tests/test_api.py` | Synthetic API tests, including direct-inference parity |
| `knowledge_base/*.md` | Short original source notes, with provenance; not fabricated datasets |

## API reference

GET `/api/ready` loads the cleaned data and runs a prediction. GET `/api/health` reports file presence only. The optional container entry point verifies remote artifacts before startup. Hosted React uses `VITE_API_BASE_URL` for cross-origin requests.

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | API status and artifact presence (not proof of working prediction/RAG) |
| `GET /api/options` | Available filter values from cleaned data |
| `GET /api/overview` | KPIs, charts and rankings using optional filters |
| `GET /api/games` | Search, sort and paginate release records |
| `GET /api/prediction/options` | Categories learned by the actual exported preprocessor |
| `POST /api/predict` | Model inference from platform, genre, publisher and year |
| `POST /api/assistant` | Retrieval, grounded answers, sources or deterministic analytics |

Common GET filter parameters: `genre`, `platform`, `publisher`, `year_from`, `year_to`. Game table parameters: `search`, `sort`, `order`, `page`, `page_size`. The API validates input and reports missing generated files with HTTP 503 instead of fabricated values.

Example PowerShell prediction request:

```powershell
$body = @{platform='PS4';genre='Action';publisher='Ubisoft';year=2015} | ConvertTo-Json
Invoke-RestMethod -Uri 'http://localhost:8000/api/predict' -Method Post -Body $body -ContentType 'application/json'
```

## Concepts you must understand for your individual evaluation

1. **FastAPI:** routes are Python functions decorated with `@app.get` or `@app.post`. Pydantic checks user input. A GET retrieves data; a POST sends a prediction or question payload. The response is JSON, which React can read.
2. **React:** components are reusable sections of the UI. `useState` stores inputs, selected tabs, and responses. `useEffect` runs data fetching when filters change. Recharts turns API results into interactive charts.
3. **Inference:** do not retrain on a request. Load the exact `.joblib` bundle, create a DataFrame with the original four named features, transform with the saved encoder, call `predict`, and run `np.expm1` to recover sales in millions. Unknown categories are tolerated by the encoder but warnings are necessary.
4. **RAG:** a retrieved passage is evidence. An embedding converts text into a vector. FAISS finds similar vectors. LangChain organizes text splitting, embeddings, vector retrieval and the chat-model call. Ollama hosts models locally. The prompt requests answers based only on passages with citations. A retrieval-only fallback is not generative RAG. The citation check verifies numbering and screens for unsupported numerical figures. A human should inspect whether claims really match the cited passage.
5. **Analytics versus RAG:** counts, rankings and sales totals are calculated using Pandas in the application. The assistant routes common numerical questions to that computation. It is not an unrestricted natural-language SQL agent; use dashboard filters for precise scope.
6. **Docker:** a Dockerfile builds a service image; Compose starts several services with ports, networking and mounts. The backend must use compatible dependency versions with the model artifact. A read-only mount makes local data/model accessible without publishing them.
7. **Limitations:** each row can be one game/platform release, not a unique game. The dataset is a late-2016 historical snapshot, with missing release years, incomplete ratings and sales observed over uneven periods. The model is modest, with test MAE 0.4492M and R² 0.1696. It is not suitable as a modern commercial forecasting system without new data and validation.

## Demo script (approximately 4 minutes)

1. Open FastAPI `/docs` and explain one analytics endpoint, its filter parameters and JSON response.
2. Open dashboard, select a genre and show changed KPIs and charts. Explain totals versus median and release counts.
3. Search a game in Game Library, sort by sales, compare two release records.
4. Enter the notebook's historical PS4 / Action / Ubisoft / 2015 prediction. Explain preprocessor, Random Forest and inverse log transformation; acknowledge limitations.
5. Ask the RAG assistant about game purchasing factors and show sources; ask a historical sales query and explain why Pandas computes the totals.
6. Show `docker compose ps`, and briefly explain why model/data are mounted and ignored by Git.
