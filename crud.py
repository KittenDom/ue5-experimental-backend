from sqlalchemy.orm import Session
from fastapi import HTTPException

from . import models, schemas


def get_inventory(db: Session, skip:int=0, limit:int=100):
    return db.query(models.Inventory).offset(skip).limit(limit).all()


def get_items_by_user(db: Session, user_id: str):
    return db.query(models.Inventory).filter(models.Inventory.user_id == user_id).all()


def get_item_by_id(db: Session, item_id: str) -> models.Inventory:
    item = db.query(models.Inventory).filter(models.Inventory.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
    
def get_user_item_by_id(db: Session, user_id: str, item_id: str) -> models.Inventory:
    item = db.query(models.Inventory).filter(
        models.Inventory.user_id == user_id,
        models.Inventory.item_id == item_id,
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


def create_user_item(db: Session, payload: schemas.UserItemCreate) -> models.Inventory:
    existing = db.query(models.Inventory).filter(
        models.Inventory.user_id == payload.user_id,
        models.Inventory.item_id == payload.item_id,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="User already owns this item")

    item = models.Inventory(**payload.model_dump())
    db.add(item)
    db.flush()
    db.commit()
    return db.query(models.Inventory).filter(
        models.Inventory.user_id == payload.user_id,
        models.Inventory.item_id == payload.item_id,).first()


def update_user_item(db: Session, payload: schemas.UserItemUpdate) -> models.Inventory:
    item = get_user_item_by_id(db, payload.user_id, payload.item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.qty = payload.qty
    db.commit()
    return db.query(models.Inventory).filter(
        models.Inventory.user_id == payload.user_id,
        models.Inventory.item_id == payload.item_id,).first()


def delete_user_item(db: Session, payload: schemas.UserItemCreate) -> None:
    item = get_user_item_by_id(db, payload.user_id, payload.item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()


def delete_all_user_items(db: Session, payload: schemas.UserItemClean) -> int:
    """Bulk-delete every item belonging to a user. Returns deleted count."""
    deleted = (
        db.query(models.Inventory)
        .filter(models.Inventory.user_id == payload.user_id)
        .delete(synchronize_session=False)
    )
    db.commit()
    return deleted
