# Deploy GameScope on Render

Use **release/application** for both services. It contains the backend, RAG, frontend, Docker, configuration and documentation. A merge to main is optional. If you later change the deployment branch, also update both branch fields in render.yaml. Review [Render plans](https://render.com/pricing) and [free service limits](https://render.com/docs/free) before creating resources. The template requests a free API instance and manual deploys. Check availability and memory with your actual model. No hosting, storage or model service is provisioned by these commits.

## 1. Prepare your private files

Run notebooks 02 and 04 if needed. Use the virtual environment that saved the model. Check the five package versions against the Dockerfile defaults. A mismatch can prevent loading the model. If versions differ, match the Docker build arguments to the training environment or regenerate the model using compatible versions.

~~~powershell
gamescope
python -c "import sklearn,numpy,pandas,scipy,joblib; print(sklearn.__version__,numpy.__version__,pandas.__version__,scipy.__version__,joblib.__version__)"
Get-FileHash -Algorithm SHA256 .\data\processed\cleaned_video_games.csv
Get-FileHash -Algorithm SHA256 .\backend\ml\game_sales_model.joblib
~~~

Use only your own trusted Joblib export. Model loading can execute Python code. Store the two files in private storage permitted by the dataset terms. Generate direct HTTPS download URLs that return the original bytes with HTTP 200. Share pages, redirects and login forms will fail. Use scoped read access. Record each hash from your computer before upload. If a link expires, refresh it before the next restart. Each startup downloads and verifies both files before serving. Keep credentials, URLs and binaries out of Git.

**Publication check.** The game library API exposes individual records through pagination. Private file storage alone does not restrict API access. Confirm permission to display the data and restrict the service to approved viewers if needed. For a classroom-only demonstration keep the stack local until public use is cleared. The API has no user authentication or usage quotas. Protect any metered generation endpoint and apply access limits before opening the app to public traffic.

## 2. Connect two services

Use the [Blueprint](https://render.com/docs/blueprint-spec) in render.yaml from the release/application branch, or configure the following services individually.

| Setting | FastAPI | React |
|---|---|---|
| Service | Web Service, Docker | Static Site |
| Root | Repository root | frontend |
| Dockerfile | ./backend/Dockerfile | — |
| Build | Dockerfile | npm ci && npm run build |
| Publish directory | — | dist |
| Health | /api/ready | Open the dashboard |

For manual creation, create the backend first, initially using the expected dashboard origin. Set the frontend URL variable to the actual API origin, build the dashboard, then set the API CORS variable to the actual dashboard origin and restart the API. With a Blueprint, confirm the assigned hostnames after creation and correct both settings as needed. When an origin changes, rebuild the static site and restart the API. Use full origins such as https://your-service.onrender.com without a trailing slash or /api.

| Backend variable | Value |
|---|---|
| GAMESCOPE_DATA_URL and GAMESCOPE_DATA_SHA256 | Private cleaned CSV URL and its 64-character digest |
| GAMESCOPE_MODEL_URL and GAMESCOPE_MODEL_SHA256 | Private Joblib URL and its 64-character digest |
| GAMESCOPE_CORS_ORIGINS | Exact HTTPS frontend origin, comma-separated for multiple origins |
| OLLAMA_BASE_URL | HTTPS base origin of a reachable Ollama-compatible service, without /api |
| OLLAMA_API_KEY | Server-side bearer token for that service |
| OLLAMA_CHAT_MODEL and OLLAMA_EMBED_MODEL | Available chat and embedding model names on that service |

The model service must support both /api/embed and /api/chat. The local Compose service and localhost on your laptop are inaccessible from the hosted backend. Use an authenticated service and check its limits. If you only need an initial dashboard test, use manual service setup, omit the Ollama settings and set GAMESCOPE_RAG_ENABLED=false. This enables evidence-only search. Restore generation and verify it for the final demo. Questions and source passages are transmitted to the configured model service.

**Frontend only** — set VITE_API_BASE_URL to the live HTTPS backend origin. Vite embeds this value into public JavaScript. Never put tokens or private links in frontend variables.

## 3. Verify before sharing

Replace the sample hostname with your deployed backend URL.

~~~powershell
$api = 'https://your-api.onrender.com'
Invoke-RestMethod -Uri "$api/api/ready"
python .\scripts\check_application.py --url $api --rag
~~~

A 503 response from /api/ready indicates a missing or unusable dataset/model. A failed startup can indicate expired links, digest mismatch, insufficient memory or incompatible Python packages. Inspect service logs without sharing secrets. A successful readiness check covers the dataset and prediction model. The --rag check separately verifies generated mode and sources. Inspect whether the passages support the answer.

Open the dashboard and test a filter, game search, a prediction and a source link. Record both live URLs and actual screenshots in the README after deployment. For the assignment also prepare the individual demo and LinkedIn submission link.
