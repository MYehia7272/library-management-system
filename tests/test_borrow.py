def add_dune(client):
    return client.post("/books", json={"title": "Dune", "author": "Frank Herbert"}).json()["id"]


def test_borrow_book(client):
    book_id = add_dune(client)
    r = client.post(f"/books/{book_id}/borrow", json={"borrower_name": "Mahmoud"})
    assert r.status_code == 200
    assert r.json()["borrower_name"] == "Mahmoud"


def test_borrow_missing_book_404(client):
    r = client.post("/books/999/borrow", json={"borrower_name": "Mahmoud"})
    assert r.status_code == 404


def test_borrow_already_borrowed_409(client):
    book_id = add_dune(client)
    client.post(f"/books/{book_id}/borrow", json={"borrower_name": "Mahmoud"})
    r = client.post(f"/books/{book_id}/borrow", json={"borrower_name": "Someone"})
    assert r.status_code == 409


def test_return_book(client):
    book_id = add_dune(client)
    client.post(f"/books/{book_id}/borrow", json={"borrower_name": "Mahmoud"})
    r = client.post(f"/books/{book_id}/return")
    assert r.status_code == 200
    assert r.json()["borrower_name"] is None


def test_return_not_borrowed_409(client):
    book_id = add_dune(client)
    r = client.post(f"/books/{book_id}/return")
    assert r.status_code == 409


def test_return_missing_book_404(client):
    r = client.post("/books/999/return")
    assert r.status_code == 404
