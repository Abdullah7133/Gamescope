[CmdletBinding()]
param([switch]$RebuildArtifacts, [switch]$EnableAI)
$ErrorActionPreference = "Stop"
Push-Location (Join-Path $PSScriptRoot "..")
try {
    $data = "data/processed/cleaned_video_games.csv"
    $model = "backend/ml/game_sales_model.joblib"
    $raw = "data/raw/Video_Games_Sales_as_at_22_Dec_2016.csv"
    $ready = (Test-Path $data -PathType Leaf) -and (Test-Path $model -PathType Leaf) -and (Get-Item $data).Length -gt 0 -and (Get-Item $model).Length -gt 0
    if ($RebuildArtifacts -or !$ready) {
        if (!$RebuildArtifacts -and ((Test-Path $data) -or (Test-Path $model))) {
            throw "Incomplete artifacts. Back up the outputs before using -RebuildArtifacts."
        }
        if (!(Test-Path $raw -PathType Leaf) -or (Get-Item $raw).Length -eq 0) {
            throw "Extract the Kaggle CSV into $raw first. See docs/local-quickstart.md."
        }
        $options = @()
        if ($RebuildArtifacts) { $options += "--force" }
        docker compose -f compose.setup.yaml run --build --rm prepare @options
        if ($LASTEXITCODE -ne 0) { throw "Artifact preparation failed." }
    }
    $composeArgs = @()
    if ($EnableAI) {
        $composeArgs = @("-f", "compose.yaml", "-f", "compose.local-ai.yaml", "--profile", "rag")
        Write-Host "Starting local Ollama. The first run downloads two models."
        docker compose @composeArgs up -d ollama
        if ($LASTEXITCODE -ne 0) { throw "Could not start Ollama. Check Docker Desktop." }
        docker compose @composeArgs run --rm --no-deps -T prepare-models
        if ($LASTEXITCODE -ne 0) {
            throw "Local AI preparation failed. Check disk space, network and docker compose logs ollama. Retry with -EnableAI."
        }
    }
    docker compose @composeArgs up --build --force-recreate -d backend frontend
    if ($LASTEXITCODE -ne 0) { throw "Startup failed. Check Docker Desktop and docker compose logs." }
    for ($attempt = 0; $attempt -lt 20; $attempt++) {
        try {
            $api = Invoke-RestMethod -Uri "http://127.0.0.1:8080/api/ready" -TimeoutSec 5
            if ($api.status -eq "ready" -and $api.model_loaded) {
                if ($EnableAI) {
                    $health = Invoke-RestMethod -Uri "http://127.0.0.1:8080/api/health" -TimeoutSec 5
                    if (!$health.rag_configured -or $health.rag_provider -ne "ollama") {
                        throw "Backend did not select Ollama."
                    }
                    Write-Host "Ollama models installed. Test a cited answer in Ask GameScope."
                }
                Write-Host "GameScope is ready at http://localhost:8080 ($($api.records) records)"
                return
            }
        } catch { Write-Verbose $_.Exception.Message }
        Start-Sleep -Seconds 2
    }
    throw "Readiness check failed. Run docker compose logs backend frontend."
} finally {
    Pop-Location
}
