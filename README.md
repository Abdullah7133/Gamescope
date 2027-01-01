# GameScope

**Video Game Market Intelligence**

An interactive video game market analytics platform for exploring historical sales, comparing genres and platforms, identifying leading publishers, and estimating global sales from a game's attributes.

GameScope brings exploratory data analysis, historical sales prediction and a source-aware research assistant into a responsive, gaming-inspired workspace. Sales are expressed in millions of copies, not monetary revenue.

## Project Links

- Repository: [Abdullah7133/Gamescope](https://github.com/Abdullah7133/Gamescope)
- Hosted dashboard: [GameScope](https://gamescope-seven.vercel.app/)
- Local setup: [Windows application setup](docs/application_setup.md)

The UI redesign (A1–A6) has been merged into the main branch. The screenshots below show the redesigned local application. Hosted availability and the production deployment of the merged redesign have not been independently revalidated.

## Interface Preview — Redesigned Dashboard

![GameScope's redesigned Market Overview with historical dataset](docs/screenshots/after-ui-Market%20Overview.png)

The preview shows the live local API's unfiltered historical dataset: **16,719 release records**, **11,562 distinct titles**, **8,920.3M global copies**, **31 platforms**, and **12 genres**. Median sales are **0.17M per release**. These are observed dataset values, not synthetic mockup numbers.

### Explore the Desktop Pages

| Workspace | Purpose |
|---|---|
| [Market Overview](docs/screenshots/after-ui-Market%20Overview.png) | Market KPIs, sales trends, regional shares and genre comparisons |
| [EDA Insights](docs/screenshots/after-ui-EDA%20Insights.png) | Sales distribution, review coverage and analytical interpretation |
| [Game Library](docs/screenshots/after-ui-Game%20Library.png) | Search, filter, sort and compare historical game releases |
| [Sales Prediction](docs/screenshots/after-ui-Sales%20Prediction.png) | Attribute-based estimates and historical model diagnostics |
| [Ask GameScope](docs/screenshots/after-ui-Ask%20GameScope.png) | Suggested questions, dataset analytics, source citations and fallback feedback |

### Responsive Mobile Interface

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

## Technology Stack

| Layer | Technology |
|---|---|
| Data preparation | Python, Pandas, NumPy |
| Exploratory analysis | Jupyter Notebook, Matplotlib, Seaborn |
| Machine learning | Scikit-learn, Random Forest Regressor, Joblib |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite, Recharts |
| Retrieval and generation | LangChain, FAISS, optional Ollama or Gemini provider |
| Packaging | Docker, Docker Compose |

## Getting Started

### 1. Prerequisites

- Git and Python with pip.
- Node.js and npm (required for the React frontend).
- The original Kaggle dataset and sufficient storage for the generated artifacts.
- Optional: Ollama for local generated RAG answers, or a configured Gemini provider. Docker Desktop is only needed for the container-based setup.

Use the Python environment that generated the model, or regenerate the model using the environment in which it will be served.

### 2. Clone and prepare the Python environment

Open Windows Command Prompt (CMD):

```cmd
git clone https://github.com/Abdullah7133/Gamescope.git
cd Gamescope
git switch main
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

For an existing clone, save local changes before switching to main and use `git pull --ff-only origin main` to update it.

### 3. Obtain the dataset and generate the artifacts

GameScope uses the [Video Game Sales with Ratings](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings) dataset published on Kaggle by the account `rush4ratio`, combining VGChartz sales data with Metacritic review information. The source is a historical snapshot, not a live market feed.

1. Download the dataset and extract `Video_Games_Sales_as_at_22_Dec_2016.csv`.
2. Place it inside `data/raw/`.
3. Start Jupyter from the repository root:

   ```cmd
   python -m notebook
   ```

4. Run [Notebook 02 — Data Cleaning](notebooks/02_data_cleaning.ipynb) to create `data/processed/cleaned_video_games.csv`.
5. Run [Notebook 04 — Machine Learning](notebooks/04_machine_learning.ipynb) to train, evaluate and export `backend/ml/game_sales_model.joblib`.

The raw and processed CSV files and generated model are not distributed in Git. Keep them local and load only trusted model artifacts. All dataset rights remain with their respective holders. See the [data dictionary](docs/data_dictionary.md), [cleaning documentation](docs/data_cleaning.md), and [EDA findings](docs/eda_findings.md) for additional context.

### 4. Start FastAPI (CMD window 1)

From the repository root with the virtual environment activated:

```cmd
python -m pip install -r backend/requirements-api.txt
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Leave this terminal running. Open [API health](http://127.0.0.1:8000/api/health) and [interactive API documentation](http://127.0.0.1:8000/docs).

### 5. Start React (CMD window 2)

Open a second Command Prompt at the repository root:

```cmd
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:5173 or the actual local URL printed by Vite if the default port is occupied. Keep both terminals running.

### 6. Configure the optional assistant provider

The analytics and prediction features do not require an LLM API key. Generated assistant answers require a working RAG provider. The current backend supports Ollama (default) and Gemini. Follow the [local setup guide](docs/application_setup.md) for Ollama and the [hosted RAG notes](docs/hosted_rag.md) for hosted configuration. Never commit credentials or put them in frontend environment variables.

If the provider is unavailable, the assistant can return evidence-only fallback responses; dataset calculations remain a separate path.

### 7. Verify the application

From the repository root with FastAPI running and the Python environment activated:

```cmd
python -m unittest discover -s backend/tests -v
python scripts/check_application.py
```

For the frontend production build, run from the repository root in another terminal:

```cmd
cd frontend
npm run build
```

The smoke test also supports `--rag` to require generated responses; a fallback alone does not demonstrate full generative RAG. The [Windows setup guide](docs/application_setup.md) includes detailed verification and Docker instructions.

## Repository Structure

```text
Gamescope/
├── backend/
│   ├── app/                # FastAPI routes, analytics, insights, prediction
│   ├── ml/                 # Local exported model (generated, not tracked)
│   ├── rag/                # Retrieval and provider adapters
│   ├── tests/              # Backend test suite
│   ├── Dockerfile
│   └── requirements-api.txt
├── data/
│   ├── raw/                # Local original Kaggle CSV
│   └── processed/          # Local cleaned CSV
├── docs/                   # Setup, analysis, design, and screenshots
├── frontend/
│   ├── src/                # React UI, API client, styles and assets
│   ├── package.json
│   └── vite.config.js
├── knowledge_base/         # Source notes used by the research assistant
├── notebooks/
│   ├── 01_data_inspection.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_analysis.ipynb
│   └── 04_machine_learning.ipynb
├── scripts/
│   └── check_application.py
├── .env.example            # Configuration template (no private keys)
├── compose.yaml            # Local container stack
├── render.yaml             # Existing Render deployment template
├── requirements.txt        # Notebook dependencies
└── README.md
```

## Documentation

| Document | Purpose |
|---|---|
| [Windows application setup](docs/application_setup.md) | Local setup, assistant configuration, Docker and checks |
| [System architecture](docs/architecture.md) | Components, data flow and deployment roles |
| [API reference](docs/api.md) | Endpoints, request validation, response fields and examples |
| [Data pipeline and model evaluation](docs/data-and-model.md) | Cleaning, EDA, chronological validation and model limitations |
| [Deployment and troubleshooting](docs/deployment.md) | Vercel, Railway, artifact provisioning and optional generation |
| [Illustrated user guide](docs/user-guide.md) | Dashboard workflows, screenshots and contribution acknowledgments |
| [Application design](docs/application_design.md) | Existing architecture, API and viva notes |
| [Application report](docs/application_report.md) | Application implementation report |
| [Data cleaning](docs/data_cleaning.md) | Data preparation decisions |
| [Data dictionary](docs/data_dictionary.md) | Dataset fields and definitions |
| [EDA findings](docs/eda_findings.md) | Exploratory analysis findings |
| [Hosted RAG notes](docs/hosted_rag.md) | Hosted assistant configuration |
| [Render setup](docs/render_setup.md) | Existing alternative deployment template |
| [UI redesign](docs/ui-redesign.md) | Design rationale and before/after evidence |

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
- [x] Previously reported synthetic API tests (17 passed, including simulated Ollama integration; not rerun for this README update)
- [x] React production build and browser smoke tests with synthetic fixtures
- [x] UI redesign implementation (A1–A6), local build and basic manual real-data checks
- [ ] Complete formal QA, edge-case and accessibility verification
- [ ] Verify configured generated assistant responses and Docker on the project machine
- [x] Repository-owner merge of the redesigned interface
- [ ] Confirm deployment of the merged redesign on the hosted application
- [x] Phase B project documentation (B1–B5): setup, architecture/API, data/model, deployment and illustrated user guide
- [ ] Repository-owner review and merge of the Phase B documentation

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

Under active development. The machine learning and integrated application implementations are complete, and the redesigned frontend has passed a local production build and basic manual checks of the market dashboard, EDA, library, prediction, assistant analytics, fallback and responsive layout. The UI redesign has been merged; hosted deployment and formal QA still require verification.

### Local Verification and Known Limitations

- The dataset is a historical 2016 snapshot; incomplete review coverage, missing release years and skewed sales limit interpretation. Sales grouped by release year are not annual revenue or complete lifetime sales.
- Model estimates do not account for budget, marketing, franchise strength, or modern market shifts; the held-out results indicate limited explanatory power.

- `npm run build`: successful with Vite 6.4.6 (1,994 modules, 7.01 seconds). A non-blocking warning was reported for a JavaScript bundle larger than 500 kB.
- Dataset analytics and source citations were observed working locally.
- Generated assistant responses were unavailable in the local environment. The Ollama provider reported a connection error, while evidence-only fallback displayed retrieved sources. Earlier interface screenshots also show fallback behavior. Gemini/provider setup is a separate configuration task, not part of the visual redesign.
- Formal keyboard, accessibility and edge-case checks, full RAG generation, and Docker verification remain outstanding.
- The redesign does not change backend API contracts, the trained model, datasets, credentials or production deployment settings.

For the detailed review record, see [UI redesign and local verification](docs/ui-redesign.md).
