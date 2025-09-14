# Backend - Meeting Room Booking System

Simple FastAPI backend using fastapi-users with SQLite. Includes auth routes, users routes, and scaffolding for rooms/bookings.

## Stack
- FastAPI
- fastapi-users (JWT)
- SQLAlchemy 2.x + SQLite (async aiosqlite)
- Uvicorn
- Pytest + httpx (integration tests)
- Docker

## Run locally (without Docker)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
App runs at http://127.0.0.1:8000

Key endpoints:
- POST `/auth/register` { email, password }
- POST `/auth/jwt/login` (form) -> returns access_token
- GET `/users/me` (requires Bearer token)

## Run with Docker
From repo root:
```bash
docker compose up --build
```
Backend at http://127.0.0.1:8000

## Tests
Start the backend locally (uvicorn or docker compose), then run tests from another shell:
```bash
pytest -q
```

## Notes
- Database file `app.db` is created in the backend container/workdir.
- JWT secret is a simple default. Override via env `SECRET` for production.
- Booking and room models exist; booking rules will be implemented later.


