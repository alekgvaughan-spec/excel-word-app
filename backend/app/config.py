from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    data_dir: Path = Path(__file__).resolve().parent.parent / "data"
    templates_subdir: str = "templates"
    generated_subdir: str = "generated"

    @property
    def sqlite_path(self) -> Path:
        return self.data_dir / "app.db"

    @property
    def templates_dir(self) -> Path:
        return self.data_dir / self.templates_subdir

    @property
    def generated_dir(self) -> Path:
        return self.data_dir / self.generated_subdir

    @property
    def database_url(self) -> str:
        p = (self.data_dir / "app.db").resolve()
        return f"sqlite:///{p.as_posix()}"


settings = Settings()
