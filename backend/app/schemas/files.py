from pydantic import BaseModel, Field, field_validator


class FolderNameRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        clean_name = value.strip()
        if not clean_name:
            raise ValueError("Folder names cannot be blank.")
        return clean_name


class DocumentFolderRequest(BaseModel):
    folder_id: str | None = None
