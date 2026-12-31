from pathlib import Path
from dataclasses import dataclass
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / '.env')


@dataclass(frozen=True)
class Settings:
    data_path: Path = ROOT / 'data/processed/cleaned_video_games.csv'
    model_path: Path = ROOT / 'backend/ml/game_sales_model.joblib'
    knowledge_dir: Path = ROOT / 'knowledge_base'
    docs_dir: Path = ROOT / 'docs'
    ollama_url: str = 'http://localhost:11434'
    chat_model: str = 'llama3.2:1b'
    embedding_model: str = 'nomic-embed-text'
    rag_enabled: bool = True
    rag_provider: str = 'ollama'
    cors_origins: tuple = ('http://localhost:5173', 'http://127.0.0.1:5173')

    @classmethod
    def from_env(cls):
        def path_hint(key, default):
            path = Path(os.getenv(key, str(default)))
            return path if path.is_absolute() else ROOT / path
        return cls(
            data_path=path_hint('GAMESCOPE_DATA_PATH', cls.data_path),
            model_path=path_hint('GAMESCOPE_MODEL_PATH', cls.model_path),
            knowledge_dir=path_hint('GAMESCOPE_KNOWLEDGE_DIR', cls.knowledge_dir),
            docs_dir=path_hint('GAMESCOPE_DOCS_DIR', cls.docs_dir),
            ollama_url=os.getenv('OLLAMA_BASE_URL', cls.ollama_url),
            chat_model=os.getenv('OLLAMA_CHAT_MODEL', cls.chat_model),
            embedding_model=os.getenv('OLLAMA_EMBED_MODEL', cls.embedding_model),
            rag_provider=os.getenv('GAMESCOPE_RAG_PROVIDER', 'ollama').strip().lower(),
            rag_enabled=os.getenv('GAMESCOPE_RAG_ENABLED', 'true').lower() in ('1','true','yes'),
            cors_origins=tuple(x.strip() for x in os.getenv('GAMESCOPE_CORS_ORIGINS', ','.join(cls.cors_origins)).split(',') if x.strip()),
        )
