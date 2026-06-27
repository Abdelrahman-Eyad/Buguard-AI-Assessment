from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, Json, root_validator, validator


class AssetStatus(str, Enum):
    active = "active"
    stale = "stale"
    archived = "archived"


class AssetType(str, Enum):
    domain = "domain"
    subdomain = "subdomain"
    ip_address = "ip_address"
    service = "service"
    certificate = "certificate"
    technology = "technology"


class AssetBase(BaseModel):
    id: str = Field(..., max_length=64)
    type: AssetType
    value: str = Field(..., max_length=512)
    status: AssetStatus = AssetStatus.active
    source: str = Field(..., max_length=128)
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    description: str | None = None

    @validator("tags", pre=True)
    def ensure_tags_list(cls, value):
        return value or []


class AssetCreate(AssetBase):
    first_seen: datetime | None = None
    last_seen: datetime | None = None
    relationships: list[str] = Field(default_factory=list)


class AssetUpdate(BaseModel):
    type: AssetType | None = None
    value: str | None = None
    status: AssetStatus | None = None
    source: str | None = None
    tags: list[str] | None = None
    metadata: dict[str, Any] | None = None
    description: str | None = None
    last_seen: datetime | None = None


class AssetView(AssetBase):
    first_seen: datetime
    last_seen: datetime
    relationships: list[str] = Field(default_factory=list)

    class Config:
        orm_mode = True


class AssetImportResponse(BaseModel):
    created: int
    updated: int
    skipped: int
    errors: list[str] = Field(default_factory=list)


class AssetListResponse(BaseModel):
    items: list[AssetView]
    total: int
    page: int
    per_page: int


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str
    matched_asset_ids: list[str]


class ReportRequest(BaseModel):
    question: str
    limit: int = Field(default=25, ge=1, le=100)


class ReportResponse(BaseModel):
    report: str
    items: list[AssetView]
