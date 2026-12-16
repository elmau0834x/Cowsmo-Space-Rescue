from fastapi import APIRouter, HTTPException
from app.database.mongodb import db
from app.database.mysql import engine
from sqlalchemy import text

router = APIRouter(tags=["Contenido público"])


@router.get("/wiki/articles")
def list_public_articles():
    items = [{"id": item.pop("_id"), **item} for item in db.wiki_articles.find({"status": "published"}).sort("updated_at", -1)]
    return {"items": items, "total": len(items)}


@router.get("/wiki/articles/{slug}")
def get_public_article(slug: str):
    item = db.wiki_articles.find_one({"slug": slug, "status": "published"})
    if not item:
        raise HTTPException(404, "Artículo no encontrado")
    item["id"] = item.pop("_id")
    return item


@router.get("/catalog/worlds")
def list_worlds():
    with engine.connect() as connection:
        rows = connection.execute(text(
            "SELECT id, name, description, order_index, status FROM worlds WHERE status='active' ORDER BY order_index"
        )).mappings().all()
    return {"items": [dict(row) for row in rows]}


@router.get("/catalog/levels")
def list_levels(world_id: str | None = None):
    query = "SELECT id, world_id, name, description, order_index, status FROM levels WHERE status='active'"
    params = {}
    if world_id:
        query += " AND world_id=:world_id"
        params["world_id"] = world_id
    query += " ORDER BY world_id, order_index"
    with engine.connect() as connection:
        rows = connection.execute(text(query), params).mappings().all()
    return {"items": [dict(row) for row in rows]}


@router.get("/catalog/planets")
def list_planets():
    with engine.connect() as connection:
        rows = connection.execute(text(
            "SELECT id, name, description, environmental_state, image_url, status FROM planets WHERE status='active' ORDER BY name"
        )).mappings().all()
    return {"items": [dict(row) for row in rows]}


@router.get("/catalog/characters")
def list_characters():
    with engine.connect() as connection:
        rows = connection.execute(text(
            "SELECT id, name, description, character_type, image_url, status FROM characters WHERE status='active' ORDER BY name"
        )).mappings().all()
    return {"items": [dict(row) for row in rows]}
