from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

class UserBase(BaseModel):
    username: str
    full_name: str
    email: Optional[str] = None
    role: str = "almacenero"

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class TokenData(BaseModel):
    username: Optional[str] = None

class ProductBase(BaseModel):
    name: str
    category: Optional[str] = None
    unit_of_measure: str
    min_stock: float = 0.0

class ProductCreate(ProductBase):
    id: Optional[int] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    unit_of_measure: Optional[str] = None
    min_stock: Optional[float] = None
    status: Optional[str] = None

class ProductResponse(ProductBase):
    id: int
    current_stock: float
    avg_unit_cost: float
    total_cost: float
    status: str
    stockout_count: int
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class MovementItemCreate(BaseModel):
    product_id: int
    quantity: float
    total_cost: Optional[float] = None
    unit_cost: Optional[float] = None
    notes: Optional[str] = None

class MovementItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: Optional[str] = None
    unit_of_measure: Optional[str] = None
    quantity: float
    unit_cost: float
    total_cost: float
    notes: Optional[str] = None
    class Config:
        from_attributes = True

class MovementCreate(BaseModel):
    movement_type: str
    cost_center: Optional[str] = None
    notes: Optional[str] = None
    items: List[MovementItemCreate]

class MovementVoid(BaseModel):
    cancel_reason: str

class MovementResponse(BaseModel):
    id: int
    movement_number: Optional[int] = None
    movement_type: str
    cost_center: Optional[str] = None
    registered_by: Optional[str] = None
    status: str
    cancel_reason: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    items: List[MovementItemResponse] = []
    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    total_products: int
    active_products: int
    products_with_stock: int
    total_inventory_value_usd: float
    low_stock_alerts: int
    stockouts_count: int
    monthly_entries_qty: float
    monthly_exits_qty: float
    monthly_entries_val: float
    monthly_exits_val: float
