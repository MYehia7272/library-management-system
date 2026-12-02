def test_add_book(client):
    r = client.post("/books", json={"title": "Dune", "author": "Frank Herbert"})
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Dune"
    assert body["author"] == "Frank Herbert"
    assert body["borrower_name"] is None


def test_list_books(client):
    client.post("/books", json={"title": "Dune", "author": "Frank Herbert"})
    client.post("/books", json={"title": "Emma", "author": "Jane Austen"})
    r = client.get("/books")
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_search_by_title_and_author(client):
    client.post("/books", json={"title": "Dune", "author": "Frank Herbert"})
    client.post("/books", json={"title": "Emma", "author": "Jane Austen"})
    assert len(client.get("/books", params={"q": "dun"}).json()) == 1
    assert len(client.get("/books", params={"q": "austen"}).json()) == 1
    assert client.get("/books", params={"q": "zzz"}).json() == []
