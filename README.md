# GameScope

**Video Game Market Intelligence**

**Project status — Complete** · [Live dashboard](https://gamescope-seven.vercel.app/) · [Docker quickstart](docs/local-quickstart.md)

An interactive video game market analytics platform for exploring historical sales, comparing genres and platforms, identifying leading publishers, and estimating global sales from a game's attributes.

GameScope brings exploratory data analysis, historical sales prediction and a source-aware research assistant into a responsive, gaming-inspired workspace. Sales are expressed in millions of copies, not monetary revenue.

## Team Members

GameScope is a two-member university data science project. Both team members share responsibility for reviewing, testing and explaining the complete application.

| Team member | GitHub | Main contributions |
|---|---|---|
| **Afnan Fatima** | [@afnanfatima123](https://github.com/afnanfatima123) | Data inspection, cleaning and EDA revision contributions; responsive frontend redesign (Phase A); technical and user documentation (Phase B); accessibility, regression testing and QA handover (Phase C). |
| **Abdullah Anwar** | [@Abdullah7133](https://github.com/Abdullah7133) | Repository ownership and project coordination; integrated application, backend and deployment maintenance; AI provider integration and troubleshooting; code review and merging approved contributions. |

## Project Links

- Repository: [Abdullah7133/Gamescope](https://github.com/Abdullah7133/Gamescope)
- Hosted dashboard: [GameScope](https://gamescope-seven.vercel.app/)
- Local setup: [Windows application setup](docs/application_setup.md)

The UI redesign, project documentation and frontend quality work (Phases A–C) have been reviewed and merged into the main branch. The screenshots below show the redesigned local application. The repository maintainer has reported successful hosted dashboard and prediction verification; the Phase C test results in the QA checklist are local results.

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
- **Accessibility and feedback:** keyboard navigation, visible focus, accessible table scrolling, improved filter dropdowns, automatic API health checks, and retry handling for failed requests.
- **REST API:** analytical and predictive services provided by FastAPI.

## Technology Stack

| Layer | Technology |
|---|---|
| Data preparation | Python, Pandas, NumPy |
| Exploratory analysis | Jupyter Notebook, Matplotlib, Seaborn |
| Machine learning | Scikit-learn, Random Forest Regressor, Joblib |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite, Recharts |
| Retrieval and generation | LangChain, FAISS, optional Ollama, Gemini or Grok provider |
| Packaging | Docker, Docker Compose |

## Getting Started

### Docker quickstart on Windows

With Docker Desktop running in Linux container mode, clone this repository and extract the [Kaggle dataset](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings) into `data/raw/`. Choose one command from the project root in PowerShell.

| Mode | Command |
|---|---|
| Dashboard, predictions and source search | `.\scripts\start-local.ps1` |
| Same features plus local Ollama answers | `.\scripts\start-local.ps1 -EnableAI` |

Open http://localhost:8080 when ready. Local AI downloads two models on first use and reuses them on later runs. See the [Docker quickstart](docs/local-quickstart.md) for setup, verification and shutdown. The steps below cover a native installation.

### 1. Prerequisites

- Git and Python with pip.
- Node.js and npm (required for the React frontend).
- The original Kaggle dataset and sufficient storage for the generated artifacts.
- Optional: a configured RAG provider (Ollama, Gemini or opt-in xAI Grok) for generated assistant answers. Docker Desktop is only needed for the container-based setup.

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

The analytics and prediction features do not require an LLM API key. Generated assistant answers require a working RAG provider. The current backend supports Ollama (default), Gemini and opt-in xAI Grok. Follow the [local setup guide](docs/application_setup.md) for Ollama and the [hosted RAG notes](docs/hosted_rag.md) for hosted configuration. Never commit credentials or put them in frontend environment variables.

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
| [Frontend QA checklist](docs/qa-checklist.md) | Responsiveness, accessibility, functional regression tests, build results and known limitations |

## Completed milestones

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
- [x] [Windows quickstart](docs/local-quickstart.md) with automatic data preparation, training and restart checks
- [x] Optional local Ollama container with automatic model downloads and cache reuse
- [x] Verified live Gemini answers with source citations
- [x] Implemented optional Grok backup and tested simulated provider failures
- [x] Backend suite passed 29 tests including simulated provider failures and fallback
- [x] React production build and browser smoke tests with synthetic fixtures
- [x] UI redesign implementation (A1–A6), local build and basic manual real-data checks
- [x] Phase C: [frontend regression, responsive and accessibility checks](docs/qa-checklist.md), with identified issues addressed and limitations recorded
- [x] Phase C quality and handover pull request merged
- [x] AI provider troubleshooting and integration updates
- [x] Repository-owner merge of the redesigned interface
- [x] Confirmed hosted redesign, dashboard and live prediction
- [x] Phase B project documentation (B1–B5): setup, architecture/API, data/model, deployment and illustrated user guide
- [x] Phase B documentation merged

## Machine Learning Results

The selected model is a Random Forest Regressor with 100 trees, maximum depth 12, and a log-transformed sales target. It uses platform, genre, publisher, and release year as inputs.

Final held-out test results (2014–2015):

| Metric | Median Baseline | Final Model |
|---|---:|---:|
| MAE (million copies) | 0.4630 | 0.4492 |
| RMSE (million copies) | 1.2115 | 1.0635 |
| R² | -0.0776 | 0.1696 |

The model improves on the baseline but has limited predictive accuracy. Sales estimates are based on historical data and should not be treated as reliable forecasts for modern releases. See the [ML notebook](notebooks/04_machine_learning.ipynb) for the full methodology and limitations.

## Project Status and Verification

All planned semester project features are complete and merged into `main`. The dashboard runs on Vercel and the API runs on Railway.

### Partner contribution milestones

| Phase | Scope | Status |
|---|---|---|
| A (A1–A6) | UI design audit, responsive redesign and visual evidence | Complete and merged |
| B (B1–B5) | Setup, architecture, API, ML methodology, deployment and illustrated user guide | Complete and merged |
| C (C1–C3) | Responsive verification, accessibility, interface feedback and regression testing | Complete and merged |

### Quality assurance

| Check | Recorded result |
|---|---|
| Responsive layouts | Manually verified at 360, 768 and 1440 px in Chrome DevTools |
| Core application workflows | All five pages checked manually, with limitations recorded |
| Frontend production build (Phase C) | Passed — Vite 6.4.6, 1,994 modules, 6.95 seconds |
| Existing backend tests (Phase C) | 25/25 passed |
| Backend tests after provider updates | 29/29 passed |
| Standard Windows Docker startup and restart | Passed on the maintainer’s machine |
| Local AI setup | 3/3 simulated checks passed for first launch, cache reuse, download recovery and timeout handling |
| Frontend lint/test scripts | No separate scripts available at the Phase C checkpoint |

For the detailed point-in-time test results, evidence and unresolved items, see the [Phase C QA checklist](docs/qa-checklist.md) and [UI redesign verification record](docs/ui-redesign.md).

### Assistant provider status

The hosted Gemini assistant returned cited answers to questions about the Random Forest and game sales factors. Tests covered Grok fallback and local Ollama setup with simulated responses. Live Grok generation and local Ollama inference remain unverified.

Generated responses depend on the selected provider, model, credentials and service availability. Refer to the [hosted RAG guide](docs/hosted_rag.md) for configuration. The Phase C QA checklist remains a historical record of the checks performed before the provider update.

### Known limitations

- The dataset is a historical 2016 snapshot; incomplete review coverage, missing release years and skewed sales limit interpretation. Sales grouped by release year are not annual revenue or complete lifetime sales.
- Model estimates do not account for budget, marketing, franchise strength or modern market shifts; held-out results indicate limited explanatory power.
- The final Phase C build succeeded with a non-blocking JavaScript bundle-size warning (649.73 kB minified; 182.24 kB gzip).
- Phase C backend tests emitted a dependency deprecation warning for `langchain-community`; the maintenance follow-up is recorded in the QA checklist.
- Responsive and keyboard checks were performed manually, not as a complete WCAG, screen-reader or physical-device audit. Physical-device and Docker verification were not included in the Phase C test scope.
- Keep API keys in server-side environment configuration; never commit secrets. The frontend redesign and quality work did not change the trained model, datasets or backend API contracts.
