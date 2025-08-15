from sqlalchemy import Column, Integer, String, Float, Boolean
from database import Base
from sqlalchemy import DateTime
from datetime import datetime

#----------------------------------------------------------------------

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255))
    price = Column(Float)
    is_stock = Column(Boolean)
    image = Column(String(255),nullable = True)
#----------------------------------------------------------------------

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=True )
    family = Column(String(50), nullable=True )
    gender = Column(Boolean, nullable=True )
    mobile_number = Column(String(11), nullable=False,unique=True ,index=True)
    address = Column(String(255), nullable=True )
    register_date = Column(DateTime,default=datetime.now)
    is_active = Column(Boolean,default=False)
    active_code = Column(String(5),nullable=True)
    slug = Column(String(100))
    attempt_count = Column(Integer, default=0)
    code_expire = Column(DateTime, nullable=True)
    role = Column(String(20), default="user")
    
#----------------------------------------------------------------------