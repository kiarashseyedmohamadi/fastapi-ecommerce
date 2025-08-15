from fastapi import Request
import time
from datetime import datetime
import logging
from app import app  

#-----------------------------


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    start_dt = datetime.now().strftime("%H:%M:%S")
    client_ip = request.client.host

    try:
        response = await call_next(request)
    except Exception as e:
        logging.error(f"{client_ip} {request.method} {request.url.path} - ERROR: {str(e)}")
        raise

    duration = (time.perf_counter() - start_time) * 1000  # به میلی‌ثانیه
    logging.info(f"{start_dt} {client_ip} {request.method} {request.url.path} "f"Status: {response.status_code} - {duration:.2f}ms")
    
    return response

#-----------------------------