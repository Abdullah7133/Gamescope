# GameScope

**Video Game Market Intelligence**

An interactive video game market analytics platform for exploring historical sales, comparing genres and platforms, identifying leading publishers, and estimating global sales from a game's attributes.

GameScope brings exploratory data analysis, historical sales prediction and a source-aware research assistant into a responsive, gaming-inspired workspace. Sales are expressed in millions of copies, not monetary revenue.

## Run the integrated application

The backend and dashboard are separate services. See the [Windows setup](docs/application_setup.md) and the existing [Render deployment guide](docs/render_setup.md) for the original application setup and deployment template.

- Repository: [Abdullah7133/Gamescope](https://github.com/Abdullah7133/Gamescope)
- Hosted dashboard identified in the contribution guide: [GameScope](https://gamescope-seven.vercel.app/)
- Redesign review branch: `feature/ui-redesign`

The screenshots below were captured from the redesigned local application. The hosted dashboard may differ until the redesign is reviewed, merged and deployed. Hosted availability and production configuration were not revalidated as part of the UI redesign.

### Interface Preview — Redesigned Dashboard

![GameScope's redesigned Market Overview with historical dataset](docs/screenshots/after-ui-Market%20Overview.png)

The preview shows the live local API's unfiltered historical dataset: **16,719 release records**, **11,562 distinct titles**, **8,920.3M global copies**, **31 platforms**, and **12 genres**. Median sales are **0.17M per release**. These are observed dataset values, not synthetic mockup numbers.

#### Explore the Desktop Pages

| Workspace | Purpose |
|---|---|
| [Market Overview](docs/screenshots/after-ui-Market%20Overview.png) | Market KPIs, sales trends, regional shares and genre comparisons |
| [EDA Insights](docs/screenshots/after-ui-EDA%20Insights.png) | Sales distribution, review coverage and analytical interpretation |
| [Game Library](docs/screenshots/after-ui-Game%20Library.png) | Search, filter, sort and compare historical game releases |
| [Sales Prediction](docs/screenshots/after-ui-Sales%20Prediction.png) | Attribute-based estimates and historical model diagnostics |
| [Ask GameScope](docs/screenshots/after-ui-Ask%20GameScope.png) | Suggested questions, dataset analytics, source citations and fallback feedback |

#### Responsive Mobile Interface

| Market Overview | Navigation Drawer |
|:---:|:---:|
| ![Mobile overview](docs/screenshots/after-ui-Mobile%20Overview.png) | ![Mobile navigation drawer](docs/screenshots/after-ui-Mobile%20Sidebar.png) |

The responsive interface uses an illustrated navy sidebar, controller artwork, compact filters, color-coded KPI cards and consistent typography. The dashboard remains interactive and driven by the existing API.

See the [UI redesign audit, before/after evidence and verification results](docs/ui-redesign.md) for design decisions, implementation phases A1–A6, test results and known limitations.

## Application Features

- **Market Overview:** interactive KPIs, release-year sales trends, regional market shares and top genres; filter by platform, genre, publisher and release year.
- **EDA Insights:** sales distributions, mean/median comparisons, review-score coverage, and model-related analytics.
- **Game Library:** search, sort, paginate and compare individual game/platform release records.
- **Sales Prediction:** estimate historical global copies using the exported Random Forest model and inspect held-out performance and limitations.
- **Ask GameScope:** dataset-derived analytics, retrieval-augmented answers when generation is configured, clickable source citations and explicit evidence-only fallback.
- **Responsive interface:** desktop sidebar and mobile drawer, readable cards and charts, and consistent controls across all five pages.
- **REST API:** analytical and predictive services provided by FastAPI.

## Technologies

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Scikit-learn
- FastAPI
- React and Recharts
- LangChain and FAISS; optional Ollama or Gemini generation providers
- Docker

## Getting Started

### Clone the Repository

```bash
git clone https://github.com/Abdullah7133/Gamescope.git
cd Gamescope
```

To review the redesign before its merge, switch to the review branch:

```bash
git switch feature/ui-redesign
```

The previous application deployment template uses `release/application`; consult its existing setup guide when working with that release.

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

- Dashboard: http://127.0.0.1:5173 (use the actual URL printed by Vite if this port is occupied)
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
- [x] UI redesign implementation (A1–A6), local build and basic manual real-data checks
- [ ] Complete formal QA, edge-case and accessibility verification
- [ ] Verify configured generated assistant responses and Docker on the project machine
- [ ] Owner review, merge and approved deployment of the redesigned interface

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

Under active development. The machine learning and integrated application implementations are complete, and the redesigned frontend has passed a local production build and basic manual checks of the market dashboard, EDA, library, prediction, assistant analytics, fallback and responsive layout. The redesign awaits repository-owner review.

### Local Verification and Known Limitations

- `npm run build`: successful with Vite 6.4.6 (1,994 modules, 7.01 seconds). A non-blocking warning was reported for a JavaScript bundle larger than 500 kB.
- Dataset analytics and source citations were observed working locally.
- Generated assistant responses were unavailable in the local environment. The Ollama provider reported a connection error, while evidence-only fallback displayed retrieved sources. Earlier interface screenshots also show fallback behavior. Gemini/provider setup is a separate configuration task, not part of the visual redesign.
- Formal keyboard, accessibility and edge-case checks, full RAG generation, and Docker verification remain outstanding.
- The redesign does not change backend API contracts, the trained model, datasets, credentials or production deployment settings.

For the detailed review record, see [UI redesign and local verification](docs/ui-redesign.md).
