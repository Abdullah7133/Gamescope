# GameScope

**Video Game Market Intelligence**

GameScope is a data science project designed to explore historical video game market trends, analyze regional consumer preferences, predict global game sales, and provide interactive, data-driven insights.

## Planned Features

- Exploratory data analysis of the video game market.
- Interactive market intelligence dashboard.
- Global sales prediction using machine learning.
- AI-powered question answering using retrieval-augmented generation (RAG).
- REST API for accessing analytical and predictive services.

## Technologies

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Scikit-learn
- FastAPI
- React and Recharts
- LangChain and FAISS
- Docker

## Getting Started

### Clone the Repository

```bash
git clone https://github.com/Abdullah7133/Gamescope.git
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

## Development Roadmap

- [x] Repository initialization
- [x] Project directory structure
- [x] Python environment setup
- [x] Data inspection and validation
- [x] Data cleaning
- [x] Initial exploratory data analysis
- [ ] Exploratory data analysis revision
- [x] Machine learning research
- [x] Model training and evaluation
- [x] Model export and verification
- [ ] Backend API development
- [ ] Interactive dashboard
- [ ] RAG integration
- [ ] Docker containerization
- [ ] Deployment and testing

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

Under active development. The machine learning phase is complete, including model export and verification. EDA revision, backend integration, dashboard development, RAG, and deployment remain pending.
