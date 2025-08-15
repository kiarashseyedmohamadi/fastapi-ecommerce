# FastAPI E-Commerce Project

این پروژه یک API ساده برای مدیریت محصولات و کاربران با FastAPI است.

## ویژگی‌ها
- مدیریت محصولات (CRUD)
- آپلود تصویر محصول
- ثبت‌نام و ورود با شماره موبایل و کد فعال‌سازی
- احراز هویت و نقش‌ها (Admin/User)
- مدیریت خطاها و لاگ‌گیری حرفه‌ای
- Middleware برای ثبت لاگ درخواست‌ها
- تست‌ها با `TestClient`

## نیازمندی‌ها
- Python 3.10+
- FastAPI
- SQLAlchemy
- Pydantic
- Uvicorn
- JOSE (برای JWT)
- pytest (برای تست‌ها)

## نصب و راه‌اندازی
1. پروژه را کلون کنید:
```bash
git clone <repo-url>
cd <project-folder>
