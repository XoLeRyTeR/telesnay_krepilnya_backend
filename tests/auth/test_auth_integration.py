import pytest

from tests.infrastructure.test_auth_helper import TestAuthHelper
from tests.infrastructure.test_data_seeder import TestDataSeeder


@pytest.mark.asyncio
async def test_register_valid_data_succeeds(api_client):
    payload = {
        "first_name": "Test",
        "last_name": "User",
        "login": "new-client@test.local",
        "password": "Client123!",
        "phone": "+380991111111",
    }

    response = await api_client.post("/auth/register", json=payload)

    assert response.status_code == 200
    assert response.json() == {"ok": True}


@pytest.mark.asyncio
async def test_login_wrong_password_returns_401(api_client, db_session):
    await TestDataSeeder.seed_user(
        db_session,
        login="client-auth@test.local",
        password="Client123!",
        first_name="Client",
        last_name="Auth",
        role="client",
        phone="+380992222222",
    )

    response = await api_client.post(
        "/auth/login",
        json={"login": "client-auth@test.local", "password": "WrongPass123!"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid login or password"


@pytest.mark.asyncio
async def test_auth_me_without_token_returns_401(api_client):
    response = await api_client.get("/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Unauthorized"


@pytest.mark.asyncio
async def test_auth_me_with_token_returns_current_user(api_client, db_session):
    seeded = await TestDataSeeder.seed_user(
        db_session,
        login="client-me@test.local",
        password="Client123!",
        first_name="Current",
        last_name="User",
        role="client",
        phone="+380993333333",
    )
    token = await TestAuthHelper.login_and_get_token(
        api_client,
        login="client-me@test.local",
        password="Client123!",
    )

    response = await api_client.get(
        "/auth/me",
        headers=TestAuthHelper.auth_headers(token),
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": seeded.id,
        "email": "client-me@test.local",
        "displayName": "Current",
        "role": "client",
    }

