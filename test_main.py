from fastapi.testclient import TestClient
from app import app ,create_random_code  
from auth import create_token
from models import Product,User
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal
#====================

admin_token = create_token(data={"sub": "09300452764", "role": "admin"}, expires_minutes=60)

#====================

headers = {"Authorization": f"Bearer {admin_token}"}

#====================
client = TestClient(app)

def test_create_product():
    response = client.post("/products/", json={"name": "کالا1", "price": 1000, "is_stock": True},headers=headers)
    assert response.status_code == 200
    data = response.json()  # تبدیل پاسخ سرور به دیکشنری
    assert data["product"]["name"] == "کالا1"
    assert data["product"]["price"] == 1000
    assert data["product"]["is_stock"] is True
    
#====================

def test_get_products():
    response = client.get("/products/", headers=headers)
    assert response.status_code == 200
    
    data = response.json()
    
    # چک می‌کنیم داده‌ها دیکشنری هست
    assert isinstance(data, dict)
    
    # چک می‌کنیم کلیدهای اصلی وجود دارن
    assert "total" in data
    assert "page" in data
    assert "limit" in data
    assert "products" in data
    
    # products باید لیست باشه
    assert isinstance(data["products"], list)
    
    # page و limit باید اعداد مثبت باشند
    assert data["page"] >= 1
    assert data["limit"] >= 1


#====================
    
def test_put_product():
   response = client.post("/products/", json={"name": "cheetoz", "price": 35000, "is_stock": False},headers=headers)
   assert response.status_code == 200
   data = response.json() 
   product_id = data['product']['id']
   response_put = client.put(f"/products/{product_id}", json={"name": "cheetoz-updated", "price": 40000, "is_stock": True}, headers=headers)
   assert response_put.status_code == 200
   data = response_put.json()
   assert data["name"] == "cheetoz-updated"
   assert data["price"] == 40000
   assert data["is_stock"] is True
   
#====================

def test_patch_product():
   response = client.post("/products/", json={"name": "pofak", "price": 50000, "is_stock": True},headers=headers)
   assert response.status_code == 200
   data = response.json() 
   product_id = data['product']['id']
   response_patch = client.patch(f"/products/{product_id}", json={"name": "cheetoz", "price": 70000, "is_stock": True}, headers=headers)
   assert response_patch.status_code == 200
   data = response_patch.json()
   assert data["product"]["name"] == "cheetoz"
   assert data["product"]["price"] == 70000
   assert data["product"]["is_stock"] is True
   
#====================

def test_delete_product():
   response = client.post("/products/", json={"name": "mast", "price": 150000, "is_stock": True},headers=headers)
   assert response.status_code == 200
   data = response.json() 
   product_id =data['product']['id']
   
   response2 = client.delete(f"/product/{product_id}", headers=headers)
   assert response2.status_code == 200
   
#====================

def test_register_login_verify():
   response=client.post('/register-login/',json={'mobile_number':'09121004040'})
   assert response.status_code == 200
   temp_token = create_token({'mobile_number': '09121004040', "type": "verify"}, expires_minutes=5)
   data = response.json()
   active_code = data['active_code']
  
   headers = {"Authorization": f"Bearer {temp_token}"}
   verify_response = client.post('/verify-code/', json={'active_code': active_code}, headers=headers)
   assert verify_response.status_code == 200
   verify_data = verify_response.json()
   assert verify_data['active_code'] == active_code

   
   
  
