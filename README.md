# Document Access Grant Service

A FastAPI-based backend service to manage document access grants between users with permissions and expiration control.

---

## 🚀 Tech Stack
- Python 3.11+
- FastAPI
- SQLAlchemy 2.0 (Async)
- PostgreSQL
- asyncpg
- Alembic
- Pydantic v2
- pytest + pytest-asyncio

---

## 📦 Features
- Create document access grants
- List all grants
- Get single grant details
- Revoke grants
- Check grant status (ACTIVE / EXPIRED / REVOKED)

### Business Rules
- Expiry must be at least 1 minute in the future
- Only one active grant per document + grantee
- Only creator can revoke a grant
- Cannot revoke expired or already revoked grants

---

## 🐳 Run with Docker

```bash
docker-compose up --build
```

---

## ⚙️ Setup (Local)

```bash
# Create virtual environment
python -m venv venv

# Activate environment
# Linux / Mac
source venv/bin/activate

# Windows
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## 🗄️ Database Migration

```bash
alembic upgrade head
```

---

## 🌱 Seed Data

POST /seed

Creates:
- Users: Alice, Bob, Carol
- Documents: Q1 Report, Product Roadmap, Budget 2026

---

## ▶️ Run Server

```bash
uvicorn app.main:app --reload
```

---

## 🧪 Run Tests

```bash
pytest -v
```

---

## 📌 API Endpoints

- POST /grants
- GET /grants
- GET /grants/{id}
- DELETE /grants/{id}
- GET /grants/{id}/check
- POST /seed

---

## 📂 Project Structure

app/
tests/
alembic/
docker-compose.yml
README.md
SOLUTION.md
