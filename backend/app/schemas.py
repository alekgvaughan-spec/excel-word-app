from datetime import datetime

from pydantic import BaseModel, Field


class EntryOut(BaseModel):
    id: int
    entry_id: int
    column_2: str
    column_3: str
    column_4: str
    column_5: str
    column_6: str
    adrese: str
    objekts: str
    category: str
    status: str
    created_at: datetime | None

    model_config = {"from_attributes": True}


class UploadResult(BaseModel):
    imported: int
    updated: int
    errors: list[str] = Field(default_factory=list)


class TemplateInfo(BaseModel):
    name: str
    path: str


class SettingsOut(BaseModel):
    templates_dir: str


class SettingsIn(BaseModel):
    templates_dir: str


class GenerateIn(BaseModel):
    entry_id: int
    template_name: str


class GenerateOut(BaseModel):
    file_name: str
    download_path: str


class DeleteConfirm(BaseModel):
    entry_id: int
    delete_confirmed: bool


class StatsOut(BaseModel):
    import_stats: dict
    export_stats: dict
    exports_per_week: list[dict]
    exported_records_count: int
