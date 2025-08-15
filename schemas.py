from pydantic import BaseModel, Field
from typing import Optional
#===============================================

class ProductCreate(BaseModel):
    name: str = Field(...,max_length=50)
    price: float = Field(...,gt=0)
    is_stock: bool = Field(...)
    
#===============================================

class ProductPatch(BaseModel):
    name: Optional[str] = Field(None, max_length=50)
    price: Optional[float] = Field(None, gt=0)
    is_stock: Optional[bool] = None

#===============================================

class Register(BaseModel):
    mobile_number: str = Field(..., max_length=11, pattern=r'^09\d{9}$',description="شماره موبایل باید 11 رقم و با 09 شروع شود")
   

class Login(BaseModel):
    mobile_number: str = Field(..., max_length=11, pattern=r'^09\d{9}$',description="شماره موبایل باید 11 رقم و با 09 شروع شود")
    

class VerifyCode(BaseModel):
    active_code: str = Field(..., min_length=5, max_length=5,description="کد فعال‌سازی باید 5 رقم باشد")
    
#===============================================