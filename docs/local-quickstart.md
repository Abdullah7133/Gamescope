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

## Optional generated answers

Without a model the assistant still calculates supported statistics and can show source excerpts.
For hosted providers see [hosted assistant](hosted_rag.md). For local generation use the default Ollama settings and allow additional disk space for the following downloads.

~~~powershell
docker compose --profile rag up -d
docker compose exec ollama ollama pull nomic-embed-text
docker compose exec ollama ollama pull llama3.2:1b
~~~

To stop all local services run docker compose --profile rag down. The generated files stay on disk.
