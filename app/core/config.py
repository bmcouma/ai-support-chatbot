from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM Provider
    OPENROUTER_API_KEY: str = ""
    LLM_MODEL: str = "openai/gpt-3.5-turbo"  # Swap to anthropic/claude-haiku-4-5 or any OpenRouter-supported model
    LLM_BASE_URL: str = "https://openrouter.ai/api/v1/chat/completions"

    # Session config
    MAX_HISTORY: int = 10
    ESCALATION_ATTEMPT_THRESHOLD: int = 2
    FRUSTRATION_SIGNAL_THRESHOLD: int = 1

    # Domain config — swap this to change the bot's support domain
    SUPPORT_DOMAIN: str = "ecommerce"
    COMPANY_NAME: str = "ShopEase"  # Used in system prompt and responses

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
