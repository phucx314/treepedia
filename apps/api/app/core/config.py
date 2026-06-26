from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/treepedia"

    # AI Provider
    AI_PROVIDER: str = "mock"  # mock | openai | anthropic | gemini

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL_STRONG: str = "gpt-4o"
    OPENAI_MODEL_FAST: str = "gpt-4o-mini"

    # Anthropic
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL_STRONG: str = "claude-opus-4-5"
    ANTHROPIC_MODEL_FAST: str = "claude-haiku-4-5"

    # Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL_STRONG: str = "gemini-1.5-pro"
    GEMINI_MODEL_FAST: str = "gemini-1.5-flash"

    # Token limits
    MAX_INPUT_TOKENS: int = 4000
    MAX_OUTPUT_TOKENS: int = 1500

    # Branch limits
    MAX_BRANCHES_PER_SESSION: int = 20

    # Context excerpt size (approximate chars per token ~4)
    PARENT_EXCERPT_TOKENS: int = 500


settings = Settings()
