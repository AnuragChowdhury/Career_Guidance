from pydantic import BaseModel
from typing import List, Optional, Any
from datetime import datetime

class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

class CareerNodeBase(BaseModel):
    type: str
    title: str
    data: dict
    position_x: int = 0
    position_y: int = 0

class CareerNodeCreate(CareerNodeBase):
    pass

class CareerNode(CareerNodeBase):
    id: int
    path_id: int
    created_at: datetime
    class Config:
        from_attributes = True

class CareerPathBase(BaseModel):
    name: str
    description: Optional[str] = None
    parent_path_id: Optional[int] = None

class CareerPathCreate(CareerPathBase):
    pass

class CareerPath(CareerPathBase):
    id: int
    user_id: int
    status: str
    created_at: datetime
    nodes: List[CareerNode] = []
    class Config:
        orm_mode = True
