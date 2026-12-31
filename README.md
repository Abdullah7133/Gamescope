# GameScope

**Video Game Market Intelligence**

An interactive video game market analytics platform for exploring historical sales, comparing genres and platforms, identifying leading publishers, and estimating global sales from a game's attributes.

## Run the integrated application

The merged project is on **main**. The deployment template targets **release/application**. See the [Windows setup](docs/application_setup.md) and [Render deployment guide](docs/render_setup.md). The backend and dashboard are separate services. Live URLs are pending deployment.

### Interface preview

These browser screenshots use synthetic records and a temporary test model. The figures illustrate the interface and do not represent historical findings.

![Market overview with synthetic data](docs/screenshots/overview.webp)

[Sales prediction](docs/screenshots/prediction.webp) · [Assistant](docs/screenshots/assistant.webp) · [Mobile layout](docs/screenshots/mobile.webp)

## Application Features

- Exploratory data analysis of the video game market.
- Interactive market intelligence dashboard.
- Global sales prediction using machine learning.
- Grounded gaming-market questions using local retrieval-augmented generation (RAG).
- REST API for accessing analytical and predictive services.

## Technologies

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Scikit-learn
- FastAPI
- React and Recharts
- LangChain, FAISS and Ollama
- Docker

## Getting Started

### Clone the Repository

```bash
git clone --branch release/application https://github.com/Abdullah7133/Gamescope.git
cd Gamescope
```

### Set Up the Python Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Launch Jupyter Notebook

```bash
python -m notebook
```

## Dataset

GameScope uses the **Video Game Sales with Ratings** dataset compiled by Rush Kirubi and hosted on Kaggle.

**Source:** https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings

### Setup Instructions

1. Download the dataset from Kaggle.
2. Extract `Video_Games_Sales_as_at_22_Dec_2016.csv`.
3. Place the CSV inside `data/raw/`.
4. Open `notebooks/02_data_cleaning.ipynb` in Jupyter and run all cells to generate `data/processed/cleaned_video_games.csv`.
5. Open `notebooks/04_machine_learning.ipynb` and run all cells to train, evaluate and export `backend/ml/game_sales_model.joblib`.

The processed dataset and generated model are excluded from Git tracking and must be regenerated locally.

The original dataset is not redistributed through this repository. All rights remain with their respective holders.

## Run the Application

After generating the local CSV and model, follow the detailed [Windows 11 application setup](docs/application_setup.md), including FastAPI, React, local Ollama RAG and Docker Compose.

Quick start from the repository root with the virtual environment active:

```powershell
python -m pip install -r backend/requirements-api.txt
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

In a second PowerShell window:

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

- Dashboard: http://127.0.0.1:5173
- API documentation: http://127.0.0.1:8000/docs
- Docker dashboard: http://localhost:8080 (see the setup guide)
- [Architecture, API and viva guide](docs/application_design.md)
- [Application report](docs/application_report.md)

## Development Roadmap

- [x] Repository initialization
- [x] Project directory structure
- [x] Python environment setup
- [x] Data inspection and validation
- [x] Data cleaning
- [x] Initial exploratory data analysis
- [x] Exploratory data analysis revision and [market findings](docs/eda_findings.md)
- [x] Machine learning research
- [x] Model training and evaluation
- [x] Model export and verification
- [x] Backend API implementation
- [x] Interactive dashboard implementation
- [x] RAG integration code and source notes
- [x] Docker configuration
- [x] Synthetic API tests (17 passed, including simulated Ollama integration)
- [x] React production build and browser smoke tests with synthetic fixtures
- [ ] Verify real-data workflows, live Ollama and Docker on the project machine
- [ ] Deployment (subject to hosting and data permissions)

## Machine Learning Results

The selected model is a Random Forest Regressor with 100 trees, maximum depth 12, and a log-transformed sales target. It uses platform, genre, publisher, and release year as inputs.

Final held-out test results (2014–2015):

| Metric | Median Baseline | Final Model |
|---|---:|---:|
| MAE (million copies) | 0.4630 | 0.4492 |
| RMSE (million copies) | 1.2115 | 1.0635 |
| R² | -0.0776 | 0.1696 |

The model improves on the baseline but has limited predictive accuracy. Sales estimates are based on historical data and should not be treated as reliable forecasts for modern releases. See the [ML notebook](notebooks/04_machine_learning.ipynb) for the full methodology and limitations.

## Project Status

Under active development. The machine learning phase is complete; the application implementation is ready for local validation. Real-data integration checks, full local RAG demonstration, Docker launch and any approved public deployment remain to be verified.
