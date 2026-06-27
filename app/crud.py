from datetime import datetime
from sqlalchemy import delete
from sqlalchemy.orm import selectinload

from app.models import Asset, AssetStatus


def get_asset(session, asset_id: str) -> Asset | None:
    return session.query(Asset).options(selectinload(Asset.parents), selectinload(Asset.children)).filter(Asset.id == asset_id).first()


def list_assets(
    session,
    asset_type: str | None = None,
    status: str | None = None,
    tag: str | None = None,
    value_contains: str | None = None,
    limit: int = 25,
    offset: int = 0,
) -> tuple[list[Asset], int]:
    query = session.query(Asset)
    if asset_type:
        query = query.filter(Asset.type == asset_type)
    if status:
        query = query.filter(Asset.status == status)
    if tag:
        query = query.filter(Asset.tags.contains([tag]))
    if value_contains:
        query = query.filter(Asset.value.ilike(f"%{value_contains}%"))

    total = query.count()
    query = query.offset(offset).limit(limit)
    assets = query.options(selectinload(Asset.parents), selectinload(Asset.children)).all()
    return assets, total


def create_asset(session, asset: Asset) -> Asset:
    session.add(asset)
    return asset


def update_asset(session, asset: Asset, data: dict) -> Asset:
    for key, value in data.items():
        if value is not None and hasattr(asset, key):
            setattr(asset, key, value)
    return asset


def delete_asset(session, asset: Asset) -> None:
    session.delete(asset)


def upsert_assets(session, assets: list[dict]) -> tuple[int, int, int, list[str]]:
    created = 0
    updated = 0
    skipped = 0
    errors: list[str] = []

    for item in assets:
        try:
            asset_id = item["id"]
            asset = get_asset(session, asset_id)
            now = datetime.utcnow()
            if asset is None:
                asset = Asset(
                    id=asset_id,
                    type=item["type"],
                    value=item["value"],
                    status=item.get("status", AssetStatus.active),
                    source=item.get("source", "import"),
                    tags=item.get("tags", []),
                    metadata_=item.get("metadata", {}),
                    description=item.get("description"),
                    first_seen=item.get("first_seen", now),
                    last_seen=item.get("last_seen", now),
                )
                session.add(asset)
                created += 1
            else:
                changed = False
                if asset.status == AssetStatus.stale:
                    asset.status = AssetStatus.active
                    changed = True
                asset.last_seen = now
                for key in ["type", "value", "status", "source", "tags", "metadata", "description"]:
                    if key in item and item[key] is not None:
                        if key == "metadata":
                            setattr(asset, "metadata_", item[key])
                        else:
                            setattr(asset, key, item[key])
                        changed = True
                if changed:
                    updated += 1
                else:
                    skipped += 1

            if relationships := item.get("relationships"):
                for parent_id in relationships:
                    parent = get_asset(session, parent_id)
                    if parent and parent not in asset.parents:
                        asset.parents.append(parent)
        except Exception as exc:
            errors.append(f"{item.get('id', '<missing>')}: {exc}")

    session.commit()
    return created, updated, skipped, errors


def attach_relationship(session, source_id: str, target_id: str, relationship_type: str) -> None:
    source = get_asset(session, source_id)
    target = get_asset(session, target_id)
    if source is None or target is None:
        raise ValueError("Asset not found")
    if target not in source.children:
        source.children.append(target)
