from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "AI-First CRM Backend"


settings = Settings()
