from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Video(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int
    filename: str
    path: str
    status: str = 'uploaded'
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

class CustomLabel(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int
    filename: str
    box_index: int
    custom_text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
