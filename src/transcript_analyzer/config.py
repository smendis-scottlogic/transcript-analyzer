
from .exceptions import ConfigError

class Config:
    
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        from dotenv import load_dotenv
        load_dotenv()
        
        import os
        self._env = os.environ

        self.gemini_api_key = self._load_api_key()
        self.gemini_model=self._load_config_value("GEMINI_MODEL", "gemini-2.5-flash")
        self.transcripts_dir=self._load_config_value("TRANSCRIPTS_DIR", "./data/transcripts")
        self.videos_json=self._load_config_value("VIDEOS_JSON", "./data/videos.json")
        self.snippet_line_count=int(self._load_config_value("SNIPPET_LINE_COUNT", "4"))
        self.max_snippets_count=int(self._load_config_value("MAX_SNIPPETS_COUNT", "30"))

        self._initialized = True


    def _load_api_key(self) -> str:
        api_key = self._load_config_value("GEMINI_API_KEY", None)
        if not api_key:
            raise ConfigError(
                "GEMINI_API_KEY is not set. "
                "Add it to your .env file or export it in your shell."
            )
        return api_key
    
    def _load_config_value(self, name:str, default:str) -> str:
        return self._env.get(name, default)
