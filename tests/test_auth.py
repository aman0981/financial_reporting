# tests/test_auth.py
from fastapi.testclient import TestClient

def test_register_and_login_flow(client: TestClient):
    # 1. Register
    resp = client.post(
        "/auth/register",
        data={
            "email": "testuser@example.com",
            "full_name": "Test User",
            "password": "StrongPass123",
        },
        allow_redirects=False,
    )
    assert resp.status_code in (302, 303)

    # 2. Follow redirect to login page
    login_page = client.get("/auth/login")
    assert login_page.status_code == 200
    assert "Login" in login_page.text

    # 3. Login
    resp_login = client.post(
        "/auth/login",
        data={"email": "testuser@example.com", "password": "StrongPass123"},
        allow_redirects=False,
    )
    assert resp_login.status_code in (302, 303)

    # 4. Client now has session cookie; open dashboard
    resp_dash = client.get("/dashboard")
    assert resp_dash.status_code == 200
    assert "Welcome back" in resp_dash.text
