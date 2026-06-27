from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from app import crud, schemas
from app.ai import answer_question, create_report
from app.config import settings
from app.db import get_session
from app.init_db import create_tables
from app.models import Asset


app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/assets/import", response_model=schemas.AssetImportResponse)
def import_assets(items: list[schemas.AssetCreate], session=Depends(get_session)):
    created, updated, skipped, errors = crud.upsert_assets(session, [item.model_dump() for item in items])
    return schemas.AssetImportResponse(created=created, updated=updated, skipped=skipped, errors=errors)


@app.get("/assets", response_model=schemas.AssetListResponse)
def read_assets(
    asset_type: str | None = Query(None, alias="type"),
    status: str | None = None,
    tag: str | None = None,
    value_contains: str | None = None,
    page: int = 1,
    per_page: int = 25,
    session=Depends(get_session),
):
    offset = (page - 1) * per_page
    assets, total = crud.list_assets(
        session,
        asset_type=asset_type,
        status=status,
        tag=tag,
        value_contains=value_contains,
        limit=per_page,
        offset=offset,
    )
    asset_views = [schemas.AssetView.from_orm(asset) for asset in assets]
    for view, asset in zip(asset_views, assets):
        view.relationships = [rel.id for rel in asset.parents + asset.children]
    return schemas.AssetListResponse(items=asset_views, total=total, page=page, per_page=per_page)


@app.get("/assets/{asset_id}", response_model=schemas.AssetView)
def read_asset(asset_id: str, session=Depends(get_session)):
    asset = crud.get_asset(session, asset_id)
    if asset is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
    view = schemas.AssetView.from_orm(asset)
    view.relationships = [rel.id for rel in asset.parents + asset.children]
    return view




@app.post("/analysis/query", response_model=schemas.QueryResponse)
def analysis_query(request: schemas.QueryRequest, session=Depends(get_session)):
    assets = session.query(Asset).limit(50).all()
    answer, matched_ids = answer_question(request.question, assets)
    return schemas.QueryResponse(answer=answer, matched_asset_ids=matched_ids)


@app.post("/analysis/report", response_model=schemas.ReportResponse)
def analysis_report(request: schemas.ReportRequest, session=Depends(get_session)):
    assets = session.query(Asset).limit(request.limit).all()
    report = create_report(request.question, assets)
    return schemas.ReportResponse(report=report, items=[schemas.AssetView.from_orm(asset) for asset in assets])


create_tables()
