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

With semantic Gemini retrieval, the first general question builds the index. Restarts clear it. If generation fails, inspect Railway logs for the RAG stage and status. A 403 can indicate an access restriction, 404 a model name issue, and 429 a quota limit. Missing keys, invalid citations or unsupported figures also trigger fallback. A valid citation number alone cannot establish accuracy. If necessary set GAMESCOPE_RAG_ENABLED=false and redeploy to restore evidence-only mode. Existing dashboard routes remain independent of Gemini.

## Resilient generation and optional Grok

Keep GAMESCOPE_RAG_PROVIDER=gemini and GAMESCOPE_RAG_ENABLED=true on Railway.
GEMINI_CHAT_MODEL defaults to gemini-3.1-flash-lite. Use an available text model for your project.
If embedding requests fail, the backend searches local passages by keyword and still asks Gemini for a cited answer.
To skip remote embedding calls entirely, set GAMESCOPE_RAG_RETRIEVAL=local.
The default semantic mode uses FAISS. Local keyword search has lower recall for synonyms.

To opt into a second provider, set XAI_API_KEY and XAI_CHAT_MODEL to an authorized xAI key and an available chat model ID on the backend. Set GAMESCOPE_RAG_BACKUP=grok only if you accept xAI processing and possible usage charges.
Leave the backup blank to disable. To run only Grok with local retrieval, set GAMESCOPE_RAG_PROVIDER=grok.
Restart after changes. Grok receives the question and selected excerpts when used. Both providers share the same demo limiter.
A Gemini safety block ends generation. Invalid citations and unsupported figures are rejected for both providers.

For a test, ask “Explain how the Random Forest predicts sales.” Expect mode rag with a provider and numbered references.
A numerical question uses analytics and does not verify API credentials.
In Railway logs, check stage=retrieval separately from stage=generation. Check_Gemini_configuration means a missing key or malformed model name.
A generation 429 means to check quota and wait. For 401/403 check key permissions, for 404 verify model availability.
Do not paste secrets or raw provider responses into issues. The API never needs the dataset in the chat prompt.
