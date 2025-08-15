from fastapi import FastAPI, Depends,HTTPException,status,UploadFile,File
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Product,User
from schemas import ProductCreate,Register,VerifyCode,ProductPatch
import random
from datetime import datetime, timedelta
from auth import create_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import config
from jose import jwt,ExpiredSignatureError,JWTError
from dependencies import get_db
from dependencies import admin_required
from error_handlers import http_400_handler, http_401_handler, http_403_handler, http_404_handler
import os
import uuid
import logging

#==================================
app = FastAPI()
#==================================
app.add_exception_handler(400, http_400_handler)
app.add_exception_handler(401, http_401_handler)
app.add_exception_handler(403, http_403_handler)
app.add_exception_handler(404, http_404_handler)
#==================================
security = HTTPBearer()
#==================================

#تنظیمات log
logging.basicConfig(
    filename="app.log",        # اسم فایل لاگ
    level=logging.INFO,         # حداقل سطح لاگ
    format='%(asctime)s - %(levelname)s - %(message)s',  # فرمت پیام
    datefmt="%Y-%m-%d %H:%M:%S" # فرمت تاریخ و ساعت
)


logging.info("برنامه شروع شد")
logging.warning("هشدار: ورودی نامعتبر")
logging.error("خطا: درخواست کاربر نامعتبر است (خطای ۴۰۰)")
logging.warning("خطا: مسیر پیدا نشد (خطای ۴۰۴)")

#==================================

#event handler

@app.on_event("startup")
async def startup_event():
    logging.info("برنامه شروع شد")

@app.on_event("shutdown")
async def shutdown_event():
    logging.info("برنامه داره بسته می‌شه")

#==================================

UPLOAD_DIR = 'upload_file'
ALLOWED_EXTENSIONS = ["jpg", "jpeg", "png"]
MAX_FILE_SIZE = 5 * 1024 * 1024  # ۵ مگابایت

@app.post(
    "/v1/create_products/", 
    dependencies=[Depends(admin_required)],
    description="یک محصول جدید ایجاد می‌کند و می‌تواند عکس محصول را هم دریافت کند",
    tags=["Products"]
)

def create_product(product: ProductCreate,file: UploadFile = File(None),db: Session = Depends(get_db)):

    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    # اگر فایل عکس ارسال شده
    if file:
        # کنترل پسوند
        ext = file.filename.split('.')[-1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="فرمت فایل مجاز نیست")

        # کنترل حجم فایل
        file_size = len(file.file.read())
        file.file.seek(0)
        if file_size > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="حجم فایل بیش از حد مجاز است")

        # ساخت اسم فایل یکتا
        unique_name = f"{uuid.uuid4()}.{ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_name)

        # ایجاد پوشه اگر وجود نداشته باشه
        if not os.path.exists(UPLOAD_DIR):
            os.makedirs(UPLOAD_DIR)

        # ذخیره فایل روی سرور
        with open(file_path, "wb") as f:
            f.write(file.file.read())

        # ذخیره اسم فایل در دیتابیس
        db_product.image = unique_name
        db.commit()
        db.refresh(db_product)

    return {"message": "محصول ساخته شد ", "product": db_product}


#---------------------

@app.get(
    "/v1/products/", 
    description="لیست محصولات را با قابلیت صفحه‌بندی بازمی‌گرداند",
    tags=["Products"])

def get_products(page : int = 1,limit:int = 10,db: Session = Depends(get_db)):     
    if page < 1 or limit < 1 :
        raise HTTPException(status_code=400, detail="مقادیر صفحه و محدودیت باید مثبت باشند")
    skip = (page-1) * limit           #skip = (page-1)*limit     فرمول
    products = db.query(Product).offset(skip).limit(limit).all()
    total = db.query(Product).count() 
    return {'total':total,'products':products,"page": page, "limit": limit}

#---------------------

@app.put(
    "/v1/products/{id}",
    dependencies=[Depends(admin_required)],
    description="یک محصول مشخص را به صورت کامل به‌روزرسانی می‌کند",
    tags=["Products"])

def put_products(id:int,product: ProductCreate,db: Session = Depends(get_db)):
    db_product = db.query(Product).filter(Product.id == id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
     
    db_product.name = product.name
    db_product.price = product.price
    db_product.is_stock = product.is_stock
    db.commit()
    db.refresh(db_product)
    return db_product

#---------------------

@app.patch(
    "/v1/products/{id}",
    dependencies=[Depends(admin_required)],   
    description="یک محصول مشخص را به صورت جزئی به‌روزرسانی می‌کند",
    tags=["Products"])

def patch_product(id:int,product:ProductPatch,db: Session = Depends(get_db)):
    db_product = db.query(Product).filter(Product.id == id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    
    if product.name is not None:
        db_product.name = product.name
    if product.price is not None:
        db_product.price = product.price
    if product.is_stock is not None:
        db_product.is_stock = product.is_stock
   
    db.commit()
    db.refresh(db_product)
    return{ 'message': f'محصول با شماره {id} به روز رسانی شد','product':db_product}

#---------------------

@app.delete(
    "/v1/product/{id}",
    dependencies=[Depends(admin_required)],    
    description="یک محصول مشخص را حذف می‌کند",
    tags=["Products"])

def delete_products(id:int,db: Session = Depends(get_db)):
    db_product = db.query(Product).filter(Product.id == id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
     
    db.delete(db_product)
    db.commit()
    return {"message": f"محصول با شماره {id} حذف شد."}


#========================================================================================================

def create_random_code():
    return str(random.randint(10000,99999))

#------------------------------
@app.post(
    '/v1/register-login/',    
    description="ثبت شماره موبایل و دریافت کد فعال‌سازی برای ورود یا ثبت‌نام",
    tags=["Authentication"])

def register(data:Register, db: Session = Depends(get_db)):
    user=db.query(User).filter(User.mobile_number==data.mobile_number).first()
    code =create_random_code()
    expire_time = datetime.now() + timedelta(minutes=5)
    
    if user:
        user.active_code=code
        user.code_expire = expire_time
        
    else:
        user=User(mobile_number=data.mobile_number,active_code=code,code_expire=expire_time,is_active=False)
        db.add(user)
        
    db.commit()
    temp_token=create_token({'mobile_number':data.mobile_number,"type": "verify"} , expires_minutes=5)
    
    return {"message": "کد فعال‌سازی ارسال شد", "active_code": code, "temp_token": temp_token}

#========================================================================================================

@app.post(
    "/v1/verify-code/",   
    description="کد فعال‌سازی ارسال شده را تایید می‌کند و توکن دسترسی می‌دهد",
    tags=["Authentication"])

def verify_code(data: VerifyCode, token: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):

    try:
        payload = jwt.decode(token.credentials, config.SECRET_KEY, algorithms=[config.ALGORITHM])
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="توکن منقضی شده است")
    except JWTError:
        raise HTTPException(status_code=401, detail="توکن معتبر نیست")

    mobile_number = payload.get("mobile_number")
    if not mobile_number:
        raise HTTPException(status_code=400, detail="توکن معتبر نیست")

    user = db.query(User).filter(User.mobile_number == mobile_number).first()
   

    if not user:
        raise HTTPException(status_code=400, detail="کاربری با این شماره وجود ندارد")

    if user.active_code == data.active_code:
        if user.is_active == False:
            user.is_active = True
            user.attempt_count = 0 
            db.commit()
            access_token = create_token(data={"sub": user.mobile_number,'role':user.role}, expires_minutes=10080)
            return { "message": "ثبت‌نام و ورود موفق بود","active_code": data.active_code,"access_token": access_token, "token_type": "bearer"}           
        else:
            access_token = create_token(data={"sub": user.mobile_number,'role':user.role}, expires_minutes=10080)
            return {"access_token": access_token,"token_type": "bearer", "active_code": data.active_code,}
    else:
        user.attempt_count += 1
        db.commit()
        if user.attempt_count >= 5:
            raise HTTPException(status_code=403, detail="تعداد تلاش‌های شما بیش از حد مجاز است. لطفا بعدا دوباره تلاش کنید.")
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="کدی که وارد کردید معتبر نیست")

#========================================================================================================
