def test_create_url(client):
    response = client.post(
        "/api/v1/urls",
        json={
            "original_url": "https://example.com"
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["original_url"] == "https://example.com/"
    assert data["short_code"] is not None
    assert data["created_at"] is not None



def test_list_urls(client):
    client.post("/api/v1/urls", json={"original_url": "https://google.com"})
    client.post("/api/v1/urls", json={"original_url": "https://github.com"})

    response = client.get("/api/v1/urls")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_url_by_short_code(client):
    create_response = client.post(
        "/api/v1/urls",
        json={"original_url": "https://google.com"},
    )
    short_code = create_response.json()["short_code"]

    response = client.get(f"/api/v1/urls/{short_code}")

    assert response.status_code == 200
    assert response.json()["short_code"] == short_code


def test_get_url_not_found(client):
    response = client.get("/api/v1/urls/invalid123")

    assert response.status_code == 404
    assert response.json()["detail"] == "Short code not found"


def test_redirect_url(client):
    create_response = client.post(
        "/api/v1/urls",
        json={"original_url": "https://google.com"},
    )
    short_code = create_response.json()["short_code"]

    response = client.get(
        f"/{short_code}",
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["location"] == "https://google.com/"
