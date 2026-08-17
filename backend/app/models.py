from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="almacenero")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class CostCenter(Base):
    __tablename__ = "cost_centers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), index=True, nullable=False)
    category = Column(String(100), index=True, nullable=True)
    unit_of_measure = Column(String(50), nullable=False)
    min_stock = Column(Float, default=0.0)
    current_stock = Column(Float, default=0.0)
    avg_unit_cost = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    status = Column(String(20), default="activo")
    stockout_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    movement_items = relationship("MovementItem", back_populates="product")

class Movement(Base):
    __tablename__ = "movements"
    id = Column(Integer, primary_key=True, index=True)
    movement_number = Column(Integer, index=True, nullable=True)
    movement_type = Column(String(20), nullable=False)
    cost_center = Column(String(100), nullable=True)
    registered_by = Column(String(100), nullable=True)
    status = Column(String(20), default="activo")
    cancel_reason = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    items = relationship("MovementItem", back_populates="movement", cascade="all, delete-orphan")

class MovementItem(Base):
    __tablename__ = "movement_items"
    id = Column(Integer, primary_key=True, index=True)
    movement_id = Column(Integer, ForeignKey("movements.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_cost = Column(Float, nullable=False)
    total_cost = Column(Float, nullable=False)
    notes = Column(String(255), nullable=True)
    movement = relationship("Movement", back_populates="items")
    product = relationship("Product", back_populates="movement_items")
