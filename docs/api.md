# GameScope — API Reference

## 1. API overview

GameScope API version **1.0.0** exposes ten JSON endpoints for historical analytics, prediction, model diagnostics and source-grounded assistance.

| Resource | URL (local development) |
|---|---|
| Base URL | `http://127.0.0.1:8000` |
| Interactive Swagger UI | <http://127.0.0.1:8000/docs> |
| Generated OpenAPI specification | <http://127.0.0.1:8000/openapi.json> |

This reference uses the supplied running server's OpenAPI 3.1.0 document for request parameters and schemas, and the backend return dictionaries for successful response structures. The current OpenAPI success schemas are empty objects (`{}`); they do not specify all response properties. The field descriptions below therefore document the current implementation rather than claiming that response models enforce these fields.

The examples use Windows CMD and include **synthetic test responses** generated from a temporary five-record dataset and tiny demonstration model, except where explicitly indicated. They are not real market figures, the project's production model outputs, or evidence of hosted availability.

## 2. Endpoint index

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Service status, artifact presence and provider configuration |
| GET | `/api/ready` | Verify dataset loading and model inference |
| GET | `/api/options` | Dataset filter choices |
| GET | `/api/overview` | Filtered market KPIs, series and rankings |
| GET | `/api/insights` | Filtered EDA statistics |
| GET | `/api/diagnostics` | Fixed-period model evaluation |
| GET | `/api/games` | Filter, search, sort and paginate release records |
| GET | `/api/prediction/options` | Categories learned during model fitting |
| POST | `/api/predict` | Historical sales estimate |
| POST | `/api/assistant` | Calculated analytics or source-grounded assistance |

## 3. Common request conventions

### 3.1 Shared filters

These are optional query parameters on `/api/overview`, `/api/insights` and `/api/games`, and keys of the optional `filters` object on `POST /api/assistant`.

| Name | Type | Validation / interpretation |
|---|---|---|
| `genre` | string or null | Maximum 120 characters; exact category match |
| `platform` | string or null | Maximum 120 characters; exact category match |
| `publisher` | string or null | Maximum 200 characters; exact category match |
| `year_from` | integer or null | 1980–2016; inclusive lower release-year bound |
| `year_to` | integer or null | 1980–2016; inclusive upper release-year bound |

Omit a query parameter to leave that dimension unrestricted. Category matching is exact and case-sensitive; empty category strings do not filter. If both year bounds are supplied, the starting year must not exceed the ending year. A filter may validly match zero records.

### 3.2 Response conventions

- Sales values are in **millions of copies** unless a field explicitly represents individual copies.
- Missing table values and unavailable medians/correlations are represented by JSON null.
- A release record is a game/platform observation, not necessarily a distinct title.
- Rankings and year series reflect historical observed sales, not annual transactions or revenue.
- GET requests have no JSON body. POST requests use `Content-Type: application/json`.
- No application-level authentication requirement is defined in the supplied FastAPI routes; provider keys are backend configuration, not request parameters.

## 4. Service and data readiness

### 4.1 GET /api/health

Checks whether the backend process responds, whether both artifacts exist, and which assistant configuration is selected. It does not load the dataset/model, check the provider connection or prove generated answers work.

```cmd
curl "http://127.0.0.1:8000/api/health"
```

```json
{
  "status": "ok",
  "data_file_present": true,
  "model_file_present": true,
  "rag_configured": false,
  "rag_provider": "disabled",
  "rag_note": "Configuration only. Test /api/assistant for a generated answer with sources."
}
```

### 4.2 GET /api/ready

Loads the cleaned CSV, rejects an empty dataset, loads the model and runs a PS4/Action/Ubisoft/2015 demonstration prediction. No input parameters. A missing or incompatible resource can produce HTTP 503.

```cmd
curl "http://127.0.0.1:8000/api/ready"
```

```json
{
  "status": "ready",
  "records": 5,
  "model_loaded": true
}
```

### 4.3 GET /api/options

Returns distinct non-null dataset genres, platforms and publishers, sorted, together with the minimum and maximum valid release years (1980–2016 defaults if no valid years). This is dataset coverage, not the model's learned category list.

```cmd
curl "http://127.0.0.1:8000/api/options"
```

```json
{
  "genres": [
    "Action",
    "Sports"
  ],
  "platforms": [
    "PS4",
    "Wii"
  ],
  "publishers": [
    "Fixture Publisher",
    "Ubisoft"
  ],
  "year_min": 2010,
  "year_max": 2015
}
```

## 5. Market analytics and EDA

### 5.1 GET /api/overview

Applies the shared filters and returns KPI and chart datasets.

```cmd
curl "http://127.0.0.1:8000/api/overview?genre=Action"
```

| Top-level field | Structure / meaning |
|---|---|
| `kpis` | `releases`, `unique_titles`, `global_sales`, `platforms`, `genres`, `median_sales`, `unknown_years` |
| `yearly` | Array of `year`, `sales`, `releases` for years 1980–2016 |
| `genres`, `platforms` | Up to 12 ranked groups, each with `name`, `sales`, `releases`, `median` |
| `publishers` | Up to 10 ranked publishers, same group fields plus `NA_Sales`, `EU_Sales`, `JP_Sales`, `Other_Sales`; excludes literal Unknown |
| `regions` | Four regional entries with `name` and `sales` |
| `regional_genres` | Genre `name` and four regional sales columns |
| `top_games` | Up to 10 releases with `Name`, `Platform`, `Publisher`, `Global_Sales` and four regional sales columns |

Unknown-year counts include missing or out-of-range years. Group rankings are descending by global sales. No matched rows can yield zero totals, null median and empty rank/series arrays; the four regional entries remain.

**Synthetic response excerpt** (some arrays omitted for brevity):

```json
{
  "kpis": {
    "releases": 4,
    "unique_titles": 4,
    "global_sales": 2.7,
    "platforms": 2,
    "genres": 1,
    "median_sales": 0.6499999999999999,
    "unknown_years": 0
  },
  "regions": [
    {
      "name": "North America",
      "sales": 1.3
    },
    {
      "name": "Europe",
      "sales": 0.8
    },
    {
      "name": "Japan",
      "sales": 0.25
    },
    {
      "name": "Other",
      "sales": 0.35
    }
  ]
}
```

### 5.2 GET /api/insights

Returns descriptive statistics for the filtered release records.

```cmd
curl "http://127.0.0.1:8000/api/insights?genre=Action"
```

| Field | Description |
|---|---|
| `count` | Number of matching releases |
| `mean`, `median` | Global sales per release |
| `fence` | Q3 + 1.5 × IQR |
| `outliers` | Count of sales strictly above the upper fence |
| `scores` | Critics and Players groups; each includes `label`, `rated`, `correlation`, `bands` |
| `scores[].bands` | Five bands of `name`, `count`, `median`; critic bands span 0–100 and player bands span 0–10 |
| `distribution` | Sales histogram entries with `name` and `count`, using edges 0, 0.1, 0.25, 0.5, 1, 2, 5, infinity |

Score bands exclude the upper endpoint except the final band. Correlation is Pearson correlation, rounded to 3 decimals, or null when there are too few valid pairs or insufficient variation. An empty subset returns only `{"count":0}`.

**Synthetic response excerpt** (remaining bands and histogram entries omitted):

```json
{
  "count": 4,
  "mean": 0.675,
  "median": 0.6499999999999999,
  "fence": 1.1124999999999998,
  "outliers": 0,
  "scores": [
    {
      "label": "Critics",
      "rated": 4,
      "correlation": 0.155,
      "bands": [
        {
          "name": "0–20",
          "count": 0,
          "median": null
        },
        {
          "name": "20–40",
          "count": 0,
          "median": null
        }
      ]
    }
  ],
  "distribution": [
    {
      "name": "<0.1",
      "count": 0
    },
    {
      "name": "0.1–0.25",
      "count": 0
    },
    {
      "name": "0.25–0.5",
      "count": 1
    }
  ]
}
```

### 5.3 GET /api/diagnostics

This endpoint does not take market filters. It uses the saved model and cleaned dataset, with training years 1980–2013 and test years 2014–2015 after dropping missing genres and release years.

```cmd
curl "http://127.0.0.1:8000/api/diagnostics"
```

| Field | Description |
|---|---|
| `count` | Number of test records |
| `importance` | `name`, `value` pairs for grouped importance as percentages (may be empty if dimensions do not correspond) |
| `mae` | Mean absolute residual in millions |
| `baseline` | MAE using the historical training median as the estimate |
| `points` | Array of `actual`, `estimate` for test releases |
| `errors` | Residual histogram entries with `name`, `count`; residual = actual − estimate |

The runtime endpoint returns MAE and the baseline, not RMSE or R². Those additional evaluation metrics are documented in the ML notebook and project README. A missing artifact or missing train/test period produces HTTP 503.

**Synthetic response excerpt** (histogram abbreviated):

```json
{
  "count": 2,
  "importance": [
    {
      "name": "Genre",
      "value": 33.33
    },
    {
      "name": "Platform",
      "value": 0.0
    },
    {
      "name": "Publisher",
      "value": 33.33
    },
    {
      "name": "Year",
      "value": 33.33
    }
  ],
  "mae": 0.09999999999999998,
  "baseline": 0.19999999999999996,
  "points": [
    {
      "actual": 0.4,
      "estimate": 0.5979139480908024
    },
    {
      "actual": 0.6,
      "estimate": 0.5979139480908024
    }
  ],
  "errors": [
    {
      "name": "<−1",
      "count": 0
    },
    {
      "name": "−1 to −.5",
      "count": 0
    },
    {
      "name": "−.5 to −.1",
      "count": 1
    }
  ]
}
```

## 6. Game library

### 6.1 GET /api/games

Accepts all shared filters plus:

| Name | Type | Default | Validation / meaning |
|---|---|---|---|
| `search` | string | empty | Max 200 characters; case-insensitive literal substring in Name or Publisher |
| `sort` | enum string | Global_Sales | One of the exact column names listed below |
| `order` | enum string | desc | asc or desc |
| `page` | integer | 1 | Minimum 1 |
| `page_size` | integer | 20 | 1–100 |

Allowed sort fields: `Critic_Score`, `User_Score`, `Name`, `Platform`, `Genre`, `Publisher`, `Year_of_Release`, `NA_Sales`, `EU_Sales`, `JP_Sales`, `Other_Sales`, `Global_Sales`.

Sorting is stable and missing values are placed last. `total` is the number of matched records before pagination. `items` lists the requested page and includes the twelve columns above. Comparison is managed in the browser using selected rows; there is no separate comparison API.

```cmd
curl "http://127.0.0.1:8000/api/games?platform=PS4&sort=Global_Sales&order=desc&page=1&page_size=1"
```

```json
{
  "items": [
    {
      "Critic_Score": 70,
      "User_Score": 7.0,
      "Name": "Fixture A",
      "Platform": "PS4",
      "Genre": "Action",
      "Publisher": "Ubisoft",
      "Year_of_Release": 2013,
      "NA_Sales": 0.3,
      "EU_Sales": 0.2,
      "JP_Sales": 0.1,
      "Other_Sales": 0.1,
      "Global_Sales": 0.7
    }
  ],
  "total": 4,
  "page": 1,
  "page_size": 1
}
```

## 7. Historical sales prediction

### 7.1 GET /api/prediction/options

Returns categories from the trained preprocessor and the training/test year limits. These may differ from the options available in the full cleaned dataset.

```cmd
curl "http://127.0.0.1:8000/api/prediction/options"
```

```json
{
  "platforms": [
    "PS4",
    "Wii"
  ],
  "genres": [
    "Action",
    "Sports"
  ],
  "publishers": [
    "Fixture Publisher",
    "Ubisoft"
  ],
  "training_year_min": 1980,
  "training_year_max": 2013,
  "test_year_max": 2015,
  "limitation": "Historical model trained through 2013 and tested on 2014–2015 releases. Estimates are in millions of copies, not guaranteed forecasts or revenue. New platforms, publishers and market conditions may be poorly represented."
}
```

### 7.2 POST /api/predict

All four fields are required.

| Name | Type | Validation |
|---|---|---|
| `platform` | string | 1–120 characters, nonblank after trimming |
| `genre` | string | 1–120 characters, nonblank after trimming |
| `publisher` | string | 1–200 characters, nonblank after trimming |
| `year` | integer | 1980–2100 |

Example request body:

```json
{"platform":"PS4","genre":"Action","publisher":"Ubisoft","year":2015}
```

Windows CMD:

```cmd
curl -X POST "http://127.0.0.1:8000/api/predict" -H "Content-Type: application/json" -d "{\"platform\":\"PS4\",\"genre\":\"Action\",\"publisher\":\"Ubisoft\",\"year\":2015}"
```

| Response field | Meaning |
|---|---|
| `estimated_sales_millions` | Non-negative inverse-transformed model estimate |
| `estimated_copies` | Rounded estimate × 1,000,000 |
| `input` | Validated input object |
| `warnings` | Unseen categories and years outside training/test periods |
| `limitation` | Historical-model limitations |

```json
{
  "estimated_sales_millions": 0.5979139480908024,
  "estimated_copies": 597914,
  "input": {
    "platform": "PS4",
    "genre": "Action",
    "publisher": "Ubisoft",
    "year": 2015
  },
  "warnings": [
    "Year is outside the training period; tree models do not reliably extrapolate long-term trends."
  ],
  "limitation": "Historical model trained through 2013 and tested on 2014–2015 releases. Estimates are in millions of copies, not guaranteed forecasts or revenue. New platforms, publishers and market conditions may be poorly represented."
}
```

The output above is from the tiny synthetic fixture model, not the notebook model. Actual estimates depend on the exported bundle. The API checks the model version and uses the saved preprocessor; it never retrains on this request. Years beyond 2013 produce a training-period warning; years beyond 2015 also produce an unvalidated-test-period warning.

## 8. Research assistant

### 8.1 POST /api/assistant

| Name | Type | Required | Validation |
|---|---|---|---|
| `question` | string | Yes | 4–800 characters; at least 4 after trimming |
| `filters` | object | No | Same fields and bounds as section 3.1; defaults to an empty Filters object |

Example:

```json
{
  "question": "How many game releases are in the dataset?",
  "filters": {"genre": "Action"}
}
```

```cmd
curl -X POST "http://127.0.0.1:8000/api/assistant" -H "Content-Type: application/json" -d "{\"question\":\"How many game releases are in the dataset?\",\"filters\":{\"genre\":\"Action\"}}"
```

### 8.2 Response contract

| Field | Type / structure |
|---|---|
| `answer` | string |
| `mode` | One of the five modes described below |
| `sources` | Array of objects containing `id` (integer), `title`, `url`, `snippet` (up to 800 characters) |
| `analytics` | Object for computed responses; null otherwise |

| Mode | Interpretation |
|---|---|
| `analytics` | Dataset calculation via Pandas |
| `rag` | Generated answer accepted by the citation and numerical checks |
| `evidence_only` | Relevant excerpts without an accepted generated answer |
| `no_evidence` | No available or sufficiently relevant source passages |
| `out_of_scope` | Question outside the supported game/market/model domain |

Analytics object fields: `scope` (active/inferred filters), `releases`, `global_sales`, `median_sales`, `top_genres`, `top_games`, `top_platforms`, `top_publishers`, `regions`, `yearly`, `unit`. Ranked lists have up to three entries and use the same row structures as the overview route.

**Synthetic analytics response excerpt** (rankings and source fixture omitted):

```json
{
  "answer": "The selected historical dataset scope contains 4 game/platform records and 2.70 million global copies. Median per-record sales are 0.65 million copies. The detailed calculated breakdown is shown below. Totals are observed sales grouped by release year, not annual revenue or complete lifetime sales.",
  "mode": "analytics",
  "analytics": {
    "scope": {
      "genre": "Action"
    },
    "releases": 4,
    "global_sales": 2.7,
    "median_sales": 0.6499999999999999,
    "unit": "million copies"
  }
}
```

**Out-of-scope example** — a general question unrelated to games:

```json
{
  "answer": "Ask about game sales, the historical dataset or the prediction model.",
  "mode": "out_of_scope",
  "sources": [],
  "analytics": null
}
```

**Evidence-only example** — generated with RAG deliberately disabled in the synthetic test. The source URL is a reserved illustrative address, not a real research source.

```json
{
  "answer": "A generated answer is unavailable. Review these source excerpts or try again later.",
  "mode": "evidence_only",
  "sources": [
    {
      "id": 1,
      "title": "Synthetic fixture note",
      "url": "https://example.invalid/fixture",
      "snippet": "Game sales model estimates historical copies; this is illustrative evidence only for the synthetic documentation test."
    }
  ],
  "analytics": null
}
```

For a generated RAG check, ask “Explain how the Random Forest predicts sales.” and verify `mode == "rag"` and non-empty sources. The actual text depends on retrieved documents and the configured provider, so no fabricated generated answer is included here. A successful HTTP 200 with `mode: "evidence_only"` is a valid fallback, not proof of generative RAG. See [architecture](architecture.md) and [hosted RAG setup](hosted_rag.md).

## 9. Errors and troubleshooting

| HTTP status / condition | Interpretation | Suggested check |
|---|---|---|
| 200 | Request succeeded; check assistant mode separately | Verify returned values and scope |
| 422 | Invalid parameter/body, enum, range or required field | Inspect `detail` |
| 503 | A service raised ResourceUnavailable (e.g. missing CSV/model or incompatible bundle) | Generate/check artifacts and dependency versions |
| Network / non-JSON error | Backend unreachable, proxy or incorrect API base URL | Check server, frontend base URL, CORS and network logs |

The OpenAPI document advertises standard HTTP 422 validation responses with a `detail` array of validation error objects (`loc`, `msg`, `type`, optional `input` and `ctx`). The custom year-range check returns a string detail instead, and the ResourceUnavailable handler also returns a string detail. The frontend handles both forms.

Invalid year range example:

```cmd
curl -i "http://127.0.0.1:8000/api/overview?year_from=2015&year_to=2010"
```

HTTP 422:

```json
{
  "detail": "Starting year must not exceed ending year"
}
```

The 503 response follows `{"detail":"<resource-specific message>"}`. Unexpected exceptions are not guaranteed to use the same shape.

## 10. Verification and maintenance

The supplied OpenAPI schema contains all ten paths above. A temporary copy of the uploaded backend modules was exercised with a synthetic CSV, a small locally fitted compatible test model and RAG disabled; all ten endpoints returned HTTP 200 for the sample requests. The empty-insights, evidence-only and out-of-scope cases returned HTTP 200, and the reversed year range returned HTTP 422. These checks did not run the production model, hosted deployment or external generation. Example excerpts explicitly omit fields where stated; refer to code for the complete structures.

To reproduce with the project's real artifacts, start FastAPI as described in [Windows setup](application_setup.md), open Swagger UI, and run the examples. The existing smoke-test command is:

```cmd
python scripts/check_application.py
```

Use `--rag` only when a functioning provider is configured and full generation is being tested. Do not share credentials, private artifact links or model files in documentation.

If API parameters change, update this guide and compare against a newly generated `openapi.json`. If return dictionaries change, update the response field descriptions and examples as well.

Related: [System architecture](architecture.md) · [Project README](../README.md)
