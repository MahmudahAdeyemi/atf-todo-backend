from tests.conftest import signup


def test_all_list_and_item_routes_require_login(client):
    for method, url in [
        ("get", "/lists"),
        ("post", "/lists"),
        ("get", "/lists/1"),
        ("patch", "/lists/1"),
        ("delete", "/lists/1"),
        ("post", "/lists/1/items"),
        ("patch", "/items/1"),
        ("delete", "/items/1"),
    ]:
        assert getattr(client, method)(url).status_code == 401, (method, url)


def test_list_crud(client, auth):
    res = client.post("/lists", json={"name": "  Shopping  "}, headers=auth)
    assert res.status_code == 201
    lst = res.json()
    assert lst["name"] == "Shopping"
    assert lst["items"] == [] and lst["open_count"] == 0

    res = client.patch(f"/lists/{lst['id']}", json={"name": "Groceries"}, headers=auth)
    assert res.status_code == 200 and res.json()["name"] == "Groceries"

    assert [lst["name"] for lst in client.get("/lists", headers=auth).json()] == ["Groceries"]

    assert client.delete(f"/lists/{lst['id']}", headers=auth).status_code == 204
    assert client.get("/lists", headers=auth).json() == []
    assert client.get(f"/lists/{lst['id']}", headers=auth).status_code == 404


def test_empty_list_name_rejected(client, auth):
    res = client.post("/lists", json={"name": "   "}, headers=auth)
    assert res.status_code == 422
    assert res.json()["detail"] == "List name is required."


def test_items_flow_and_open_count(client, auth):
    lst = client.post("/lists", json={"name": "Shopping"}, headers=auth).json()
    a = client.post(f"/lists/{lst['id']}/items", json={"text": "Buy rice"}, headers=auth).json()
    b = client.post(f"/lists/{lst['id']}/items", json={"text": "Buy beans"}, headers=auth).json()
    assert a["done"] is False

    # edit text
    res = client.patch(f"/items/{a['id']}", json={"text": "Buy 2 bags of rice"}, headers=auth)
    assert res.status_code == 200 and res.json()["text"] == "Buy 2 bags of rice"

    # tick
    assert client.patch(f"/items/{a['id']}", json={"done": True}, headers=auth).json()["done"] is True
    summary = client.get("/lists", headers=auth).json()[0]
    assert summary["open_count"] == 1 and summary["total_count"] == 2

    # done items come last
    detail = client.get(f"/lists/{lst['id']}", headers=auth).json()
    assert [i["id"] for i in detail["items"]] == [b["id"], a["id"]]
    assert detail["open_count"] == 1

    # untick
    assert client.patch(f"/items/{a['id']}", json={"done": False}, headers=auth).json()["done"] is False
    assert client.get("/lists", headers=auth).json()[0]["open_count"] == 2

    # delete
    assert client.delete(f"/items/{b['id']}", headers=auth).status_code == 204
    assert client.get("/lists", headers=auth).json()[0]["total_count"] == 1


def test_item_validation(client, auth):
    lst = client.post("/lists", json={"name": "L"}, headers=auth).json()
    res = client.post(f"/lists/{lst['id']}/items", json={"text": ""}, headers=auth)
    assert res.status_code == 422 and res.json()["detail"] == "Item text is required."

    item = client.post(f"/lists/{lst['id']}/items", json={"text": "x"}, headers=auth).json()
    res = client.patch(f"/items/{item['id']}", json={}, headers=auth)
    assert res.status_code == 422
    assert res.json()["detail"] == "Send 'text' or 'done' to update an item."


def test_deleting_list_deletes_its_items(client, auth):
    lst = client.post("/lists", json={"name": "L"}, headers=auth).json()
    item = client.post(f"/lists/{lst['id']}/items", json={"text": "x"}, headers=auth).json()
    client.delete(f"/lists/{lst['id']}", headers=auth)
    assert client.patch(f"/items/{item['id']}", json={"done": True}, headers=auth).status_code == 404


def test_users_cannot_touch_each_others_data(client):
    ada = signup(client, "ada@example.com")
    bob = signup(client, "bob@example.com")

    lst = client.post("/lists", json={"name": "Ada private"}, headers=ada).json()
    item = client.post(f"/lists/{lst['id']}/items", json={"text": "secret"}, headers=ada).json()

    # Bob sees none of Ada's lists
    assert client.get("/lists", headers=bob).json() == []

    # Bob tries every route with Ada's ids -> 404, nothing changes
    assert client.get(f"/lists/{lst['id']}", headers=bob).status_code == 404
    assert client.patch(f"/lists/{lst['id']}", json={"name": "hacked"}, headers=bob).status_code == 404
    assert client.delete(f"/lists/{lst['id']}", headers=bob).status_code == 404
    assert client.post(f"/lists/{lst['id']}/items", json={"text": "spam"}, headers=bob).status_code == 404
    assert client.patch(f"/items/{item['id']}", json={"text": "hacked"}, headers=bob).status_code == 404
    assert client.patch(f"/items/{item['id']}", json={"done": True}, headers=bob).status_code == 404
    assert client.delete(f"/items/{item['id']}", headers=bob).status_code == 404

    detail = client.get(f"/lists/{lst['id']}", headers=ada).json()
    assert detail["name"] == "Ada private"
    assert [(i["text"], i["done"]) for i in detail["items"]] == [("secret", False)]


def test_same_data_from_another_device(client, auth):
    """Logging in again (new token, like a new browser) shows the same lists."""
    client.post("/lists", json={"name": "Shopping"}, headers=auth)
    token = client.post("/auth/login", json={"email": "ada@example.com", "password": "password123"}).json()[
        "access_token"
    ]
    other_device = {"Authorization": f"Bearer {token}"}
    assert [lst["name"] for lst in client.get("/lists", headers=other_device).json()] == ["Shopping"]
