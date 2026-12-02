def test_empty_title_rejected(client):
    r = client.post("/books", json={"title": "", "author": "Frank Herbert"})
    assert r.status_code == 422


def test_empty_author_rejected(client):
    r = client.post("/books", json={"title": "Dune", "author": ""})
    assert r.status_code == 422


def test_empty_borrower_name_rejected(client):
    book_id = client.post("/books", json={"title": "Dune", "author": "Frank Herbert"}).json()["id"]
    r = client.post(f"/books/{book_id}/borrow", json={"borrower_name": ""})
    assert r.status_code == 422
