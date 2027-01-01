# GameScope on Windows 11

## 1. Get the current integrated code

Use the merged main branch for the standard setup. Open Windows Command Prompt (CMD).

For a fresh clone:

```cmd
git clone https://github.com/Abdullah7133/Gamescope.git
cd Gamescope
git switch main
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

For an existing clone, open the repository, save any local edits before switching branches, and run:

```cmd
git status --short --branch
git switch main
git pull --ff-only origin main
```

Activate the existing virtual environment (create it as above only if missing) and install the notebook dependencies if needed:

```cmd
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

The paths below are relative to the repository root.

## 2. Regenerate the local artifacts, only if missing

Keep the existing raw Kaggle CSV in `data/raw/Video_Games_Sales_as_at_22_Dec_2016.csv`. If missing, download and extract it from the [Kaggle dataset](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings).

```cmd
dir data\processed\cleaned_video_games.csv
dir backend\ml\game_sales_model.joblib
```

If either file is missing, launch Jupyter (`python -m notebook`) from the repository root and run notebook 02 followed by notebook 04 as necessary. Use the same virtual environment that generated the ML model. Never download or load an untrusted Joblib artifact. The model must be the dictionary saved by notebook 04, including `model`, `preprocessor`, `features`, `target_transform`, and `sklearn_version`.

The API never retrains the model. It reads the generated files as needed. Raw and processed data and model binaries must remain excluded from Git.

## 3. Start FastAPI (CMD window 1)

Install Python API and RAG dependencies in the activated `.venv`:

```cmd
.venv\Scripts\activate.bat
python -m pip install -r backend/requirements-api.txt
python -m unittest discover -s backend/tests -v
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Leave this window running. Visit <http://127.0.0.1:8000/docs> for the interactive FastAPI documentation, or <http://127.0.0.1:8000/api/health> for file-presence status. Check the real data via `/api/overview` and `/api/prediction/options`.

The app uses the existing scikit-learn version. If prediction returns a version mismatch, regenerate notebook 04's model using the current `.venv` or restore the original package version. Do not ignore serialization compatibility warnings.

## 4. Start React (CMD window 2)

Install Node.js (22 LTS or a recent supported version) if `node --version` fails. Open a second CMD window at the repository root:

```cmd
cd frontend
npm ci
npm run dev
```

Open <http://127.0.0.1:5173> (or the actual URL printed by Vite if that port is occupied). The Vite development server forwards `/api` to FastAPI. All dashboard and prediction data come from live API calls. To build the frontend, run `npm run build` from `frontend`.

## 5. Configure optional local RAG generation

Install Ollama for Windows from <https://ollama.com/download/windows>. Open CMD:

```cmd
ollama pull nomic-embed-text
ollama pull llama3.2:1b
ollama list
```

Ollama for Windows normally runs in the background. If it is not running, start it from the installed app or use `ollama serve` in a separate window. Verify <http://localhost:11434/api/tags>.

No paid API key is required. The first assistant query builds an in-memory FAISS index using local embeddings. This and the first answer can take time on a CPU. The app retrieves relevant source passages and uses the local chat model to answer with numbered citations; it will display a clearly labelled evidence-only fallback if retrieval/generation is unavailable or invalid, rather than inventing an answer. Dataset calculation questions use Pandas, not the LLM. For a proper RAG demonstration, ask “What factors influence game sales?” and confirm that the response label is **Generated with retrieved evidence**, then open the source accordions.

For local Ollama generation, put the following settings in the repository-root `.env` file (create it if missing; preserve other existing settings and never commit secrets):

```dotenv
GAMESCOPE_RAG_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=llama3.2:1b
OLLAMA_EMBED_MODEL=nomic-embed-text
GAMESCOPE_RAG_ENABLED=true
```

The alternative Gemini adapter is documented in [hosted RAG notes](hosted_rag.md). It requires server-side configuration and a valid API key. The local default is Ollama; a connection error when Ollama is unavailable is expected to trigger fallback. Restart FastAPI after configuration changes. Set `GAMESCOPE_RAG_ENABLED=false` for an explicit evidence-only mode if local models cannot run. That mode is useful for offline testing but does not replace the full generative RAG requirement.

## 6. Docker (alternative to the two native servers)

Install Docker Desktop with the WSL 2 backend, then ensure `docker compose version` works. Stop the native FastAPI and React terminals (`Ctrl+C`) if they occupy the same ports.

Confirm the model serialization dependencies with the exact `.venv` that created it:

```cmd
python -c "import sklearn,numpy,pandas,scipy,joblib; print(sklearn.__version__,numpy.__version__,pandas.__version__,scipy.__version__,joblib.__version__)"
```

The Compose defaults use the versions recorded in your repository requirements. If the output differs, add these variables with the actual versions in `.env` (do not paste placeholders literally): `SKLEARN_VERSION`, `NUMPY_VERSION`, `PANDAS_VERSION`, `SCIPY_VERSION`, `JOBLIB_VERSION`. Dependencies must also have compatible Linux wheels. If necessary, rebuild your model in a Python environment matching the container dependencies, preserving the notebook implementation and test setup.

Run the complete local container stack from the repository root:

```cmd
docker compose --profile rag up -d --build
docker compose exec ollama ollama pull nomic-embed-text
docker compose exec ollama ollama pull llama3.2:1b
docker compose ps
```

Open <http://localhost:8080>. FastAPI docs are at <http://localhost:8000/docs>. The optional Ollama service runs on the private Compose network, so it does not need a host port. The processed dataset and model artifact are mounted read-only; they are not embedded in the image and are not uploaded. Model downloads and image builds require internet and sufficient storage/RAM.

For a smaller analytics/prediction-only startup, set `GAMESCOPE_RAG_ENABLED=false` in `.env` and run `docker compose up -d --build`. Enable and demonstrate the RAG profile before submission. To inspect logs or stop:

```cmd
docker compose logs --tail=80 backend
docker compose --profile rag down
```

The named Ollama model volume persists; do not use `down -v` unless you intend to delete downloaded models. Container builds and live Ollama generation must be verified on your machine; neither has been revalidated as part of this documentation update.

## 7. Verification checklist

- [ ] `python -m unittest discover -s backend/tests -v` passes (synthetic, temporary test data).
- [ ] `/api/health` reports both the CSV and model file present.
- [ ] Market filters change KPI figures and charts; year-based charts exclude unknown/out-of-snapshot years.
- [ ] Game library search, table sorting, pagination, and comparison work.
- [ ] A prediction using PS4, Action, Ubisoft, 2015 matches the notebook demonstration (about 0.411 million, subject to environment reproducibility).
- [ ] An unseen publisher produces a warning and does not crash.
- [ ] Full RAG returns a grounded answer with source references and is labelled as generated, not evidence-only.
- [ ] A numerical market question returns a computed result under the selected filters.
- [ ] `npm run build` succeeds.
- [ ] Docker stack starts, and the dashboard, prediction and assistant work through `localhost:8080`.

## 8. Check the combined application

From the repository root with FastAPI running, use `python scripts/check_application.py` for a basic smoke test. Add `--rag` to require generation and citations. The test reports the sales estimate so you can compare it with notebook 04.

## 9. Deployment and collaboration

The [project README](../README.md) links to the hosted dashboard. Consult [hosted RAG notes](hosted_rag.md) for provider configuration and [the Render guide](render_setup.md) for the existing alternative deployment template. The Render guide describes an earlier deployment workflow; confirm the intended branch and hosting configuration with the repository owner before deploying.

Create feature or documentation branches from updated main and submit a pull request for owner review. Keep the dataset, model, .env and private storage links out of commits. Do not commit generated build outputs or downloaded LLM models.
