from database import SessionLocal
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends
from models import User
import config
from jose import jwt,JWTError
#=================================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#=================================

security = HTTPBearer()
def get_current_user(token: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> User:
    try:
        payload = jwt.decode(token.credentials, config.SECRET_KEY, algorithms=[config.ALGORITHM])
        mobile_number = payload.get("sub")
        if mobile_number is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="توکن معتبر نیست")

        user = db.query(User).filter(User.mobile_number == mobile_number).first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="کاربر پیدا نشد")
        return user
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="توکن معتبر نیست")

#=================================     

def admin_required(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="شما اجازه دسترسی به این بخش را ندارید")
    return current_user

#=================================  
    
    
     
