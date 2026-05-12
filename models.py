from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer,primary_key=True,index=True)
    user_id = Column(String(100),index=False)
    item_id = Column(String(100),index=False)
    qty = Column(Integer, index=False)
