# GameScope — application implementation report

GameScope explores historical video game sales, estimates global sales from pre-release features, and answers gaming-market questions using retrieved source notes. The application extends the existing notebooks without changing them.

## Data and ML

Notebook 02 produces the validated 16,719-row, 16-column historical dataset. Notebook 04 filters the data for modeling and trains a log-target Random Forest. The final model uses platform, genre, publisher and release year; it excludes regional sales and post-release review scores from its inputs. It was selected using 2013 validation data, retrained on 1980–2013, and tested on 1,187 records from 2014–2015. Reported test results, in million copies for error metrics:

| Metric | Median baseline | Final model |
|---|---:|---:|
| MAE | 0.4630 | 0.4492 |
| RMSE | 1.2115 | 1.0635 |
| R² | -0.0776 | 0.1696 |

The model outperformed the baseline, but its predictive accuracy is modest. Historical sales have uneven observation periods and the four features omit key commercial factors. The application labels predictions accordingly and warns about unseen values and out-of-period releases.

## Application features

- Live KPI cards and filters, historical sales and counts by release year, regional shares and genre breakdowns, genre/platform/publisher comparisons, top releases, and computed market context.
- Searchable, sortable, paginated release records with two-record comparison.
- Validated prediction form backed by the exact notebook-exported model and preprocessor.
- Local document retrieval using LangChain, Ollama embeddings and FAISS; generation with a local Ollama language model, shown alongside source snippets and links. Evidence-only mode is clearly identified when generation is unavailable.
- Numerical historical market questions use deterministic Pandas analytics, rather than an LLM's guessed numbers.
- Docker definitions, Compose orchestration, source provenance, setup documentation and synthetic backend tests.

## Verification and remaining work

All 17 backend tests passed with synthetic fixtures, including a LangChain/FAISS integration test against a simulated local Ollama HTTP endpoint. The React production build and separate-origin browser check succeeded, and a local Chromium browser smoke test passed for filtering, searching and comparing records, prediction, evidence-only and numerical assistant responses, and mobile navigation. These tests use synthetic fixtures rather than redistributed Kaggle observations. The simulated Ollama test checks the integration protocol, not actual model quality or live generation. The actual Kaggle CSV and exported model must be supplied by the repository members. Local test results and screenshots should be recorded after successful execution using the real artifacts, including a full Ollama-generated RAG answer and Docker stack. Public deployment was not performed. See the [revised exploratory analysis](eda_findings.md) for market findings. See `application_setup.md` for final validation steps and `application_design.md` for explanation of the architecture.
