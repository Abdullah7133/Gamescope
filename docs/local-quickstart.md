# Start GameScope locally

Install Git and Docker Desktop with Compose v2. Start Docker Desktop in Linux container mode.
Run these commands once in Windows PowerShell in a folder where you keep projects.

~~~powershell
git clone https://github.com/Abdullah7133/Gamescope.git
Set-Location Gamescope
~~~

For an existing clone, start at the repository root with the updated main branch.
Download [Video Game Sales with Ratings](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings) and extract Video_Games_Sales_as_at_22_Dec_2016.csv into data/raw/.
Keep the original filename. From the repository root run

~~~powershell
.\scripts\start-local.ps1
~~~

The first run downloads images and dependencies, runs notebooks 02 and 04 in a temporary container and starts the API and web app. The notebooks and raw data are mounted read-only. Training may take several minutes. No local Python environment, cloud credentials or Node installation is required.

Visit http://localhost:8080 and test a prediction. The launcher checks /api/ready through the web server. It reuses a nonempty pair of outputs on subsequent runs. Only use trusted joblib models.
Back up data/processed/cleaned_video_games.csv and backend/ml/game_sales_model.joblib before regenerating both with .\scripts\start-local.ps1 -RebuildArtifacts. This also recovers a partial run.

For Linux or macOS, or if PowerShell scripts are restricted, run these commands individually. Stop if either fails.

~~~sh
docker compose -f compose.setup.yaml run --build --rm prepare
docker compose up --build -d
~~~

Check http://localhost:8080/api/ready for ready status and a loaded model. For failures use docker compose logs backend frontend. Check that ports 8000 and 8080 are free and that Docker can access the project folder.

## Optional local AI

Run this instead of the standard launcher to start the dashboard with local generation.

~~~powershell
.\scripts\start-local.ps1 -EnableAI
~~~

Docker starts the Ollama service on the private Compose network. A temporary container waits for the server and downloads missing models. The defaults are nomic-embed-text for searching the notes and llama3.2:1b for writing answers. Allow roughly 1.6 GB for the models plus space for Docker images. The first setup needs internet access. A separate Ollama installation and API keys are unnecessary.

This mode selects Ollama even if the root .env selects a hosted provider. The override clears the hosted keys and backup for the local backend. It leaves .env, Railway and Vercel unchanged. To choose other local models, set OLLAMA_CHAT_MODEL or OLLAMA_EMBED_MODEL in .env before launching.

### Verify a generated answer

1. Open http://localhost:8080/api/health and check that rag_provider is ollama.
2. In Ask GameScope, ask “Explain how the Random Forest predicts sales.” Look for a generated response with numbered citations and inspect a source. A question about totals takes the analytics path and does not test generation.
3. If the first answer takes time, allow for indexing and model loading. Evidence-only fallback can occur if the model times out or returns invalid citations. Run docker compose --profile rag exec ollama ollama list and docker compose --profile rag logs --tail 60 ollama backend to investigate.
4. If a download fails, check storage and connectivity and rerun with -EnableAI. Previously installed models are reused.

### Stop or switch modes

~~~powershell
docker compose --profile rag down
~~~

This keeps the model volume and generated artifacts. To return to standard mode, run .\scripts\start-local.ps1 without the switch after shutdown. Standard startup uses your usual settings. With no provider available it still calculates supported statistics and returns source excerpts. See [hosted assistant](hosted_rag.md) for optional remote settings.

### Equivalent commands for other shells

After preparing the data and prediction model, run these commands from the repository root in order. Stop if any command fails.

~~~sh
docker compose -f compose.yaml -f compose.local-ai.yaml --profile rag up -d ollama
docker compose -f compose.yaml -f compose.local-ai.yaml --profile rag run --rm --no-deps -T prepare-models
docker compose -f compose.yaml -f compose.local-ai.yaml --profile rag up --build --force-recreate -d backend frontend
~~~
