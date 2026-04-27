import pytest


@pytest.mark.asyncio
async def test_health_returns_200(api_client):
    response = await api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_protected_endpoint_without_token_returns_401_with_error_shape(api_client):
    response = await api_client.get("/auth/me")

    assert response.status_code == 401
    body = response.json()
    assert "detail" in body
    assert body["detail"] == "Unauthorized"

