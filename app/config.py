from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "mysql+aiomysql://root:password@localhost:3306/haruboan"
    anthropic_api_key: str = ""
    sendgrid_api_key: str = ""
    sendgrid_from_email: str = ""
    secret_key: str = "change-me"

    class Config:
        env_file = ".env"


settings = Settings()
