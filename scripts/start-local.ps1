[CmdletBinding()]
param([switch]$RebuildArtifacts)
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
    docker compose up --build --force-recreate -d backend frontend
    if ($LASTEXITCODE -ne 0) { throw "Startup failed. Check Docker Desktop and docker compose logs." }
    for ($attempt = 0; $attempt -lt 20; $attempt++) {
        try {
            $api = Invoke-RestMethod -Uri "http://127.0.0.1:8080/api/ready" -TimeoutSec 5
            if ($api.status -eq "ready" -and $api.model_loaded) {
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
