# GameScope hosted assistant

This optional backend uses Gemini Embedding 2 for the search index and queries, and Gemini 3.1 Flash-Lite for generation. LangChain splits the Markdown notes. FAISS searches the in-memory index. Pandas handles supported historical totals. Ollama remains the default provider.

## Setup

1. Deploy this code to both services before enabling remote generation. The UI displays a privacy notice. On Railway, leave the current Dockerfile, CSV, model and CORS settings in place.
2. Use a dedicated free-tier project at https://aistudio.google.com/apikey. Check eligibility and quotas. Keep billing disabled for this demo. Never paste a key into source code, a screenshot, a chat, or a Vite variable.
3. In Railway backend Variables, add GEMINI_API_KEY with the private key. Set GAMESCOPE_RAG_PROVIDER to gemini and change GAMESCOPE_RAG_ENABLED to true. Deploy the staged changes. Only the backend reads the key.
4. Check /api/health for rag_provider set to gemini. This reports configuration only. Ask “What factors influence game sales?” and check for “Generated with retrieved evidence” and numbered sources. Review the supporting text. In PowerShell, run the following from the project directory.

~~~powershell
python scripts/check_application.py --url https://gamescope-production-ef3b9087.up.railway.app --rag
~~~

## Data and cost

The hosted provider receives document text for indexing, general questions, and selected excerpts. Avoid sensitive information. Google may use free-tier content for product improvement. The provider does not need the model file, dataset, or download links. Keep the API key in Railway. The server accepts up to five hosted questions per minute per process across the demo. This does not guarantee a daily cost cap or protect a paid account. Use a free project and monitor usage.

## Diagnosis

The first general question builds the index. Restarts clear it. If generation fails, inspect Railway logs for the RAG fallback line. A 403 can indicate an access restriction, 404 a model name issue, and 429 a quota limit. Missing keys, invalid citations or unsupported figures also trigger fallback. A valid citation number alone cannot establish accuracy. If necessary set GAMESCOPE_RAG_ENABLED=false and redeploy to restore evidence-only mode. Existing dashboard routes remain independent of Gemini.
