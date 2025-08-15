from datetime import datetime, timedelta
from jose import jwt
from config import SECRET_KEY, ALGORITHM

def create_token(data: dict, expires_minutes: int):
    to_encode = data.copy()
    expire = datetime.now() + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


