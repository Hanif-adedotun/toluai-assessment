import asyncio
import json

import httpx

BASE_URL = "http://127.0.0.1:8000"


async def register_user(client: httpx.AsyncClient, email: str, password: str) -> httpx.Response:
    payload = {
        "email": email,
        "password": password,
    }
    return await client.post(f"{BASE_URL}/auth/register", json=payload)


async def login_user(client: httpx.AsyncClient, email: str, password: str) -> tuple[str, httpx.Response]:
    data = {
        "username": email,
        "password": password,
    }
    resp = await client.post(f"{BASE_URL}/auth/jwt/login", data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    token = resp.json().get("access_token")
    return token, resp


async def test_auth_flow():
    async with httpx.AsyncClient(timeout=10) as client:
        email = "user@example.com"
        password = "StrongPass123!"

        r = await register_user(client, email, password)
        assert r.status_code in (200, 201), r.text

        token, lr = await login_user(client, email, password)
        assert lr.status_code == 200, lr.text
        assert token

        # access protected route /users/me
        r2 = await client.get(f"{BASE_URL}/users/me", headers={"Authorization": f"Bearer {token}"})
        assert r2.status_code == 200, r2.text
        body = r2.json()
        assert body["email"] == email


