import pytest

from tests.infrastructure.test_auth_helper import TestAuthHelper
from tests.infrastructure.test_data_seeder import TestDataSeeder


@pytest.mark.asyncio
async def test_get_tariffs_requires_auth(api_client):
    response = await api_client.get("/tariffs")

    assert response.status_code == 401
    assert response.json()["detail"] == "Unauthorized"


@pytest.mark.asyncio
async def test_update_tariffs_forbidden_for_non_admin(api_client, db_session):
    await TestDataSeeder.seed_user(
        db_session,
        login="client-tariffs@test.local",
        password="Client123!",
        first_name="Client",
        last_name="Tariffs",
        role="client",
        phone="+380999999991",
    )

    token = await TestAuthHelper.login_and_get_token(
        api_client,
        login="client-tariffs@test.local",
        password="Client123!",
    )

    response = await api_client.put(
        "/tariffs",
        headers=TestAuthHelper.auth_headers(token),
        json={"3_month": 1000, "6_month": 1800, "12_month": 3000},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Access denied"


@pytest.mark.asyncio
async def test_admin_updates_tariffs_successfully(api_client, db_session):
    await TestDataSeeder.seed_user(
        db_session,
        login="admin-tariffs@test.local",
        password="Admin123!",
        first_name="Admin",
        last_name="Tariffs",
        role="admin",
    )

    admin_token = await TestAuthHelper.login_and_get_token(
        api_client,
        login="admin-tariffs@test.local",
        password="Admin123!",
    )

    response = await api_client.put(
        "/tariffs",
        headers=TestAuthHelper.auth_headers(admin_token),
        json={"3_month": 1111, "6_month": 2222, "12_month": 3333},
    )

    assert response.status_code == 200
    assert response.json() == {"3_month": 1111, "6_month": 2222, "12_month": 3333}

