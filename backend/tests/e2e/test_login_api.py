"""Login microservice over HTTP: real app, real SQLite, real scrypt/JWT."""

CREDENTIALS = {"email": "buyer@example.com", "password": "correct horse battery"}


async def register(client, **overrides):
    body = {**CREDENTIALS, "name": "Buyer", **overrides}
    return await client.post("/auth/register", json=body)


async def login(client, **overrides):
    return await client.post("/auth/login", json={**CREDENTIALS, **overrides})


async def test_register_login_me_flow(login_client):
    created = await register(login_client)
    assert created.status_code == 201
    assert created.json() == {"id": 1, "email": "buyer@example.com", "name": "Buyer"}
    assert "password" not in created.text

    token_response = await login(login_client)
    assert token_response.status_code == 200
    token = token_response.json()
    assert token["token_type"] == "bearer"

    me = await login_client.get(
        "/auth/me", headers={"Authorization": f"Bearer {token['access_token']}"}
    )
    assert me.status_code == 200
    assert me.json()["email"] == "buyer@example.com"


async def test_register_duplicate_is_409(login_client):
    await register(login_client)

    response = await register(login_client)

    assert response.status_code == 409


async def test_register_validates_input(login_client):
    assert (await register(login_client, email="not-an-email")).status_code == 422
    assert (await register(login_client, password="short")).status_code == 422


async def test_login_rejects_bad_credentials(login_client):
    await register(login_client)

    wrong_password = await login(login_client, password="wrong password")
    unknown_email = await login(login_client, email="nobody@example.com")

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


async def test_verify_is_200_for_valid_and_invalid_tokens(login_client):
    await register(login_client)
    token = (await login(login_client)).json()["access_token"]

    ok = await login_client.post("/auth/verify", json={"token": token})
    bad = await login_client.post("/auth/verify", json={"token": "not-a-jwt"})

    assert ok.status_code == 200
    assert ok.json()["valid"] is True
    assert ok.json()["user_id"] == 1
    assert bad.status_code == 200
    assert bad.json()["valid"] is False


async def test_me_requires_a_valid_bearer_token(login_client):
    missing = await login_client.get("/auth/me")
    garbage = await login_client.get("/auth/me", headers={"Authorization": "Bearer nope"})

    assert missing.status_code == 401
    assert garbage.status_code == 401


async def test_health_probes(login_client):
    for probe, expected in (("livez", "alive"), ("startupz", "started"), ("readyz", "ready")):
        response = await login_client.get(f"/health/{probe}")
        assert response.status_code == 200
        assert response.json()["status"] == expected
