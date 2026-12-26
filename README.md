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
4. Once available, execute the data cleaning notebook to generate the processed dataset.

The original dataset is not redistributed through this repository. All rights remain with their respective holders.

## Development Roadmap

- [x] Repository initialization
- [x] Project directory structure
- [x] Python environment setup
- [x] Data inspection and validation
- [x] Data cleaning
- [x] Exploratory data analysis
- [ ] Machine learning research
- [ ] Model training and evaluation
- [ ] Backend API development
- [ ] Interactive dashboard
- [ ] RAG integration
- [ ] Docker containerization
- [ ] Deployment and testing

## Project Status

Under active development.
