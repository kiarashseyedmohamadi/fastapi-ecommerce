from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging

#=======================

def http_400_handler(request: Request, exc: StarletteHTTPException):
        logging.error(f"خطا: درخواست کاربر نامعتبر است (خطای ۴۰۰){exc.detail}")
        return JSONResponse(status_code=400,content={"status": "fail", "message": exc.detail})
    

#--------------

def http_404_handler(request: Request, exc: StarletteHTTPException):
        logging.warning(f"خطا: مسیر پیدا نشد (خطای ۴۰۴){exc.detail}")
        return JSONResponse(status_code=404,content={"status": "fail", "message": exc.detail})
    
  
#--------------  
  
def http_401_handler(request: Request, exc: StarletteHTTPException):
        logging.warning(f"خطا: احراز هویت انجام نشده یا توکن نامعتبر (خطای ۴۰۱){exc.detail}")
        return JSONResponse(status_code=401,content={"status": "fail", "message": exc.detail})
    

#--------------

def http_403_handler(request: Request, exc: StarletteHTTPException):
        logging.warning(f"خطا: دسترسی غیرمجاز (خطای ۴۰۳){exc.detail}")
        return JSONResponse(status_code=403,content={"status": "fail", "message": exc.detail})
   

#--------------  