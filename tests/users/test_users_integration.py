import pytest

from tests.infrastructure.test_auth_helper import TestAuthHelper
from tests.infrastructure.test_data_seeder import TestDataSeeder


@pytest.mark.asyncio
async def test_user_all_forbidden_for_non_admin(api_client, db_session):
    await TestDataSeeder.seed_user(
        db_session,
        login="client-no-admin@test.local",
        password="Client123!",
        first_name="No",
        last_name="Admin",
        role="client",
        phone="+380994444444",
    )

    token = await TestAuthHelper.login_and_get_token(
        api_client,
        login="client-no-admin@test.local",
        password="Client123!",
    )

    response = await api_client.get(
        "/user/all",
        headers=TestAuthHelper.auth_headers(token),
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Access denied"


@pytest.mark.asyncio
async def test_user_all_returns_only_clients_for_admin(api_client, db_session):
    await TestDataSeeder.seed_user(
        db_session,
        login="admin@test.local",
        password="Admin123!",
        first_name="Root",
        last_name="Admin",
        role="admin",
    )
    await TestDataSeeder.seed_user(
        db_session,
        login="trainer@test.local",
        password="Trainer123!",
        first_name="Fit",
        last_name="Coach",
        role="trainer",
        phone="+380995555555",
    )
    await TestDataSeeder.seed_user(
        db_session,
        login="client-1@test.local",
        password="Client123!",
        first_name="Client",
        last_name="One",
        role="client",
        phone="+380996666661",
    )
    await TestDataSeeder.seed_user(
        db_session,
        login="client-2@test.local",
        password="Client123!",
        first_name="Client",
        last_name="Two",
        role="client",
        phone="+380996666662",
    )

    admin_token = await TestAuthHelper.login_and_get_token(
        api_client,
        login="admin@test.local",
        password="Admin123!",
    )
    response = await api_client.get(
        "/user/all?skip=0&limit=10",
        headers=TestAuthHelper.auth_headers(admin_token),
    )

    assert response.status_code == 200
    users = response.json()
    assert len(users) == 2
    assert {u["email"] for u in users} == {"client-1@test.local", "client-2@test.local"}


@pytest.mark.asyncio
async def test_update_user_nonexistent_returns_404(api_client, db_session):
    await TestDataSeeder.seed_user(
        db_session,
        login="admin-update@test.local",
        password="Admin123!",
        first_name="Admin",
        last_name="Update",
        role="admin",
    )
    admin_token = await TestAuthHelper.login_and_get_token(
        api_client,
        login="admin-update@test.local",
        password="Admin123!",
    )

    response = await api_client.put(
        "/user/update",
        headers=TestAuthHelper.auth_headers(admin_token),
        json={
            "id": 9999,
            "email": "missing@test.local",
            "first_name": "Missing",
            "last_name": "User",
            "phone": "+380997777777",
            "subscription_end_at": None,
            "trainer_full_name": None,
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_update_user_duplicate_email_returns_409(api_client, db_session):
    await TestDataSeeder.seed_user(
        db_session,
        login="admin-dup@test.local",
        password="Admin123!",
        first_name="Admin",
        last_name="Dup",
        role="admin",
    )
    user_1 = await TestDataSeeder.seed_user(
        db_session,
        login="client-a@test.local",
        password="Client123!",
        first_name="Client",
        last_name="A",
        role="client",
        phone="+380998888881",
    )
    await TestDataSeeder.seed_user(
        db_session,
        login="client-b@test.local",
        password="Client123!",
        first_name="Client",
        last_name="B",
        role="client",
        phone="+380998888882",
    )

    admin_token = await TestAuthHelper.login_and_get_token(
        api_client,
        login="admin-dup@test.local",
        password="Admin123!",
    )

    response = await api_client.put(
        "/user/update",
        headers=TestAuthHelper.auth_headers(admin_token),
        json={
            "id": user_1.id,
            "email": "client-b@test.local",
            "first_name": "Client",
            "last_name": "A",
            "phone": "+380998888881",
            "subscription_end_at": None,
            "trainer_full_name": None,
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already exists"

