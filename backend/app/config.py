from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://aoco:aoco@localhost:5432/aoco"
    iati_api_url: str = "https://d-portal.org/q.xml"
    collection_user_agent: str = "AOCO-Collector/1.0"
    # Jetons par role, separes par des virgules. Un jeton vide desactive le role.
    admin_tokens: str = ""
    editor_tokens: str = ""
    viewer_tokens: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
