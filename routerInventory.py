from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from . import schemas, crud, db, steam_auth


router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"]
)


@router.get("/", response_model=list[schemas.Inventory])
async def get_items(skip:int=0, limit:int=10, db:Session=Depends(db.get_db)):
    return crud.get_inventory(db, skip, limit)


@router.get("/items", response_model=list[schemas.UserItems])
async def get_user_items_inventory(current_steam_id: str = Depends(steam_auth.get_current_steam_user), db:Session=Depends(db.get_db)):
    """
    Only accessible with a valid JWT. The steam_id is extracted automatically from the token.
    """

    print(current_steam_id)
    inventory = crud.get_items_by_user(db, current_steam_id)

    if inventory is None:
        return [] # Return empty inventory for new users

    return inventory

'''
TODO double check again all below endpoints
'''
@router.get("/user/{user_id}", response_model=list[schemas.UserItemResponse])
async def get_user_items(user_id: int, db:Session=Depends(db.get_db)):
    user_items = crud.get_items_by_user(db, user_id)
    return user_items

@router.get("/{item_id}", response_model=schemas.UserItemResponse)
def get_item(item_id: int, db: Session = Depends(db.get_db)):
    return crud.get_item_by_id(db, item_id)

@router.post("/", response_model=schemas.UserItemResponse, status_code=status.HTTP_201_CREATED)
def create_user_item(payload: schemas.UserItemCreate, db: Session = Depends(db.get_db)):
    return crud.create_user_item(db, payload)


@router.post("/update/single", response_model=schemas.UserItemResponse)
def update_user_item(payload: schemas.UserItemUpdate, db: Session = Depends(db.get_db)):
    return crud.update_user_item(db, payload)


@router.post("/delete/single", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_item(payload: schemas.UserItemDelete, db: Session = Depends(db.get_db)):
    return crud.delete_user_item(db, payload)


@router.post("/delete/allitems", status_code=status.HTTP_200_OK)
def delete_all_user_items(payload: schemas.UserItemClean, db: Session = Depends(db.get_db)):
    deleted = crud.delete_all_user_items(db, payload)
    return {"deleted": deleted}
