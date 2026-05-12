from pydantic import BaseModel, Field


class Inventory(BaseModel):
    id: int
    user_id: str
    item_id: str
    qty: int = Field(gt=0)

    class Config:
        orm_model = True

class UserItems(BaseModel):
    item_id: str
    qty: int = Field(gt=0)

class UserAuth(BaseModel):
    steam_id: str
    ticket: str

class UserItemCreate(BaseModel):
    user_id: str
    item_id: str
    qty: int = Field(gt=0)

class UserItemDelete(BaseModel):
    user_id: str
    item_id: str

class UserItemClean(BaseModel):
    user_id: str

class UserItemUpdate(BaseModel):
    user_id: str
    item_id: str
    qty: int = Field(gt=0)


class UserItemResponse(Inventory):
    id: int

    class Config:
        from_attributes = True
