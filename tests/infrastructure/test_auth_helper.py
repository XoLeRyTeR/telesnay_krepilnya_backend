from httpx import AsyncClient


class TestAuthHelper:
    @staticmethod
    async def login_and_get_token(api_client: AsyncClient, *, login: str, password: str) -> str:
        response = await api_client.post(
            "/auth/login",
            json={"login": login, "password": password},
        )
        assert response.status_code == 200, response.text
        return response.json()["access_token"]

    @staticmethod
    def auth_headers(token: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"}

